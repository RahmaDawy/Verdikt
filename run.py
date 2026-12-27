"""Prepares and starts AI Idea Court. Use run.bat (Windows) or run.sh (macOS/Linux).

Uses only the standard library, because it runs before the packages are installed.
"""
import hashlib
import os
import shutil
import socket
import subprocess
import sys
import threading
import time
import urllib.request
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENV = ROOT / ".venv"
PYTHON = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
REQUIREMENTS = ROOT / "requirements.txt"
STAMP = VENV / "installed.txt"
PORT = 8000
URL = f"http://localhost:{PORT}"


class Problem(Exception):
    """A problem the person can fix. Shown as plain text."""


def quiet(command) -> subprocess.CompletedProcess:
    return subprocess.run([str(c) for c in command], cwd=ROOT, capture_output=True,
                          text=True, encoding="utf-8", errors="replace")


def check_port() -> None:
    # "localhost" can mean the IPv4 or the IPv6 address, so both must be free.
    for family, address in ((socket.AF_INET, "127.0.0.1"), (socket.AF_INET6, "::1")):
        try:
            with socket.socket(family) as probe:
                probe.settimeout(1)
                busy = probe.connect_ex((address, PORT)) == 0
        except OSError:
            continue  # This computer has no IPv6.
        if busy:
            raise Problem(
                f"Port {PORT} is already in use.\n"
                f"The site may already be running: try opening {URL}\n"
                "If not, close the other program that uses this port, then start again.\n"
                "It can also be a Docker container.")


def create_environment() -> None:
    if PYTHON.exists():
        try:
            if quiet([PYTHON, "-c", "import pip"]).returncode == 0:
                return
        except OSError:
            pass
        raise Problem(f"The folder {VENV} is damaged or was copied from another computer.\n"
                      "Delete that folder, then start again.")
    print("Creating the Python environment...", flush=True)
    result = quiet([sys.executable, "-m", "venv", VENV])
    if result.returncode:
        shutil.rmtree(VENV, ignore_errors=True)  # Only the half-made folder from the line above.
        extra = ""
        if sys.platform.startswith("linux"):
            extra = "\nOn Ubuntu or Debian, run: sudo apt install python3-venv"
        raise Problem("Python could not create its environment." + extra)


def install_packages() -> None:
    wanted = hashlib.sha256(REQUIREMENTS.read_bytes()).hexdigest()
    if STAMP.exists() and STAMP.read_text() == wanted:
        return
    print("Installing packages. The first time can take a few minutes...", flush=True)
    result = quiet([PYTHON, "-m", "pip", "install", "--disable-pip-version-check", "-r", REQUIREMENTS])
    if result.returncode:
        log = ROOT / "install-log.txt"
        log.write_text(result.stdout + result.stderr, encoding="utf-8")
        raise Problem("The packages could not be installed.\n"
                      "Check your internet connection, then start again.\n"
                      f"Details are in {log}")
    STAMP.write_text(wanted)


def read_env() -> dict[str, str]:
    env = ROOT / ".env"
    values = {}
    if env.exists():
        for line in env.read_text(encoding="utf-8-sig", errors="replace").splitlines():
            name, sign, value = line.partition("=")
            if sign and not name.strip().startswith("#"):
                values[name.strip()] = value.strip().strip("'\"")
    return values | {k: v for k, v in os.environ.items() if v.strip()}


def key_name() -> str:
    return read_env().get("CHAT_API_KEY_NAME") or "NVIDIA_API_KEY"


def has_key() -> bool:
    return bool(read_env().get(key_name(), "").strip())


def download_note_model() -> None:
    """The site can start without this model, so a failure here is only a warning."""
    if any((ROOT / ".models").rglob("*.onnx")):
        return
    print("Downloading the note-search model, about 470 MB. This happens once and can take a few minutes...", flush=True)
    result = quiet([PYTHON, "-c", "from app.notes import LocalEmbeddings; LocalEmbeddings().load()"])
    if result.returncode:
        print("The note-search model could not be downloaded. The site will start, and it will try again"
              " at the first live trial. Check your internet connection.", flush=True)


def explain_missing_key() -> None:
    if (ROOT / ".env").exists():
        first = "1. Open the file .env in this folder."
    elif (ROOT / ".env.txt").exists():
        first = "1. Your file is named .env.txt. Rename it to .env and open it."
    else:
        first = "1. Copy the file .env.example, name the copy .env, and open it."
    recorded = any((ROOT / "app" / "recorded").glob("*.json"))
    print("\nNo API key was found, so live trials will not work yet."
          + (" You can still watch the recorded trial." if recorded else "")
          + f"\nTo add a key:\n{first}"
          "\n2. Get a key at https://build.nvidia.com/settings/api-keys"
          f"\n3. Paste it after {key_name()}= and save the file."
          "\n4. Stop this server with Ctrl+C and start it again.\n", flush=True)


def open_browser_when_ready(server: subprocess.Popen) -> None:
    for _ in range(120):
        if server.poll() is not None:
            return
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{PORT}/", timeout=1).close()
        except OSError:
            time.sleep(0.5)
            continue
        print(f"\nAI Idea Court is running at {URL}\nTo stop it, press Ctrl+C in this window.\n", flush=True)
        if not os.environ.get("NO_BROWSER"):
            webbrowser.open(URL)
        return


def serve() -> None:
    print("Starting the server...", flush=True)
    server = subprocess.Popen(
        [str(PYTHON), "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1",
         "--port", str(PORT), "--log-level", "warning"], cwd=ROOT)
    threading.Thread(target=open_browser_when_ready, args=(server,), daemon=True).start()
    try:
        code = server.wait()
    except KeyboardInterrupt:
        # Ctrl+C reaches the server too. Give it time to close by itself.
        try:
            server.wait(timeout=5)
        except (subprocess.TimeoutExpired, KeyboardInterrupt):
            server.terminate()
        print("\nThe server has stopped.")
        return
    if code:
        raise Problem("The server stopped unexpectedly. The lines above may say why.")


def main() -> int:
    if sys.version_info < (3, 11):
        print(f"\nThis project needs Python 3.11 or newer. You have {sys.version.split()[0]}."
              "\nInstall a newer one from https://www.python.org/downloads/ and start again.")
        return 1
    try:
        check_port()
        create_environment()
        install_packages()
        download_note_model()
        if not has_key():
            explain_missing_key()
        serve()
    except Problem as problem:
        print(f"\n{problem}")
        return 1
    except KeyboardInterrupt:
        print("\nStopped.")
    except OSError as error:
        print(f"\nThe computer refused a file or program this project needs:\n{error}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
