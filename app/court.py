"""The trial: retrieval, the three roles, and checks on what the model returns."""
import json
import logging
import re
from collections.abc import Callable

from langchain_core.exceptions import OutputParserException
from langchain_core.language_models import BaseChatModel
from langchain_core.prompts import ChatPromptTemplate
from openai import APIConnectionError, APITimeoutError, LengthFinishReasonError
from pydantic import BaseModel, ValidationError

from . import prompts
from .notes import Note, NoteIndex
from .schemas import (
    CaseFile, Defense, DefenseRequest, Prosecution, ProsecutionRequest,
    Question, QuestionRequest, Verdict, VerdictRequest,
)

log = logging.getLogger("court")


class CourtError(Exception):
    """An error the browser can explain. `code` maps to a translated message."""

    def __init__(self, code: str, status: int):
        super().__init__(code)
        self.code, self.status = code, status


class RejectedOutput(ValueError):
    """The model answered, but the answer broke a rule."""
    code = "model_output"


class StrayWords(RejectedOutput):
    """The answer mixes in words from another language."""
    code = "stray_words"


# --- Checks -----------------------------------------------------------------

_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩٫٪", "0123456789.%")
_NUM = r"\d[\d.,٬]*"
_UNIT = (r"%|percent|per cent|thousand|million|billion|trillion|dollars?|euros?|pounds?|usd|"
         r"بالمئة|بالمائة|في المئة|في المائة|ألف|آلاف|مليون|ملايين|مليار|مليارات|دولار|جنيه|ريال|درهم|دينار")
_STAT = re.compile(rf"[$€£]\s*({_NUM})|({_NUM})\s*(?:{_UNIT})", re.IGNORECASE)


def _numbers(text: str) -> set[str]:
    found = re.findall(_NUM, text.translate(_DIGITS))
    return {re.sub(r"[,٬]", "", n).rstrip(".") for n in found}


def check_no_new_statistics(texts: list[str], source: str) -> None:
    """Rejects money, percentages and large counts that the input never mentioned."""
    known = _numbers(source)
    for text in texts:
        for match in _STAT.finditer(text.translate(_DIGITS)):
            number = re.sub(r"[,٬]", "", match[1] or match[2]).rstrip(".")
            if number not in known:
                raise RejectedOutput(f"'{match[0]}' is a figure that is not in the case file. Remove it.")


_LATIN = re.compile(r"[A-Za-z\u00C0-\u024F]+(?:['’-][A-Za-z\u00C0-\u024F]+)*")
_ARABIC = re.compile(r"[\u0620-\u064A\u066E-\u06D3]+")
_TECHNICAL = set("""app apps web website online offline email software hardware startup chatbot bot api ai ui ux
    sms gps qr pdf wifi bluetooth cloud beta podcast blog link iot saas b2b b2c mvp crm""".split())
# Everyday words that are stray even when capitalised, unlike a brand name.
_EVERYDAY = set("""the and or nor but not no yes today now this that these those with without for from to of in on at by
    as if so then than because however also very more most user users market problem idea price cost customer
    customers people they them it its is are was were be been has have had will would can could should may might""".split())


def _foreign_letters(text: str) -> list[str]:
    """Runs of letters that are neither Latin nor Arabic, such as Chinese or Cyrillic."""
    rest = _ARABIC.sub(" ", _LATIN.sub(" ", text))
    return [w for w in re.findall(r"[^\W\d_]+", rest) if len(w) > 1 or ord(w) > 0x02FF]


def check_stray_words(texts: list[str], lang: str, source: str) -> None:
    """Allows the input's own words, technical terms and, by their capital letter, brand names."""
    known = {w.casefold() for w in _LATIN.findall(source)}
    known_other = set(_ARABIC.findall(source)) | set(_foreign_letters(source))
    stray: list[str] = []
    for text in texts:
        stray += [w for w in _foreign_letters(text) if w not in known_other]
        if lang == "ar":
            for word in _LATIN.findall(text):
                low = word.casefold()
                if low in known or low in _TECHNICAL:
                    continue
                if low in _EVERYDAY or not any(c.isupper() for c in word):
                    stray.append(word)
        else:
            stray += [w for w in _ARABIC.findall(text) if w not in known_other]
    if stray:
        raise StrayWords(f"These words are in the wrong language: {', '.join(dict.fromkeys(stray))}. "
                         f"Write everything in {prompts.LANGUAGE_NAMES[lang]}.")


