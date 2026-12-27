"""Runs one real trial with your API key and saves it for "Watch a recorded trial".

    python scripts/record_trial.py en
    python scripts/record_trial.py ar

You answer the Judge yourself. Nothing is saved unless the whole trial succeeds.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.court import CourtError  # noqa: E402
from app.main import build_court, model_name  # noqa: E402
from app.recordings import run_trial, save_recording  # noqa: E402

# The first example idea on the site, in each language.
CASES = {
    "en": {"idea": "Students in one university building list textbooks they have finished with, "
                   "and others in the same building borrow them for a term.",
           "target_user": "Second-year engineering students who buy expensive textbooks",
           "revenue": "A small fee for each borrowed book"},
    "ar": {"idea": "خدمة تتصل بمرضى عيادة الأسنان قبل الموعد بيوم للتأكيد، وتملأ المواعيد الملغاة من قائمة انتظار.",
           "target_user": "عيادات الأسنان الصغيرة التي لديها موظف استقبال واحد",
           "revenue": "اشتراك شهري تدفعه العيادة"},
}


def ask_owner(question: str) -> str:
    print(f"\nThe Judge asks:\n{question}\n")
    while True:
        reply = input("Your answer: ").strip()
        if 0 < len(reply) <= 800:
            return reply
        print("Write between 1 and 800 characters.")


def main():
    for stream in (sys.stdin, sys.stdout):
        stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    parser.add_argument("lang", choices=CASES)
    lang = parser.parse_args().lang
    print("Running a real trial with", model_name())
    try:
        trial = run_trial(build_court(), lang, CASES[lang], ask_owner)
    except CourtError as exc:
        sys.exit(f"The trial stopped ({exc.code}). Nothing was saved.")
    print("Verdict:", trial["verdict"]["decision"])
    print("Saved to", save_recording(trial, model_name()))


if __name__ == "__main__":
    main()
