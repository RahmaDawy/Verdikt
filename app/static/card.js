import { headline, words } from "./i18n.js";

const W = 1080, H = 1350, PAD = 84;
const PAPER = "#f4f0e6", INK = "#111111", RULE = "#c9c2b2", RED = "#e5321b", GREY = "#5a554b";

function wrap(ctx, text, width, maxLines) {
  const lines = [];
  let line = "";
  for (const word of text.split(/\s+/)) {
    const next = line ? `${line} ${word}` : word;
    if (ctx.measureText(next).width <= width || !line) line = next;
    else { lines.push(line); line = word; }
  }
  lines.push(line);
  if (lines.length > maxLines) {
    lines.length = maxLines;
    while (ctx.measureText(`${lines[maxLines - 1]}…`).width > width) lines[maxLines - 1] = lines[maxLines - 1].slice(0, -1);
    lines[maxLines - 1] += "…";
  }
  return lines;
}

/** Draws the front page on a canvas, in the language of the trial, and saves it as a PNG. */
export async function downloadCard(trial) {
  const t = words[trial.lang], rtl = trial.lang === "ar", v = trial.verdict;
  const head = rtl ? "Lalezar" : "Anton", body = rtl ? "Noto Naskh Arabic" : "Source Serif 4";
  // The sample needs words in the trial's language, or the browser skips the Arabic part of the fonts.
  await Promise.all(['400 40px "Anton"', `400 40px "${head}"`, `400 30px "${body}"`, `700 30px "${body}"`]
    .map((font) => document.fonts.load(font, t.name + t.verdict)));

  const canvas = document.createElement("canvas");
  canvas.width = W; canvas.height = H;
  const ctx = canvas.getContext("2d");
  ctx.direction = rtl ? "rtl" : "ltr";
  const start = rtl ? W - PAD : PAD, end = rtl ? PAD : W - PAD, width = W - PAD * 2;
  const upper = (text) => (rtl ? text : text.toUpperCase());
  const write = (text, x, y, font, align = "start", color = INK) => {
    ctx.font = font; ctx.textAlign = align; ctx.fillStyle = color; ctx.fillText(text, x, y);
  };
  const block = (text, y, font, lineHeight, maxLines, color) => {
    ctx.font = font;
    for (const line of wrap(ctx, text, width, maxLines)) { write(line, start, y, font, "start", color); y += lineHeight; }
    return y;
  };
  const rule = (y, height = 2, color = INK) => { ctx.fillStyle = color; ctx.fillRect(PAD, y, width, height); };

  ctx.fillStyle = INK; ctx.fillRect(0, 0, W, H);
  ctx.fillStyle = PAPER; ctx.fillRect(28, 28, W - 56, H - 56);

  // Masthead
  ctx.direction = "ltr";
  write("VERDIKT", start, 138, '400 84px "Anton"', rtl ? "right" : "left");
  ctx.direction = rtl ? "rtl" : "ltr";
  write(t.simulation, end, trial.recorded ? 94 : 124, `700 28px "${body}"`, "end");
  if (trial.recorded) write(t.recordedTag.replace(".", ""), end, 134, `400 28px "${body}"`, "end");
  rule(160, 5); rule(169, 2);

  // Headline: the largest size that leaves room for the stamp
  const title = upper(headline(trial.lang, v.decision, trial.case.idea));
  let size = 104, bottom;
  do {
    size -= 4;
    ctx.font = `400 ${size}px "${head}"`;
    bottom = 176 + size * (1.54 + 1.14 * (wrap(ctx, title, width, 99).length - 1));
  } while (bottom > 558 && size > 40);
  block(title, 176 + size * 1.12, ctx.font, size * 1.14, 9);

  // Stamp
  const stamp = upper(t[v.decision]);
  ctx.save();
  ctx.font = `400 84px "${head}"`;
  const stampWidth = ctx.measureText(stamp).width + 80;
  ctx.translate(W / 2, Math.min(bottom + 92, 668 - stampWidth * 0.06)); // A wide tilted stamp needs more room below.
  ctx.rotate(-5 * Math.PI / 180);
  ctx.strokeStyle = RED;
  ctx.lineWidth = 9; ctx.strokeRect(-stampWidth / 2, -62, stampWidth, 124);
  ctx.lineWidth = 3; ctx.strokeRect(-stampWidth / 2 - 11, -73, stampWidth + 22, 146);
  const box = ctx.measureText(stamp);
  write(stamp, 0, (box.actualBoundingBoxAscent - box.actualBoundingBoxDescent) / 2, ctx.font, "center", RED);
  ctx.restore();

  // Ruling and scores sit on the bottom of the page, so any headline length fits above them
  rule(738, 4);
  block(v.summary, 790, `400 30px "${body}"`, rtl ? 48 : 42, 4);
  rule(968, 4);
  ["problem", "market", "originality", "difficulty"].forEach((name, i) => {
    const row = 1016 + i * 50, { score } = v.scores[name];
    write(t[name], start, row, `700 30px "${body}"`);
    for (let n = 0; n < 10; n++) {
      const x = rtl ? W - PAD - 220 - n * 58 - 50 : PAD + 220 + n * 58;
      ctx.strokeStyle = INK; ctx.lineWidth = 2; ctx.strokeRect(x, row - 24, 50, 24);
      if (n < score) { ctx.fillStyle = INK; ctx.fillRect(x, row - 24, 50, 24); }
    }
    ctx.direction = "ltr";
    write(`${score}/10`, end, row, '400 34px "Anton"', rtl ? "left" : "right");
    ctx.direction = rtl ? "rtl" : "ltr";
  });
  write(`${t.difficulty}: ${t.difficultyNote}`, start, 1212, `400 24px "${body}"`, "start", GREY);
  rule(1232, 2, RULE);
  block(t.disclaimer, 1274, `400 26px "${body}"`, 36, 1);

  const blob = await new Promise((done) => canvas.toBlob(done, "image/png"));
  if (!blob) throw new Error("Canvas export failed");
  const link = document.createElement("a");
  link.href = URL.createObjectURL(blob);
  link.download = `verdikt-verdict-${trial.lang}.png`;
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 10_000);
}
