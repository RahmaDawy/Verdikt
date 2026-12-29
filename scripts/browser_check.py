"""Runs full trials in a real browser and saves screenshots.

    python scripts/browser_check.py http://127.0.0.1:8000 docs/screenshots

Needs Microsoft Edge, or pass --channel chrome.
"""
import argparse
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

CASES = {
    "en": ("A shared shelf app for one university building. Students list textbooks they finished with, "
           "and others in the same building borrow them for a term.",
           "Second-year engineering students who buy expensive textbooks", "A small fee for each borrowed book",
           "I asked eight classmates. Five already borrow books through a chat group, but nobody has paid a fee."),
    "ar": ("تطبيق يذكّر مرضى السكري من كبار السن بمواعيد الدواء عبر مكالمة صوتية قصيرة، ويُعلم أحد الأبناء إن لم يرد المريض.",
           "كبار السن المصابون بالسكري وأبناؤهم", "اشتراك شهري يدفعه أحد الأبناء",
           "تحدثت مع ثلاث أسر. اثنتان منها تتصلان بالوالد يوميًا، ولم أسأل أحدًا عن الدفع بعد."),
}


def run(page, base, out, lang, width, height):
    problems = []
    page.on("console", lambda m: problems.append(m.text) if m.type in ("error", "warning") else None)
    page.on("pageerror", lambda e: problems.append(str(e)))
    page.goto(base, wait_until="networkidle")
    if lang == "ar":
        page.click("#language")
    page.evaluate("document.fonts.ready")
    name = f"{lang}-{width}"

    def shot(step, full=True):
        overflow = page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
        if overflow > 0:
            problems.append(f"{step}: page is {overflow}px too wide")
        page.screenshot(path=out / f"{name}-{step}.png", full_page=full)

    shot("1-filing")
    idea, user, revenue, answer = CASES[lang]
    page.fill("#idea", idea)
    page.fill("#target_user", user)
    page.fill("#revenue", revenue)
    page.click("#case-form button[type=submit]")
    page.wait_for_timeout(750)
    shot("2-opening", full=False)
    page.wait_for_selector("#defense.speaking .clip:nth-child(2):not(.unsaid)", timeout=300_000)
    shot("3-speaking", full=False)
    page.wait_for_selector("#stand:not([hidden])", timeout=300_000)
    page.wait_for_timeout(700)
    shot("4-stand", full=False)
    page.fill("#answer", answer)
    page.click("#stand button")
    for _ in range(3):  # The court throws out answers that break its rules, so press "Try again" as a user would.
        page.wait_for_selector("#verdict:not([hidden]), #retry:not([hidden])", timeout=150_000)
        if page.is_hidden("#retry"):
            break
        print(f"{name}: pressed Try again after:", page.inner_text("#status-text"))
        page.click("#retry")
    page.wait_for_selector("#verdict:not([hidden])", timeout=150_000)
    page.wait_for_selector("#status-text[data-i18n=s_done]", timeout=30_000)
    shot("5-verdict")
    page.locator("#verdict").screenshot(path=out / f"{name}-6-verdict-only.png")
    with page.expect_download() as download:
        page.click("#download")
    download.value.save_as(out / f"{name}-7-card.png")
    return problems


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    parser.add_argument("base")
    parser.add_argument("out", type=Path)
    parser.add_argument("--channel", default="msedge")
    parser.add_argument("--widths", type=int, nargs="+", default=[1440, 375])
    parser.add_argument("--langs", nargs="+", default=["en", "ar"], choices=["en", "ar"])
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    failed = False
    with sync_playwright() as p:
        browser = p.chromium.launch(channel=args.channel)
        for lang in args.langs:
            for width in args.widths:
                height = 900 if width >= 900 else 812
                page = browser.new_page(viewport={"width": width, "height": height})
                try:
                    problems = run(page, args.base, args.out, lang, width, height)
                except Exception as exc:
                    problems = [f"{type(exc).__name__}: {exc}", page.inner_text("#status-text")]
                page.close()
                failed |= bool(problems)
                print(f"{lang} {width}px:", "OK" if not problems else problems)
        browser.close()
    sys.exit(failed)


if __name__ == "__main__":
    main()
