"""Shapes for browser input and model output."""
import re
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator

Lang = Literal["en", "ar"]


def _text(low: int, high: int):
    return Annotated[str, StringConstraints(strip_whitespace=True, min_length=low, max_length=high)]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


# --- Input from the browser -------------------------------------------------

class CaseFile(Strict):
    idea: _text(20, 800)
    target_user: _text(3, 300)
    revenue: _text(3, 300)


class PriorArgument(Strict):
    """An argument the browser sends back. Treated as untrusted text."""
    claim: _text(1, 1200)
    reasoning: _text(1, 1200)


Prior = Annotated[list[PriorArgument], Field(min_length=3, max_length=3)]


class ProsecutionRequest(Strict):
    lang: Lang
    case: CaseFile


class DefenseRequest(ProsecutionRequest):
    prosecution: Prior


class QuestionRequest(DefenseRequest):
    defense: Prior


class VerdictRequest(QuestionRequest):
    question: _text(1, 1200)
    answer: _text(1, 800)


# --- Output from the model --------------------------------------------------
# Length limits live in validators, not in the JSON schema, because model
# services support only part of JSON Schema.

class ModelOutput(BaseModel):
    @field_validator("*", mode="after")
    @classmethod
    def _no_blank_or_huge_text(cls, value, info):
        if isinstance(value, str):
            value = value.strip()
            if not value and info.field_name != "assumption":
                raise ValueError("must not be empty")
            if re.search(r"note_ids|responds_to|argument_number|success_sign|\bN\d\d\b", value):
                raise ValueError("must not contain field names or note IDs")
            if len(value) > 1200:
                raise ValueError("is too long")
        return value


class Argument(ModelOutput):
    claim: str = Field(description="The point in one short sentence.")
    reasoning: str = Field(description="Two or three short sentences that support the claim.")
    note_ids: list[str] = Field(
        description="IDs of the supplied notes that support this point. Empty if none do.")
    assumption: str = Field(
        description="What this point assumes about the case that the user did not state. "
                    "Empty string only if a note is cited and nothing is assumed.")


    @field_validator("assumption", mode="after")
    @classmethod
    def _none_means_empty(cls, value: str) -> str:
        plain = value.strip(" .()").casefold()
        return "" if plain in {"none", "n/a", "no assumption", "no assumptions", "nothing",
                               "لا يوجد", "لا شيء", "لا افتراض", "لا توجد", "لا توجد افتراضات"} else value


class Prosecution(ModelOutput):
    arguments: list[Argument] = Field(min_length=3, max_length=3)


class DefenseArgument(Argument):
    claim: str = Field(description="Your defence or your repair, in one short sentence. "
                                   "Never the attack in other words.")
    responds_to: int = Field(ge=1, le=3, description="Number of the prosecution point answered.")


class Defense(ModelOutput):
    arguments: list[DefenseArgument] = Field(min_length=3, max_length=3)


class Question(ModelOutput):
    question: str = Field(description="One tough question, one or two sentences.")


class Score(ModelOutput):
    score: int = Field(ge=0, le=10)
    reason: str = Field(description="One sentence of at most 20 words.")


class Scores(ModelOutput):
    problem: Score
    market: Score
    originality: Score
    difficulty: Score


class StrongestPoint(ModelOutput):
    argument_number: int = Field(ge=1, le=3)
    why: str = Field(description="One sentence on why this was the side's strongest point.")


class WeekTest(ModelOutput):
    action: str = Field(description="One concrete test doable within a week.")
    success_sign: str = Field(description="The result that would count as a pass.")


class Verdict(ModelOutput):
    decision: Literal["build", "fix", "drop"]
    summary: str = Field(description="Two sentences at most explaining the decision.")
    scores: Scores
    strongest_prosecution: StrongestPoint
    strongest_defense: StrongestPoint
    tests: list[WeekTest] = Field(min_length=3, max_length=3)