def check_citations(arguments, notes: list[Note]) -> None:
    allowed = {n.id for n in notes}
    for arg in arguments:
        arg.note_ids = list(dict.fromkeys(arg.note_ids))
        unknown = [i for i in arg.note_ids if i not in allowed]
        if unknown:
            raise RejectedOutput(f"Note IDs {unknown} were not supplied. Allowed: {sorted(allowed)}.")
        if not arg.note_ids and not arg.assumption:
            raise RejectedOutput("A point without a note must state its assumption.")


def check_verdict(verdict: Verdict) -> None:
    problem, market = verdict.scores.problem.score, verdict.scores.market.score
    if verdict.decision == "build" and min(problem, market) < 6:
        raise RejectedOutput("'build' needs problem and market scores of 6 or higher.")
    if verdict.decision == "drop" and min(problem, market) > 4:
        raise RejectedOutput("'drop' needs a problem or market score of 4 or lower.")


# --- The court --------------------------------------------------------------

def _as_data(payload: dict) -> str:
    """JSON with angle brackets escaped, so user text cannot close the data tag."""
    text = json.dumps(payload, ensure_ascii=False, indent=1)
    return text.replace("<", "\\u003c").replace(">", "\\u003e")


def _case_text(case: CaseFile) -> str:
    return f"{case.idea}\n{case.target_user}\n{case.revenue}"


def _numbered(arguments) -> list[dict]:
    return [{"number": i, "claim": a.claim, "reasoning": a.reasoning}
            for i, a in enumerate(arguments, 1)]


