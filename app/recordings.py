"""Runs a whole trial in one go, and saves or loads real recorded trials."""
import json
import logging
import time
from collections.abc import Callable
from datetime import date
from pathlib import Path

from pydantic import BaseModel

from .court import Court
from .schemas import (
    CaseFile, Defense, DefenseRequest, Lang, Prosecution, ProsecutionRequest,
    QuestionRequest, Verdict, VerdictRequest,
)

FOLDER = Path(__file__).parent / "recorded"
log = logging.getLogger("court")


class Exhibit(BaseModel):
    id: str
    title: str
    text: str


class RecordedProsecution(Prosecution):
    exhibits: list[Exhibit]


class RecordedDefense(Defense):
    exhibits: list[Exhibit]


class Recording(BaseModel):
    lang: Lang
    case: CaseFile
    prosecution: RecordedProsecution
    defense: RecordedDefense
    question: str
    answer: str
    verdict: Verdict
    model: str
    recorded_on: date


def run_trial(court: Court, lang: str, case: dict, answer: Callable[[str], str], pause: float = 0) -> dict:
    """`answer` receives the Judge's question and returns the owner's reply."""
    def prior(side):
        return [{k: a[k] for k in ("claim", "reasoning")} for a in side["arguments"]]

    base = {"lang": lang, "case": case}
    prosecution = court.prosecute(ProsecutionRequest(**base))
    time.sleep(pause)
    base["prosecution"] = prior(prosecution)
    defense = court.defend(DefenseRequest(**base))
    time.sleep(pause)
    base["defense"] = prior(defense)
    question = court.question(QuestionRequest(**base))["question"]
    reply = answer(question)
    time.sleep(pause)
    verdict = court.verdict(VerdictRequest(**base, question=question, answer=reply))
    time.sleep(pause)
    return {"lang": lang, "case": case, "prosecution": prosecution, "defense": defense,
            "question": question, "answer": reply, "verdict": verdict}


def save_recording(trial: dict, model: str) -> Path:
    recording = Recording(**trial, model=model, recorded_on=date.today())
    FOLDER.mkdir(exist_ok=True)
    path = FOLDER / f"{recording.lang}.json"
    path.write_text(recording.model_dump_json(indent=1), encoding="utf-8")
    return path


def load_recording(lang: str) -> dict | None:
    path = FOLDER / f"{lang}.json"
    if not path.is_file():
        return None
    try:
        recording = Recording(**json.loads(path.read_text(encoding="utf-8")))
    except ValueError as exc:
        log.warning("Recording %s is not valid and was ignored: %s", path.name, type(exc).__name__)
        return None
    return recording.model_dump(mode="json") if recording.lang == lang else None


def available() -> list[str]:
    return [lang for lang in ("en", "ar") if load_recording(lang)]
