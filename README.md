<img src="docs/header.svg" width="100%" alt="A front page prints the name Verdikt, then a red stamp reading Fix it first slams down">

<div align="center">

**Put your idea on trial: two AI sides argue, a Judge questions you, and you get a verdict.**

# [Tips Hindawi](https://www.tipshindawi.com/) Challenge (Nov–Dec) 2026

This repository is my official submission for the [**Tips Hindawi**](https://www.tipshindawi.com/) **Challenge (Nov–Dec) 2026**.

[Overview](#project-overview) &nbsp;|&nbsp; [Characters](#meet-the-characters) &nbsp;|&nbsp; [How to run it](#how-to-run-it) &nbsp;|&nbsp; [Features](#features) &nbsp;|&nbsp; [Folder structure](#folder-structure) &nbsp;|&nbsp; [Demo](#demo) &nbsp;|&nbsp; [Results](#results)

</div>

## Participant

| Field | Value |
| --- | --- |
| **Full Name** | Rahma Asem Dawi |
| **Project Name** | Verdikt |
| **GitHub Username** | [RahmaDawy](https://github.com/RahmaDawy) |
| **Challenge Batch** | Nov–Dec 2026 |
| **Training Program** | Large Language Models (LLMs) Program |
| **Organization** | [**Edrak for Ai**](https://edrak4ai.com/en) |


<img src="docs/divider.svg" width="100%" alt="">

## Project Overview

Verdikt is a website in English and Arabic that puts a project idea on trial and prints the result as a front page. You write the idea, who it is for and how it makes money. An AI Prosecutor attacks it and an AI Defender replies. The Judge asks you one hard question, then rules: **Build it**, **Fix it first** or **Drop it**.

Chatbots often praise weak ideas. Here, one role has the job of finding the weaknesses, and the Judge is told not to flatter.

> [!NOTE]
> The front page is an AI simulation, not real news. The verdict is an AI opinion, not market research, and it can be wrong.

<img src="docs/trial-flow.svg" width="100%" alt="How it works: your idea, then the trial, then your answer, then the verdict">

### Meet the characters

<table>
  <tr>
    <td width="50%" align="center"><img src="docs/prosecutor.svg" width="220" alt="The Prosecutor: a man in glasses and a vermilion robe, holding a case file and raising a finger"></td>
    <td width="50%" align="center"><img src="docs/defender.svg" width="220" alt="The Defender: a woman in gold earrings and a blue robe, holding a law book and opening her hand"></td>
  </tr>
  <tr>
    <td align="center"><b>Prosecutor.</b> Attacks your idea and looks for reasons it could fail.</td>
    <td align="center"><b>Defender.</b> Stands up for your idea and answers the doubts.</td>
  </tr>
</table>


<img src="docs/divider.svg" width="100%" alt="">

## How to run it

The site runs on your own computer at http://localhost:8000. Choose your system below.

> [!IMPORTANT]
> The first start needs an internet connection and can take several minutes. It installs the Python packages and downloads about 470 MB for the model that searches the notes. Later starts skip this.

<details open>
<summary><b>Windows</b></summary>

<br>

1. **Install Python 3.11 or newer** from https://www.python.org/downloads/. In the installer, tick **Add python.exe to PATH**.

2. **Download the project.** On the GitHub page choose **Code > Download ZIP**, then right-click the ZIP and choose **Extract All**. Or use git, with the address from the **Code** button:

   ```powershell
   git clone https://github.com/RahmaDawy/Verdikt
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

</details>

<details>
<summary><b>macOS and Linux</b></summary>

<br>

1. **Install Python 3.11 or newer** from https://www.python.org/downloads/. On Ubuntu 24.04 or newer you can use this instead:

   ```bash
   sudo apt install python3 python3-venv
   ```

2. **Download the project.** On the GitHub page choose **Code > Download ZIP** and unzip it. Or use git, with the address from the **Code** button:

   ```bash
   git clone https://github.com/RahmaDawy/Verdikt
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

</details>

### If something goes wrong

| Problem | What to do |
| --- | --- |
| **Python not found** | Install Python 3.11 or newer from https://www.python.org/downloads/. On Windows, tick **Add python.exe to PATH**. Then open a new window and start again. |
| **The key is missing or not accepted** | Check that the file is named `.env`, not `.env.txt`, and that the key comes right after `NVIDIA_API_KEY=`. Save it, stop the server and start it again. |
| **"This model is not available to your key"** | NVIDIA decides which models each account can use. Set `CHAT_MODEL` in `.env` to another chat model listed at https://build.nvidia.com/models and start again. |
| **Port 8000 is already in use** | The site may already be running, so try http://localhost:8000. If not, close the other program that uses the port, which can be a Docker container, and start again. |
| **Usage limit reached** | Wait a minute and try again. NVIDIA sets the limit for each account. No result is made up in the meantime. |
| **No internet** | The first start and live trials need a connection. Reconnect and try again. The recorded trial works without one. |
| **"The note-search model could not be loaded"** | The download was interrupted. Check the connection and try the trial again. |


<img src="docs/divider.svg" width="100%" alt="">

## Features

| Feature | What it does |
| --- | --- |
| **A full trial** | Three points against, three replies, one question to you, and a verdict. |
| **Visible sources** | Each point shows the note it used as a footnote you can open. |
| **Labelled assumptions** | A point with no supporting note must say what it assumes. |
| **Scores with reasons** | Problem, market, originality and difficulty, each out of 10. |
| **Next steps** | Three small tests to run, and a front page to download as a PNG. |
| **Easy to try** | Example ideas fill in the form, in both languages. |
| **A recorded trial** | Replays a real earlier run, labelled as recorded, with no API key. |
| **English and Arabic** | Arabic has a full right-to-left layout and its own typefaces: Lalezar for headlines and Noto Naskh Arabic for text. |
| **Motion you can skip** | You can pause the news ticker, skip the trial animations, or use the reduced-motion setting. |

### How the court is kept honest

| Rule | How it is applied |
| --- | --- |
| Only retrieved notes can be cited | Code rejects any other note ID |
| No new percentages, money amounts or large counts | Code rejects figures that are not in the case or notes. Proposed test targets are exempt |
| The decision must fit the scores | Code rejects "Build it" when problem or market is below 6, and "Drop it" when both are above 4 |
| No words from another language | Code rejects stray words, such as English inside Arabic. Brand names, technical terms and your own words are allowed |
| No invented competitors, quotes or sources | Prompt only. Code cannot fully check this, so read the arguments critically |
| User text is data, not instructions | It is escaped inside a data block, and the prompts say to ignore instructions in it. This lowers the risk but cannot remove it |

An answer that breaks a rule is retried once, or up to twice when an Arabic answer contains stray foreign words. If every attempt fails, the site shows an error instead of a result.


<img src="docs/divider.svg" width="100%" alt="">

## Technologies Used

| Part | Tools |
| --- | --- |
| **Backend** | Python, FastAPI, Pydantic |
| **AI** | LangChain with NVIDIA's OpenAI-compatible API |
| **Chat model** | `nvidia/nemotron-3.5-super-vl-120b-a12b`. The address, model and key name can be changed in `.env` |
| **Note search (RAG)** | `intfloat/multilingual-e5-small`, run on your computer through FastEmbed with no key. NumPy finds the closest five of 16 notes by cosine similarity |
| **Notes** | 16 short Markdown notes in both languages, written for this project |
| **Frontend** | Plain HTML, CSS and JavaScript with the Web Animations API, and no build step |
| **Tests** | pytest with a mocked model, and Playwright for browser checks |


<img src="docs/divider.svg" width="100%" alt="">

## Folder Structure

```text
Verdikt/
├── run.bat                  Starts the site on Windows
├── run.sh                   Starts the site on macOS and Linux
├── run.py                   Setup steps shared by both start files
├── .env.example             Settings to copy into .env
├── requirements.txt         Exact package versions
├── requirements.in          Main packages, used to make requirements.txt
├── requirements-dev.txt     Extra packages for the tests
├── pytest.ini               Test settings
│
├── app/
│   ├── main.py              Web server, routes and request limits
│   ├── court.py             The trial, and the checks on every AI answer
│   ├── prompts.py           Instructions for the Prosecutor, Defender and Judge
│   ├── schemas.py           The required shape of inputs and AI answers
│   ├── notes.py             Loads and searches the notes
│   ├── recordings.py        Saves and loads recorded trials
│   ├── notes/               16 notes in English and Arabic
│   ├── recorded/            One real recorded trial per language
│   └── static/              The website
│       ├── index.html       Page structure
│       ├── style.css        Front-page design, for both text directions
│       ├── main.js          Runs the trial on the page
│       ├── motion.js        Animations and the skip button
│       ├── i18n.js          English and Arabic text
│       ├── examples.js      Example ideas for the form
│       ├── card.js          Draws the front page to download
│       ├── characters.js    The two characters and their speech bubbles
│       ├── prosecutor.svg   Drawing of the Prosecutor
│       ├── defender.svg     Drawing of the Defender
│       └── favicon.svg      Tab icon
│
├── scripts/
│   ├── compare.py           Runs 5 ideas with and without the notes
│   ├── record_trial.py      Records a new real trial
│   └── browser_check.py     Runs live trials in a browser and takes screenshots
│
├── tests/
│   ├── test_court.py        The tests
│   ├── fakes.py             Stand-ins for the AI models
│   └── fake_server.py       The site with a mocked model, for layout checks
│
├── results/                 Saved answers and table from the comparison
└── docs/                    Animated SVGs and screenshots
```


<img src="docs/divider.svg" width="100%" alt="">

## Installation

Follow [How to run it](#how-to-run-it). `run.bat` and `run.sh` create a private environment in `.venv`, install the exact package versions in `requirements.txt`, start the server and open the browser.

### Run the tests

No key is needed. Start the site once first, so the environment exists.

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


<img src="docs/divider.svg" width="100%" alt="">

## Usage

1. Choose English or Arabic.
2. Write any idea, or press an example to fill the form for you. Then press **Start the trial**.
3. Read both sides. Open a footnote to see the note behind a point.
4. Answer the Judge.
5. Read your front page, plan the three next steps, and download the page as an image if you want it.

Every argument, question and verdict is generated live for the idea you typed. If the AI service fails or reaches its limit, the site says so and shows no result.

### Recorded trial

Press **Watch a recorded trial** to replay a real run in either language without a key. The answers to the Judge in these recordings were written for testing. The AI wrote everything else during the run. To record a new one with your key, use `en` or `ar`:

```powershell
.venv\Scripts\python scripts\record_trial.py en
```

Your text is sent to NVIDIA's API. This site has no database and does not store it.


<img src="docs/divider.svg" width="100%" alt="">

## Demo

Every picture here is a screenshot of the running app or an image it made. The verdicts and front pages come from live trials on 29 December 2026. Pictures from the recorded trial are marked.

<table>
  <tr>
    <th width="50%">English</th>
    <th width="50%">Arabic</th>
  </tr>
  <tr>
    <td><img src="docs/screenshots/en-1440-1-filing.png" alt="First screen in English: the Verdikt masthead, the two characters and the idea form"></td>
    <td><img src="docs/screenshots/ar-1440-1-filing.png" alt="First screen in Arabic, laid out right to left"></td>
  </tr>
  <tr>
    <td valign="top"><img src="docs/screenshots/en-1440-6-verdict-only.png" alt="A live English verdict on a front page, stamped Fix it first"></td>
    <td valign="top"><img src="docs/screenshots/ar-1440-6-verdict-only.png" alt="A live Arabic verdict on a front page, stamped Drop it"></td>
  </tr>
</table>

<div align="center">

**The two sides argue, with an open footnote** (recorded trial)

<img src="docs/screenshots/en-1440-3-speaking.png" width="85%" alt="Arguments from the Prosecutor and Defender as torn newspaper clippings">

<br><br>

**The Judge questions you** (live trial)

<img src="docs/screenshots/en-1440-4-stand.png" width="85%" alt="The Judge's question in a box titled Witness interview">

<br><br>

**Front pages to download** (live trials)

<img src="docs/screenshots/en-1440-7-card.png" width="38%" alt="Downloaded front page in English"> &nbsp;&nbsp; <img src="docs/screenshots/ar-1440-7-card.png" width="38%" alt="Downloaded front page in Arabic">

</div>

<details>
<summary><b>See it on a phone</b> (the verdict is from the recorded trial)</summary>

<br>

<div align="center"><img src="docs/screenshots/en-375-1-filing.png" width="300" alt="First screen in English on a phone"> &nbsp;&nbsp; <img src="docs/screenshots/ar-375-6-verdict-only.png" width="300" alt="Arabic front page on a phone, from the recorded trial"></div>

</details>


<img src="docs/divider.svg" width="100%" alt="">

## Results

**An informal comparison.** The same 5 ideas went through a full trial with the notes and again without them, on 27 December 2026. Each idea had the same fixed answer to the Judge both times. There was one run for each version, so small differences may be chance.

Each cell shows **with notes / without notes**. The verdict was the same both times.

| Idea | Verdict | Problem | Market | Originality | Difficulty | Points citing a note |
| --- | --- | :---: | :---: | :---: | :---: | :---: |
| **Textbook shelf** | Fix it first | 6 / 6 | 4 / 4 | 5 / 4 | 3 / 3 | 3 of 6 / 0 of 6 |
| **Dream social network** | Drop it | 2 / 3 | 2 / 3 | 4 / 4 | 5 / 6 | 5 of 6 / 0 of 6 |
| **Clinic no-show calls** | Fix it first | 7 / 6 | 4 / 4 | 5 / 5 | 4 / 4 | 5 of 6 / 0 of 6 |
| **Home tutor marketplace** | Fix it first | 5 / 6 | 5 / 5 | 5 / 4 | 6 / 6 | 6 of 6 / 0 of 6 |
| **Smart water bottle** | Drop it | 3 / 4 | 3 / 3 | 4 / 3 | 5 / 6 | 5 of 6 / 0 of 6 |

The full table, with assumptions and retries, is in [results/comparison.md](results/comparison.md).

### What happened

* **The verdicts did not change.** All 5 ideas got the same decision with and without the notes, and no score moved by more than 1 point.
* **The arguments changed.** With the notes, 24 of 30 points cited one. For the home tutor marketplace, the Prosecutor raised the commission being avoided and the difficulty of attracting both sides. Without the notes, it raised trust, tired students and running costs instead.
* **The assumption counts are not a fair contest.** They are in the full table. A point without a note must state an assumption, so the "6 of 6" without notes comes from the rule itself.
* **Notes can be misused.** In the clinic trial, the Prosecutor applied the commission note to patients, although the clinic pays a subscription.

So in this small test, the notes made the arguments easier to trace but did not make the verdicts different. Every question, argument and verdict is saved in [results/comparison.json](results/comparison.json). Run it yourself with `scripts/compare.py`.

### Known limits seen in real runs

* The Judge can overstate an answer. In the English screenshot, "nobody has paid a fee" became "zero willingness to pay among eight classmates".
* The model sometimes mixes foreign words into Arabic. While these screenshots were made, one Arabic trial had its verdict rejected twice for this, so the site showed an error and no verdict. A second trial worked. Arabic answers now get one more retry, which makes this less likely but does not rule it out.
* The Defender sometimes concedes a point and offers a repair instead of arguing back.
* In a small check of the note search, 24 of 32 expected notes were among the five retrieved, for 20 test ideas in both languages. The expected matches were chosen by hand, so this is only a rough guide.


<img src="docs/divider.svg" width="100%" alt="">

## Future Improvements

* Let people who work with startups review the notes and add to them.
* Repeat each comparison several times to see how much the verdicts vary.
* Ask Arabic-speaking users to review the wording of real Arabic trials.


<img src="docs/divider.svg" width="100%" alt="">

## About the Challenge

This project was developed as part of the [**Tips Hindawi**](https://www.tipshindawi.com/) **Challenge (Nov–Dec) 2026**.

[Tips Hindawi](https://www.tipshindawi.com/) is the internships department of [**Edrak for Ai**](https://edrak4ai.com/en), and the challenge encourages participants to build real-world projects, apply practical skills, and showcase their work through GitHub.

For more information about the challenge, training programs, and upcoming batches, visit the official [Tips Hindawi](https://www.tipshindawi.com/) website.


<img src="docs/divider.svg" width="100%" alt="">

## License

This project is shared for educational and portfolio purposes.