class Court:
    def __init__(self, llm: BaseChatModel, index: NoteIndex | None):
        """Pass index=None to run without notes (used by the comparison script)."""
        self._llm = llm
        self._index = index
        self.retries = 0

    def _notes(self, query: str, lang: str) -> list[Note]:
        if self._index is None:
            return []
        try:
            return self._index.search(query, lang)
        except Exception as exc:
            log.warning("Note search failed: %s", type(exc).__name__)
            raise CourtError("notes_model", 503) from exc

    def _ask(self, role: str, schema: type[BaseModel], lang: str, data: dict,
             check: Callable[[BaseModel], None]) -> BaseModel:
        """Calls the model, validates the answer, and retries once, or twice for stray words in Arabic."""
        prompt = ChatPromptTemplate.from_messages([
            ("system", role),
            ("human", "<data>\n{data}\n</data>{correction}"),
        ])
        chain = prompt | self._llm.with_structured_output(
            schema, method="json_schema", include_raw=True)
        correction = ""
        failure = CourtError("model_output", 502)
        attempt, retries_allowed = 0, 1
        while attempt <= retries_allowed:
            if attempt:
                self.retries += 1
            attempt += 1
            try:
                result = chain.invoke({
                    "language": prompts.LANGUAGE_NAMES[lang],
                    "data": _as_data(data),
                    "correction": correction,
                })
            except (ValidationError, OutputParserException, LengthFinishReasonError) as exc:
                # The service answered, but LangChain or the client could not read the answer.
                result = {"parsed": None, "parsing_error": exc}
            except Exception as exc:
                failure = _service_error(exc)
                if failure.code not in ("model_unavailable", "offline"):
                    raise failure from exc
                continue
            try:
                if result["parsed"] is None:
                    raise RejectedOutput(f"Invalid format: {result['parsing_error']}")
                parsed = schema.model_validate(
                    result["parsed"].model_dump() if isinstance(result["parsed"], BaseModel)
                    else result["parsed"])
                check(parsed)
                return parsed
            except ValueError as exc:  # includes pydantic.ValidationError
                log.warning("%s rejected (attempt %d): %s", schema.__name__, attempt, type(exc).__name__)
                failure = CourtError(getattr(exc, "code", "model_output"), 502)
                if lang == "ar" and isinstance(exc, StrayWords):
                    retries_allowed = 2
                correction = ("\n\nYour previous answer was rejected by a validator: "
                              + _as_data({"reason": str(exc)[:500]}) + "\nAnswer again and fix it.")
        raise failure

    @staticmethod
    def _with_exhibits(output, notes: list[Note], lang: str) -> dict:
        cited = {i for a in output.arguments for i in a.note_ids}
        return output.model_dump() | {"exhibits": [n.public(lang) for n in notes if n.id in cited]}

    def _argue(self, role: str, schema, lang: str, query: str, data: dict) -> dict:
        notes = self._notes(query, lang)
        data = data | {"notes": [n.public(lang) for n in notes]}
        source = _as_data(data)

        def check(output) -> None:
            check_citations(output.arguments, notes)
            texts = [t for a in output.arguments for t in (a.claim, a.reasoning, a.assumption)]
            check_no_new_statistics(texts, source)
            check_stray_words(texts, lang, source)
            if schema is Defense and [a.responds_to for a in output.arguments] != [1, 2, 3]:
                raise RejectedOutput("Answer prosecution points 1, 2 and 3 in that order.")

        return self._with_exhibits(self._ask(role, schema, lang, data, check), notes, lang)

    def prosecute(self, req: ProsecutionRequest) -> dict:
        return self._argue(prompts.PROSECUTOR, Prosecution, req.lang,
                           _case_text(req.case),
                           {"case": req.case.model_dump()})

    def defend(self, req: DefenseRequest) -> dict:
        points = _numbered(req.prosecution)
        query = "\n".join([_case_text(req.case), *(p["claim"] for p in points)])
        return self._argue(prompts.DEFENDER, Defense, req.lang, query,
                           {"case": req.case.model_dump(), "prosecution": points})

    @staticmethod
    def _record(req: QuestionRequest) -> dict:
        return {"case": req.case.model_dump(), "prosecution": _numbered(req.prosecution),
                "defense": _numbered(req.defense)}

    def question(self, req: QuestionRequest) -> dict:
        data = self._record(req)
        source = _as_data(data)

        def check(q: Question) -> None:
            check_no_new_statistics([q.question], source)
            check_stray_words([q.question], req.lang, source)

        return self._ask(prompts.QUESTIONER, Question, req.lang, data, check).model_dump()

    def verdict(self, req: VerdictRequest) -> dict:
        data = self._record(req) | {"judge_question": req.question, "owner_answer": req.answer}
        source = _as_data(data)

        def check(v: Verdict) -> None:
            check_verdict(v)
            texts = [v.summary, v.strongest_prosecution.why, v.strongest_defense.why,
                     *(s.reason for s in (v.scores.problem, v.scores.market,
                                          v.scores.originality, v.scores.difficulty))]
            # Test targets are proposals, so they are not checked for new figures.
            check_no_new_statistics(texts, source)
            check_stray_words(texts + [t for w in v.tests for t in (w.action, w.success_sign)], req.lang, source)

        return self._ask(prompts.JUDGE, Verdict, req.lang, data, check).model_dump()


def _service_error(exc: Exception) -> CourtError:
    # Log the type only: provider messages can echo user text.
    log.warning("Model service error: %s", type(exc).__name__)
    status = getattr(exc, "status_code", None)
    if status == 429:
        return CourtError("quota", 503)
    if status in (401, 403):
        return CourtError("key_rejected", 503)
    if status == 404:
        return CourtError("model_not_found", 503)
    if isinstance(exc, APIConnectionError) and not isinstance(exc, APITimeoutError):
        return CourtError("offline", 503)
    return CourtError("model_unavailable", 502)
