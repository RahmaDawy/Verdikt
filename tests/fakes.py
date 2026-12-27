"""A stand-in for the chat and embedding models. Used by tests and by tests/fake_server.py only."""
import json
import re

import numpy as np
from langchain_core.embeddings import Embeddings
from langchain_core.runnables import RunnableLambda

from app.schemas import Defense, Prosecution, Question, Verdict


class FakeEmbeddings(Embeddings):
    """Bag-of-words vectors: shared words give a higher cosine similarity."""
    calls = 0

    def _vector(self, text):
        v = np.zeros(512)
        for word in re.findall(r"\w{4,}", text.lower()):
            v[sum(map(ord, word)) % 512] += 1
        return v.tolist()

    def embed_documents(self, texts):
        type(self).calls += 1
        return [self._vector(t) for t in texts]

    def embed_query(self, text):
        return self._vector(text)


def data_of(messages) -> dict:
    return json.loads(messages[1].content.split("<data>\n")[1].split("\n</data>")[0])


def good_answer(schema, messages) -> dict:
    ar = "Arabic" in messages[0].content
    data = data_of(messages)
    ids = [n["id"] for n in data.get("notes", [])]
    claim = "نص تجريبي من نموذج وهمي للاختبار." if ar else "Test text from a mocked model."
    reason = ("هذه جملة اختبار أولى. وهذه جملة اختبار ثانية." if ar
              else "This is a first test sentence. This is a second test sentence.")
    if schema in (Prosecution, Defense):
        args = [{"claim": claim, "reasoning": reason, "note_ids": ids[i:i + 1] if i < 2 else [],
                 "assumption": "" if i == 0 and ids else reason} for i in range(3)]
        if schema is Defense:
            args = [a | {"responds_to": i} for i, a in enumerate(args, 1)]
        return {"arguments": args}
    if schema is Question:
        return {"question": claim}
    s = lambda n: {"score": n, "reason": claim}
    return {"decision": "fix", "summary": reason,
            "scores": {"problem": s(6), "market": s(4), "originality": s(3), "difficulty": s(7)},
            "strongest_prosecution": {"argument_number": 1, "why": claim},
            "strongest_defense": {"argument_number": 2, "why": claim},
            "tests": [{"action": claim, "success_sign": claim}] * 3}


class FakeLLM:
    """`script` is a list of dicts, exceptions or None (use a good answer)."""

    def __init__(self, script=None):
        self.script = list(script or [])
        self.prompts = []

    def with_structured_output(self, schema, **_):
        def run(prompt):
            messages = prompt.to_messages()
            self.prompts.append(messages)
            step = self.script.pop(0) if self.script else None
            if isinstance(step, Exception):
                raise step
            answer = good_answer(schema, messages) if step is None else step
            try:
                return {"raw": None, "parsed": schema.model_validate(answer), "parsing_error": None}
            except ValueError as exc:
                return {"raw": None, "parsed": None, "parsing_error": exc}
        return RunnableLambda(run)
