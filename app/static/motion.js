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
