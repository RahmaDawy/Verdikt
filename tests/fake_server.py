"""Runs the site with the mocked model, for layout and animation checks without a key.

    python -m tests.fake_server
"""
import time

import uvicorn

from app import main
from app.court import Court
from app.notes import NoteIndex, load_notes
from tests.fakes import FakeEmbeddings, FakeLLM

court = Court(FakeLLM(), NoteIndex(load_notes(), FakeEmbeddings()))


def slow_court():
    time.sleep(0.6)
    return court


main.app.dependency_overrides[main.get_court] = slow_court
main.limiter.limit = 10_000

if __name__ == "__main__":
    uvicorn.run(main.app, port=8123, log_level="warning")
