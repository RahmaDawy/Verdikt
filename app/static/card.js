import { words } from "./i18n.js";

const W = 1080, H = 1350, PAD = 90;
const ROOM = "#12332a", PAPER = "#f1f0e8", INK = "#161a17", RULE = "#b9baac", RED = "#b01e23";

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

/** Draws the verdict on a canvas, in the language of the trial, and saves it as a PNG. */
export async function downloadCard(trial) {
  const t = words[trial.lang], rtl = trial.lang === "ar", v = trial.verdict;
  const serif = rtl ? "Amiri" : "Newsreader", sans = rtl ? "IBM Plex Sans Arabic" : "IBM Plex Sans";
  // The sample needs words in the trial's language, or the browser skips the Arabic part of the fonts.
  await Promise.all([`400 40px "${serif}"`, `${rtl ? 700 : 600} 40px "${serif}"`, `400 30px "${sans}"`, `600 30px "${sans}"`]
    .map((font) => document.fonts.load(font, t.name + t.verdict)));

  const canvas = document.createElement("canvas");
  canvas.width = W; canvas.height = H;
  const ctx = canvas.getContext("2d");
  ctx.direction = rtl ? "rtl" : "ltr";
  const start = rtl ? W - PAD : PAD, end = rtl ? PAD : W - PAD, width = W - PAD * 2;
  const bold = rtl ? 700 : 600;
  const write = (text, x, y, font, align = "start", color = INK) => {
    ctx.font = font; ctx.textAlign = align; ctx.fillStyle = color; ctx.fillText(text, x, y);
  };
  const block = (text, y, font, lineHeight, maxLines) => {
    ctx.font = font;
    for (const line of wrap(ctx, text, width, maxLines)) { write(line, start, y, font); y += lineHeight; }
    return y;
  };
  const rule = (y) => { ctx.fillStyle = RULE; ctx.fillRect(PAD, y, width, 2); };

  ctx.fillStyle = ROOM; ctx.fillRect(0, 0, W, H);
  ctx.fillStyle = PAPER; ctx.fillRect(40, 40, W - 80, H - 80);
  write(t.name, start, 130, `${bold} 46px "${serif}"`);
  write(trial.recorded ? t.recordedTag.replace(".", "") : t.verdict, end, 130, `400 36px "${serif}"`, "end");
  rule(160);
  block(trial.case.idea, 225, `400 38px "${serif}"`, 52, 3);

  ctx.save();
  ctx.translate(W / 2, 470);
  ctx.rotate(-6 * Math.PI / 180);
  ctx.font = `${bold} 104px "${serif}"`;
  const stampWidth = ctx.measureText(t[v.decision]).width + 90;
  ctx.strokeStyle = RED; ctx.lineWidth = 9;
  ctx.strokeRect(-stampWidth / 2, -82, stampWidth, 164);
  ctx.textBaseline = "middle";
  write(t[v.decision], 0, 6, ctx.font, "center", RED);
  ctx.restore();

  block(v.summary, 645, `400 30px "${sans}"`, 44, 4);
  rule(825);
  ["problem", "market", "originality", "difficulty"].forEach((name, i) => {
    const y = 890 + i * 82, { score } = v.scores[name];
    write(t[name], start, y, `600 32px "${sans}"`);
    for (let n = 0; n < 10; n++) {
      const x = rtl ? W - PAD - 270 - n * 50 - 42 : PAD + 270 + n * 50;
      ctx.strokeStyle = INK; ctx.lineWidth = 2; ctx.strokeRect(x, y - 25, 42, 26);
      if (n < score) { ctx.fillStyle = INK; ctx.fillRect(x, y - 25, 42, 26); }
    }
    ctx.direction = "ltr";
    write(`${score}/10`, end, y, `600 32px "${sans}"`, rtl ? "left" : "right");
    ctx.direction = rtl ? "rtl" : "ltr";
  });
  write(t.difficultyNote, start, 1172, `400 24px "${sans}"`);
  rule(1200);
  block(t.disclaimer, 1248, `400 26px "${sans}"`, 38, 2);

  const blob = await new Promise((done) => canvas.toBlob(done, "image/png"));
  if (!blob) throw new Error("Canvas export failed");
  const link = document.createElement("a");
  link.href = URL.createObjectURL(blob);
  link.download = `verdikt-verdict-${trial.lang}.png`;
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 10_000);
}
