import "./characters.js";
import { headline, label, lang, setLanguage, words } from "./i18n.js";
import { play, scene, show, typeset } from "./motion.js";
import { downloadCard } from "./card.js";
import { examples } from "./examples.js";

const $ = (id) => document.getElementById(id);
let trial = null; // The whole trial lives here, in the browser only.

// --- Small builders. Model and user text only ever goes in through textContent.

function make(tag, className, ...children) {
  const el = document.createElement(tag);
  if (className) el.className = className;
  el.append(...children);
  return el;
}
const tr = (tag, key, className) => label(make(tag, className), key);

/** Text written by the court keeps the language the case was filed in. */
function spoken(el, text) {
  el.lang = trial.lang;
  el.dir = trial.lang === "ar" ? "rtl" : "ltr";
  el.textContent = text;
  return el;
}

// --- Server

class CourtError extends Error {}

async function ask(step, extra = {}) {
  if (trial.recorded) return trial.recorded[step];
  let response;
  try {
    response = await fetch(`/api/${step}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ lang: trial.lang, case: trial.case, ...extra }),
      signal: trial.abort.signal,
    });
  } catch (error) {
    if (error.name === "AbortError") throw error;
    throw new CourtError("network");
  }
  const body = await response.json().catch(() => ({}));
  if (!response.ok) throw new CourtError(body.error ?? "model_unavailable");
  return body;
}

const prior = (side) => trial[side].arguments.map(({ claim, reasoning }) => ({ claim, reasoning }));

// --- Status line and errors

function status(key) {
  label($("status-text"), key);
  $("status").classList.remove("failed");
  $("retry").hidden = true;
}

/** Runs a step. If it fails, explains why and offers to run the same step again. */
async function attempt(step) {
  const mine = trial;
  try {
    await step();
  } catch (error) {
    if (mine !== trial || error.name === "AbortError") return;
    if (!(error instanceof CourtError)) console.error(error);
    const code = error instanceof CourtError ? error.message : "model_unavailable";
    label($("status-text"), words.en[`e_${code}`] ? `e_${code}` : "e_model_unavailable");
    $("status").classList.add("failed");
    $("retry").hidden = false;
    $("retry").onclick = () => attempt(step);
    show($("trial"));
  }
}

// --- Trial scenes

function speaking(side) {
  for (const id of ["prosecution", "defense"]) {
    $(id).classList.toggle("speaking", id === side);
  }
}

/** One argument as a newspaper clipping. Notes it cites become footnotes that open. */
function buildPoint(argument, exhibits) {
  const lines = [];
  const add = (el) => { lines.push(el); return el; };
  const paper = make("div", "clip-paper");
  if (argument.responds_to) {
    paper.append(add(make("p", "responds", tr("span", "answersPoint"), ` ${argument.responds_to}`)));
  }
  paper.append(add(spoken(make("p", "claim"), argument.claim)));
  const reasoning = add(spoken(make("p", "reason"), argument.reasoning));
  argument.note_ids.forEach((_, i) => reasoning.append(make("sup", "", String(i + 1)), " "));
  paper.append(reasoning);
  if (argument.assumption) {
    paper.append(add(make("p", "assumption", tr("strong", "assumption"), " ",
      spoken(make("span"), argument.assumption))));
  }
  if (!argument.note_ids.length) paper.append(add(tr("p", "unsupported", "unsupported")));
  argument.note_ids.forEach((id, i) => {
    const note = exhibits.find((n) => n.id === id);
    paper.append(add(make("details", "exhibit",
      make("summary", "", make("span", "exhibit-id", tr("span", "exhibit"), ` ${i + 1}`),
        make("span", "", spoken(make("bdi", "exhibit-title"), note.title), ` (${note.id})`)),
      spoken(make("p"), note.text))));
  });
  return { clip: make("li", "clip", paper), lines };
}

async function speak(side) {
  const { arguments: args, exhibits } = trial[side];
  const points = args.map((a) => buildPoint(a, exhibits));
  for (const { clip, lines } of points) for (const el of [clip, ...lines]) el.classList.add("unsaid");
  $(side).querySelector(".points").replaceChildren(...points.map((p) => p.clip));
  status(`s_${side}_speaking`);
  speaking(side);
  show($(side));
  // Clippings slide in from the speaker's own side of the page.
  const from = (side === "prosecution") === (document.documentElement.dir === "ltr") ? -1 : 1;
  await scene(async () => {
    for (const { clip, lines } of points) {
      clip.classList.remove("unsaid");
      await play(clip, [{ transform: `translateX(${from * 115}%) rotate(${from * 7}deg)` }, { transform: "none" }],
        { duration: 480 });
      for (const el of lines) {
        el.classList.remove("unsaid");
        await typeset(el);
      }
    }
  });
}

async function openCase() {
  const parts = [...$("docket").querySelectorAll("h2, dl > div")];
  parts.forEach((el) => el.classList.add("unsaid"));
  await scene(async () => {
    for (const el of parts) {
      el.classList.remove("unsaid");
      await typeset(el);
    }
  });
}

async function hearProsecution(opening) {
  status("s_prosecution");
  const request = ask("prosecution");
  request.catch(() => {}); // Handled below, after the case is on the page.
  await opening;
  const mine = trial;
  const result = await request;
  if (mine !== trial) return;
  trial.prosecution = result;
  trial.defenseRequest = ask("defense", { prosecution: prior("prosecution") });
  trial.defenseRequest.catch(() => {});
  await speak("prosecution");
  if (mine === trial) await attempt(hearDefense);
}

async function hearDefense() {
  const mine = trial;
  status("s_defense");
  const request = trial.defenseRequest ?? ask("defense", { prosecution: prior("prosecution") });
  trial.defenseRequest = null; // A retry sends a new request.
  const result = await request;
  if (mine !== trial) return;
  trial.defense = result;
  trial.questionRequest = ask("question", { prosecution: prior("prosecution"), defense: prior("defense") });
  trial.questionRequest.catch(() => {});
  await speak("defense");
  if (mine === trial) await attempt(hearQuestion);
}

async function hearQuestion() {
  const mine = trial;
  status("s_question");
  speaking(null);
  const request = trial.questionRequest
    ?? ask("question", { prosecution: prior("prosecution"), defense: prior("defense") });
  trial.questionRequest = null;
  const { question } = await request;
  if (mine !== trial) return;
  trial.question = question;
  status("s_answer");
  spoken($("question"), question);
  if (trial.recorded) {
    $("answer").value = trial.recorded.answer;
    $("answer").readOnly = true;
  }
  label($("stand").querySelector("label"), trial.recorded ? "recordedAnswer" : "answerLabel");
  label($("give-answer"), trial.recorded ? "continueReplay" : "giveAnswer");
  $("stand").hidden = false;
  show($("stand"));
  await scene(() => typeset($("question")));
  if (mine === trial) $(trial.recorded ? "give-answer" : "answer").focus({ preventScroll: true });
}

async function hearVerdict() {
  const mine = trial;
  status("s_verdict");
  const verdict = await ask("verdict", {
    prosecution: prior("prosecution"), defense: prior("defense"),
    question: trial.question, answer: trial.answer,
  });
  if (mine !== trial) return;
  trial.verdict = verdict;
  await deliver(verdict);
  if (mine === trial) status("s_done");
}

function strongest(side, point) {
  return [spoken(make("p", "claim"), trial[side].arguments[point.argument_number - 1].claim),
    spoken(make("p"), point.why)];
}

async function deliver(v) {
  const title = spoken($("headline"), headline(trial.lang, v.decision, trial.case.idea));
  title.classList.toggle("long", title.textContent.length > 48);
  spoken($("summary"), v.summary);
  label($("stamp"), v.decision);
  $("scores").replaceChildren(...["problem", "market", "originality", "difficulty"].map((name) => {
    const { score, reason } = v.scores[name];
    const boxes = Array.from({ length: 10 }, (_, i) => make("i", i < score ? "on" : "", make("b")));
    const track = make("span", "track", ...boxes);
    track.setAttribute("aria-hidden", "true");
    const value = make("bdi", "value", `${score}/10`);
    value.dir = "ltr";
    const measure = make("th", "", tr("span", name));
    measure.scope = "row";
    if (name === "difficulty") measure.append(" ", tr("small", "difficultyNote"));
    return make("tr", "", measure, make("td", "", value, track), spoken(make("td"), reason));
  }));
  $("best-prosecution").replaceChildren(...strongest("prosecution", v.strongest_prosecution));
  $("best-defense").replaceChildren(...strongest("defense", v.strongest_defense));
  $("tests").replaceChildren(...v.tests.map((t) => make("li", "",
    spoken(make("p", "claim"), t.action),
    make("p", "", tr("strong", "passIf"), " ", spoken(make("span"), t.success_sign)))));

  const front = $("front"), stamp = $("stamp");
  $("verdict").hidden = false;
  show($("verdict"));
  title.focus({ preventScroll: true });
  front.classList.add("unscored");
  stamp.classList.add("unsaid");
  await scene(async () => {
    await play(front, [{ transform: "translateY(70vh) rotate(5deg)" }, { transform: "none" }], { duration: 520 });
    await typeset(title);
    stamp.classList.remove("unsaid");
    await play(stamp, [
      { opacity: 0, transform: "rotate(4deg) scale(3)" },
      { opacity: 1, transform: "rotate(-7deg) scale(1)" },
    ], { duration: 230, delay: 250, easing: "cubic-bezier(.7,0,1,.6)" });
    await play(front, [0, -7, 6, -3, 0].map((x) => ({ transform: `translate(${x}px, ${-x / 2}px)` })),
      { duration: 200, easing: "linear" });
    front.classList.remove("unscored");
    await Promise.all([...front.querySelectorAll(".on b")].map((el, i) => play(el,
      [{ transform: "scaleX(0)" }, { transform: "scaleX(1)" }], { duration: 120, delay: i * 30 })));
  });
  front.classList.remove("unscored");
  stamp.classList.remove("unsaid");
}

// --- Forms

function fieldError(id, key) {
  const box = $(`${id}-error`);
  box.hidden = !key;
  if (key) label(box, key);
  $(id).setAttribute("aria-invalid", String(Boolean(key)));
  return Boolean(key);
}

$("case-form").addEventListener("submit", (event) => {
  event.preventDefault();
  const value = (id) => $(id).value.trim();
  const bad = [
    fieldError("idea", value("idea").length < 20 && "e_too_short_idea"),
    fieldError("target_user", value("target_user").length < 3 && "e_too_short"),
    fieldError("revenue", value("revenue").length < 3 && "e_too_short"),
  ];
  if (bad.includes(true)) {
    $(["idea", "target_user", "revenue"][bad.indexOf(true)]).focus();
    return;
  }
  openTrial({
    lang: lang(), abort: new AbortController(),
    case: { idea: value("idea"), target_user: value("target_user"), revenue: value("revenue") },
  });
});

function openTrial(next) {
  trial = next;
  for (const id of ["recorded-tag", "recorded-note", "front-recorded"]) $(id).hidden = !trial.recorded;
  if (trial.recorded) $("recorded-source").textContent = `${trial.recorded.recorded_on}, ${trial.recorded.model}`;
  $("d-idea").textContent = trial.case.idea;
  $("d-user").textContent = trial.case.target_user;
  $("d-revenue").textContent = trial.case.revenue;
  $("filing").hidden = true;
  $("trial").hidden = false;
  document.body.classList.add("in-trial");
  scrollTo(0, 0);
  speaking(null);
  const opening = openCase();
  attempt(() => hearProsecution(opening));
}

// --- Examples and the recorded trial

function offerExamples() {
  $("examples").replaceChildren(...examples[lang()].map((example) => {
    const button = make("button", "example", example.name);
    button.type = "button";
    button.addEventListener("click", () => {
      for (const id of ["idea", "target_user", "revenue"]) {
        $(id).value = example[id];
        fieldError(id, false);
      }
    });
    return button;
  }));
}

let recorded = []; // Languages with a saved real run.
fetch("/api/recordings").then((r) => (r.ok ? r.json() : [])).then((languages) => {
  recorded = languages;
  $("replay-offer").hidden = !recorded.length;
}).catch(() => {});

$("replay").addEventListener("click", async () => {
  const language = recorded.includes(lang()) ? lang() : recorded[0];
  let saved;
  try {
    const response = await fetch(`/api/recordings/${language}`);
    if (!response.ok) throw new Error("No recording");
    saved = await response.json();
  } catch {
    label($("replay-offer").querySelector("p"), "e_no_recording");
    return;
  }
  applyLanguage(language);
  openTrial({
    lang: language, abort: new AbortController(), case: saved.case,
    recorded: { ...saved, question: { question: saved.question } },
  });
});

$("stand").addEventListener("submit", (event) => {
  event.preventDefault();
  const answer = $("answer").value.trim();
  if (fieldError("answer", !answer && "e_answer")) { $("answer").focus(); return; }
  trial.answer = answer;
  $("answer").readOnly = true;
  $("stand").querySelector("button").hidden = true;
  attempt(hearVerdict);
});

$("again").addEventListener("click", () => {
  trial.abort.abort();
  trial = null;
  for (const id of ["prosecution", "defense"]) $(id).querySelector(".points").replaceChildren();
  $("case-form").reset();
  $("stand").reset();
  $("answer").readOnly = false;
  $("stand").querySelector("button").hidden = false;
  for (const id of ["stand", "verdict", "trial", "download-error"]) $(id).hidden = true;
  $("filing").hidden = false;
  document.body.classList.remove("in-trial");
  scrollTo(0, 0);
  $("idea").focus();
});

$("download").addEventListener("click", async () => {
  $("download-error").hidden = true;
  try {
    await downloadCard(trial);
  } catch (error) {
    console.error(error);
    $("download-error").hidden = false;
  }
});

function applyLanguage(next) {
  setLanguage(next);
  $("language").textContent = words[next].switchTo;
  $("language").lang = next === "ar" ? "en" : "ar";
  offerExamples();
  for (const list of document.querySelectorAll(".ticker-track ul")) {
    list.replaceChildren(...words[next].ticker.map((text) => make("li", "", text)));
  }
}

$("ticker-pause").addEventListener("click", () => {
  const paused = $("ticker").classList.toggle("paused");
  label($("ticker-pause"), paused ? "play" : "pause");
});
$("language").addEventListener("click", () => applyLanguage(lang() === "ar" ? "en" : "ar"));
applyLanguage("en");
