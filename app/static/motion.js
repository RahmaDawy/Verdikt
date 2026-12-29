/** Plays animations one after another and lets the user jump to the end. */
const reduced = matchMedia("(prefers-reduced-motion: reduce)");
const running = new Set();
const skipButton = document.getElementById("skip");
let skipped = false;

export const still = () => skipped || reduced.matches;

export async function play(el, frames, options) {
  if (still()) return;
  const animation = el.animate(frames, { easing: "cubic-bezier(.2,.7,.2,1)", fill: "backwards", ...options });
  running.add(animation);
  try { await animation.finished; } catch { /* cancelled */ } finally { running.delete(animation); }
}

/** Sets a block of text the way a press does: one whole line at a time. */
export function typeset(el) {
  const lines = Math.max(1, Math.round(el.offsetHeight / parseFloat(getComputedStyle(el).lineHeight)));
  return play(el, [{ clipPath: "inset(0 0 100% 0)" }, { clipPath: "inset(0 0 0 0)" }],
    { duration: Math.min(lines * 130, 1300), easing: `steps(${lines}, start)` });
}

/** Runs one scene. The skip button is shown only while the scene is moving. */
export async function scene(run) {
  skipped = false;
  skipButton.hidden = reduced.matches;
  try { await run(); } finally { skipButton.hidden = true; }
}

skipButton.addEventListener("click", () => {
  skipped = true;
  for (const animation of running) animation.finish();
});

export function show(el) {
  el.scrollIntoView({ behavior: still() ? "auto" : "smooth", block: "start" });
}
