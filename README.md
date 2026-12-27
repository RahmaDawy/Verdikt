# 🚀 [Tips Hindawi](https://www.tipshindawi.com/) Challenge (nov-dec) 2026

![A case file opens and a red verdict stamp lands on it](docs/header.svg)

> 🏆 This repository is my official submission for the [ **Tips Hindawi** ](https://www.tipshindawi.com/) **Challenge (nov-dec) 2026**.

## 👤 Participant

| Field            | Value                                |
| ---------------- | ------------------------------------ |
| Full Name        | Rahma Asem Dawi                      |
| Project Name     | AI Idea Court                        |
| GitHub Username  | [RahmaDawy](https://github.com/RahmaDawy) |
| Challenge Batch  | June–July 2026                       |
| Training Program | Large Language Models (LLMs) Program |
| Organization     | [**Edrak for Ai**](https://edrak4ai.com/en)                         |

---

# ▶️ How to run it

The site runs on your own computer at http://localhost:8000. You need an internet connection for live trials and for the first start. The first start downloads about 470 MB for the model that searches the notes, plus the Python packages. Later starts skip this.

## Windows

1. **Install Python 3.11 or newer** from https://www.python.org/downloads/. In the installer, tick **Add python.exe to PATH**.

2. **Download the project.** On the GitHub page choose **Code > Download ZIP**, then right-click the ZIP and choose **Extract All**. Or use git, with the address from the **Code** button:

   ```powershell
   git clone https://github.com/RahmaDawy/ai-idea-court
   ```

3. **Open the project folder**, the one that contains `run.bat`. Click the address bar of the folder window, type `powershell` and press Enter.

4. **Get a free NVIDIA API key.** Sign in or create an account at https://build.nvidia.com/settings/api-keys, generate a key and copy it. NVIDIA may ask you to verify your account first. You can skip steps 4 and 5 if you only want to watch the recorded trial.

5. **Save the key in a file named `.env`:**

   ```powershell
   copy .env.example .env
   notepad .env
   ```

   Paste the key right after `NVIDIA_API_KEY=`, then save and close Notepad.

6. **Start the site:**

   ```powershell
   .\run.bat
   ```

   The first start can take several minutes, depending on your connection. If you double-click `run.bat` instead and Windows shows a blue warning, choose **More info > Run anyway**.

7. **Open http://localhost:8000** if the browser does not open by itself.

8. **To stop the server**, press `Ctrl+C` in the same window. If Windows asks "Terminate batch job (Y/N)?", type `Y` and press Enter.

## macOS and Linux

1. **Install Python 3.11 or newer** from https://www.python.org/downloads/. On Ubuntu 24.04 or newer you can use this instead:

   ```bash
   sudo apt install python3 python3-venv
   ```

2. **Download the project.** On the GitHub page choose **Code > Download ZIP** and unzip it. Or use git, with the address from the **Code** button:

   ```bash
   git clone https://github.com/RahmaDawy/ai-idea-court
   ```

3. **Open a terminal in the project folder**, the one that contains `run.sh`. Type `cd` and a space, drag the folder into the terminal, and press Enter.

4. **Get a free NVIDIA API key.** Sign in or create an account at https://build.nvidia.com/settings/api-keys, generate a key and copy it. NVIDIA may ask you to verify your account first. You can skip steps 4 and 5 if you only want to watch the recorded trial.

5. **Save the key in a file named `.env`:**

   ```bash
   cp .env.example .env
   nano .env
   ```

   Paste the key right after `NVIDIA_API_KEY=`. Press `Ctrl+O` then Enter to save, and `Ctrl+X` to close.

6. **Allow the start file to run** (once only), **then start the site:**

   ```bash
   chmod +x run.sh
   ./run.sh
   ```

   The first start can take several minutes, depending on your connection.

7. **Open http://localhost:8000** if the browser does not open by itself.

8. **To stop the server**, press `Ctrl+C` in the same terminal.

## If something goes wrong

| Problem | What to do |
| --- | --- |
| **Python not found** | Install Python 3.11 or newer from https://www.python.org/downloads/. On Windows, tick **Add python.exe to PATH**. Then open a new window and start again. |
| **The key is missing or not accepted** | Check that the file is named `.env`, not `.env.txt`, and that the key comes right after `NVIDIA_API_KEY=`. Save it, stop the server and start it again. |
| **"This model is not available to your key"** | NVIDIA decides which models each account can use. Set `CHAT_MODEL` in `.env` to another chat model listed at https://build.nvidia.com/models and start again. |
| **Port 8000 is already in use** | The site may already be running, so try http://localhost:8000. If not, close the other program that uses the port, which can be a Docker container, and start again. |
| **Usage limit reached** | Wait a minute and try again. NVIDIA sets the limit for each account. No result is made up in the meantime. |
| **No internet** | The first start and live trials need a connection. Reconnect and try again. The recorded trial works without one. |
| **"The note-search model could not be loaded"** | The download was interrupted. Check the connection and try the trial again. |

---

# 📖 Project Overview

AI Idea Court is a website in English and Arabic that puts a project idea on trial. You file the idea, its target user and how it makes money. An AI Prosecutor attacks it and an AI Defender replies. The Judge asks you one hard question, then rules: **Build it**, **Fix it first** or **Drop it**.

Chatbots often praise weak ideas. Here, one role has the job of finding the weaknesses, and the Judge is told not to flatter.

**The verdict is an AI opinion, not market research. It can be wrong.**

![The trial flow: case file, Prosecutor, Defender, Judge's question, verdict](docs/trial-flow.svg)

---

# ✨ Features

* **A full trial:** three points against, three replies, one question to you, and a verdict.
* **Visible sources:** each point shows the note it used as an exhibit you can open.
* **Labelled assumptions:** a point with no supporting note must say what it assumes.
* **Scores with reasons:** problem, market, originality and difficulty, each out of 10.
* **Next steps:** three tests to run this week, and a verdict card to download as a PNG.
* **Easy to try:** example ideas fill in the form, in both languages.
* **A recorded trial:** replays a real earlier run, labelled as recorded, with no API key.
* **English and Arabic:** Arabic has a full right-to-left layout and its own typefaces.
* **Motion you can skip:** there is a skip button, and the site respects the reduced-motion setting.

**How the court is kept honest**

| Rule | How it is applied |
| --- | --- |
| Only retrieved notes can be cited | Code rejects any other note ID |
| No new percentages, money amounts or large counts | Code rejects figures that are not in the case or notes. Proposed test targets are exempt |
| The decision must fit the scores | Code rejects "Build it" when problem or market is below 6, and "Drop it" when both are above 4 |
| No words from another language | Code rejects stray words, such as English inside Arabic. Brand names, technical terms and your own words are allowed |
| No invented competitors, quotes or sources | Prompt only. Code cannot fully check this, so read the arguments critically |
| User text is data, not instructions | It is escaped inside a data block, and the prompts say to ignore instructions in it. This lowers the risk but cannot remove it |

An answer that breaks a rule is retried once. If it fails again, the site shows an error instead of a verdict.

---

# 🛠️ Technologies Used

* **Backend:** Python, FastAPI, Pydantic
* **AI:** LangChain with NVIDIA's OpenAI-compatible API. The default model is `nvidia/nemotron-3.5-super-vl-120b-a12b`. The address, model and key name can be changed in `.env`
* **Retrieval (RAG):** 16 short Markdown notes in both languages, written for this project. `intfloat/multilingual-e5-small` turns them into vectors on your computer through FastEmbed, with no key. NumPy finds the closest five by cosine similarity
* **Frontend:** plain HTML, CSS and JavaScript with the Web Animations API, and no build step
* **Tests:** pytest with a mocked model, and Playwright for browser checks

```
run.bat       starts the site on Windows (run.sh on macOS and Linux)
app/          server, prompts, checks, notes and the website (app/static)
tests/        tests with a mocked model
scripts/      comparison, trial recorder and browser check
docs/         animated SVGs and screenshots
```

---

# ⚙️ Installation

Follow **How to run it** near the top of this page. `run.bat` and `run.sh` create a private environment in `.venv`, install the exact package versions in `requirements.txt`, start the server and open the browser.

**Run the tests** (no key needed). Start the site once first, so the environment exists.

```powershell
# Windows
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python -m pytest
```

```bash
# macOS and Linux
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m pytest
```

---

# 🚀 Usage

1. Choose English or Arabic.
2. Fill in the case file with any idea, or press an example to fill the form for you. Then press **File the case**.
3. Read both sides. Open an exhibit to see the note behind a point.
4. Answer the Judge.
5. Read the verdict, plan the three tests, and download the card if you want it.

Every argument, question and verdict is generated live for the idea you typed. If the AI service fails or reaches its limit, the site says so and shows no result.

**Recorded trial:** press **Watch a recorded trial** to replay a real run in either language without a key. The answers to the Judge in these recordings were written for testing. The AI wrote everything else during the run. To record a new one with your key, use `en` or `ar`:

```powershell
.venv\Scripts\python scripts\record_trial.py en
```

Your text is sent to NVIDIA's API. This site has no database and does not store it.

---

# 📸 Demo

These screenshots come from live trials in the running app.

| English | Arabic |
| --- | --- |
| ![The case form in English](docs/screenshots/en-1440-1-filing.png) | ![The case form in Arabic, right to left](docs/screenshots/ar-1440-1-filing.png) |
| ![A live English verdict: Fix it first](docs/screenshots/en-1440-6-verdict-only.png) | ![A live Arabic verdict: Fix it first](docs/screenshots/ar-1440-6-verdict-only.png) |

**The Prosecutor speaking**

![The Prosecutor's points appear while the Defender waits](docs/screenshots/en-1440-3-speaking.png)

| Verdict card | Arabic card | Arabic on a phone |
| --- | --- | --- |
| <img src="docs/screenshots/en-1440-7-card.png" width="260" alt="Verdict card in English"> | <img src="docs/screenshots/ar-1440-7-card.png" width="260" alt="Verdict card in Arabic"> | <img src="docs/screenshots/ar-375-6-verdict-only.png" width="160" alt="Arabic verdict on a phone"> |

---

# 📈 Results

**An informal comparison.** The same 5 ideas went through a full trial with the notes and again without them, on 27 December 2026. Each idea had the same fixed answer to the Judge both times. There was one run per row, so small differences may be chance.

| Idea | Notes | Verdict | Problem | Market | Originality | Difficulty | Points citing a note | Points with an assumption | Retries |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Textbook shelf | with | fix | 6 | 4 | 5 | 3 | 3 of 6 | 6 of 6 | 1 |
| Textbook shelf | without | fix | 6 | 4 | 4 | 3 | 0 of 6 | 6 of 6 | 0 |
| Dream social network | with | drop | 2 | 2 | 4 | 5 | 5 of 6 | 1 of 6 | 1 |
| Dream social network | without | drop | 3 | 3 | 4 | 6 | 0 of 6 | 6 of 6 | 0 |
| Clinic no-show calls | with | fix | 7 | 4 | 5 | 4 | 5 of 6 | 2 of 6 | 0 |
| Clinic no-show calls | without | fix | 6 | 4 | 5 | 4 | 0 of 6 | 6 of 6 | 0 |
| Home tutor marketplace | with | fix | 5 | 5 | 5 | 6 | 6 of 6 | 0 of 6 | 0 |
| Home tutor marketplace | without | fix | 6 | 5 | 4 | 6 | 0 of 6 | 6 of 6 | 0 |
| Smart water bottle | with | drop | 3 | 3 | 4 | 5 | 5 of 6 | 2 of 6 | 0 |
| Smart water bottle | without | drop | 4 | 3 | 3 | 6 | 0 of 6 | 6 of 6 | 0 |

**What happened**

* **The verdicts did not change.** All 5 ideas got the same decision with and without the notes, and no score moved by more than 1 point.
* **The arguments changed.** With the notes, 24 of 30 points cited one. For the home tutor marketplace, the Prosecutor raised the commission being avoided and the difficulty of attracting both sides. Without the notes, it raised trust, tired students and running costs instead.
* **The assumption counts are not a fair contest.** A point without a note must state an assumption, so the "6 of 6" without notes comes from the rule itself.
* **Notes can be misused.** In the clinic trial, the Prosecutor applied the commission note to patients, although the clinic pays a subscription.

So in this small test, the notes made the arguments easier to trace but did not make the verdicts different. Every question, argument and verdict is saved in `results/comparison.json`. Run it yourself with `scripts/compare.py`.

**Known limits seen in real runs**

* The Judge can overstate an answer. In the English screenshot, "nobody has paid a fee" became "users will not pay for it".
* The Defender sometimes concedes a point and offers a repair instead of arguing back.
* In a small check of the note search, 24 of 32 expected notes were among the five retrieved, for 20 test ideas in both languages. The expected matches were chosen by hand, so this is only a rough guide.

---

# 🔮 Future Improvements

* Let people who work with startups review the notes and add to them.
* Repeat each comparison several times to see how much the verdicts vary.
* Ask Arabic-speaking users to review the wording of real Arabic trials.

---

# 📚 About the Challenge

This project was developed as part of the [**Tips Hindawi**](https://www.tipshindawi.com/) **Challenge (June–July) 2026**.

[Tips Hindawi](https://www.tipshindawi.com/) is the internships department of [**Edrak for Ai**](https://edrak4ai.com/en), and the challenge encourages participants to build real-world projects, apply practical skills, and showcase their work through GitHub.

For more information about the challenge, training programs, and upcoming batches, visit the official [Tips Hindawi](https://www.tipshindawi.com/) website.

---

# 📄 License

This project is shared for educational and portfolio purposes.
