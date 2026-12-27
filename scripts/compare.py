"""Runs the same 5 ideas with and without the notes. An informal comparison.

    python scripts/compare.py

Makes about 40 model calls. Finished runs are saved, so after a quota error you
can run it again and it continues. Delete results/comparison.json to start over.
"""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.court import CourtError  # noqa: E402
from app.main import build_court, model_name  # noqa: E402
from app.recordings import run_trial  # noqa: E402

OUT = ROOT / "results" / "comparison.json"
TABLE = ROOT / "results" / "comparison.md"
PAUSE = float(os.getenv("COMPARE_PAUSE_SECONDS", "6"))

# The answer is fixed before the question is known, so both runs get the same one.
IDEAS = {
    "Textbook shelf": (
        "Students in one university building list textbooks they finished with, and others in the building borrow them for a term.",
        "Second-year engineering students", "A small fee for each borrowed book",
        "I asked eight classmates. Five already borrow books through a chat group. Nobody has paid a fee."),
    "Dream social network": (
        "A social network where people post their dreams and an AI draws them.",
        "Everyone", "Advertising", "I have not spoken to any users yet. My friends said it sounds cool."),
    "Clinic no-show calls": (
        "A service that phones patients the day before a dental appointment and fills cancelled slots from a waiting list.",
        "Small dental clinics with one receptionist", "A monthly subscription paid by the clinic",
        "I work at a clinic. We do this by hand on paper. The owner agreed to pay for a one-month trial."),
    "Home tutor marketplace": (
        "A website where parents find home tutors and book lessons.",
        "Parents of secondary school students", "A commission on every lesson",
        "Two tutors I know said they would join. I have not asked parents."),
    "Smart water bottle": (
        "A bottle with a screen that reminds you to drink and shows a new joke every hour.",
        "Office workers", "Selling the bottle and a joke subscription",
        "I do not know what it would cost to make. I have not tested it."),
}


def trial(court, idea, user, revenue, answer) -> dict:
    before = court.retries
    case = {"idea": idea, "target_user": user, "revenue": revenue}
    result = run_trial(court, "en", case, lambda question: answer, pause=PAUSE)
    return result | {"retries": court.retries - before}


def table(runs: dict) -> str:
    rows = ["| Idea | Notes | Verdict | Problem | Market | Originality | Difficulty | Points citing a note | Points with an assumption | Retries |",
            "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for name in IDEAS:
        for mode in ("with", "without"):
            run = runs.get(f"{name}|{mode}")
            if not run:
                continue
            args = run["prosecution"]["arguments"] + run["defense"]["arguments"]
            v = run["verdict"]
            scores = " | ".join(str(v["scores"][k]["score"]) for k in ("problem", "market", "originality", "difficulty"))
            rows.append(f"| {name} | {mode} | {v['decision']} | {scores} | "
                        f"{sum(bool(a['note_ids']) for a in args)} of {len(args)} | "
                        f"{sum(bool(a['assumption']) for a in args)} of {len(args)} | {run['retries']} |")
    return "\n".join(rows) + "\n"


def main():
    saved = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {
        "model": model_name(), "runs": {}}
    try:
        courts = {"with": build_court(True), "without": build_court(False)}
        for name, case in IDEAS.items():
            for mode, court in courts.items():
                key = f"{name}|{mode}"
                if key in saved["runs"]:
                    continue
                print("Running", key, flush=True)
                saved["runs"][key] = trial(court, *case)
                OUT.parent.mkdir(exist_ok=True)
                OUT.write_text(json.dumps(saved, ensure_ascii=False, indent=1), encoding="utf-8")
                TABLE.write_text(f"Model: {saved['model']}. One run per cell.\n\n" + table(saved["runs"]), encoding="utf-8")
    except CourtError as exc:
        sys.exit(f"Stopped: {exc.code}. Finished runs are saved. {len(saved['runs'])} of 10 done.")
    print(table(saved["runs"]))


if __name__ == "__main__":
    main()
