import { label } from "./i18n.js";

/** Draws each character from its SVG file into every place that asks for it. */
for (const name of ["prosecutor", "defender"]) {
  fetch(`${name}.svg`).then((r) => r.text()).then((text) => {
    const drawing = new DOMParser().parseFromString(text, "image/svg+xml").documentElement;
    if (drawing.nodeName !== "svg") return;
    drawing.setAttribute("aria-hidden", "true");
    drawing.setAttribute("preserveAspectRatio", "xMidYMin slice");
    for (const place of document.querySelectorAll(`[data-character=${name}]`)) {
      place.replaceChildren(document.importNode(drawing, true));
    }
  }).catch(() => {}); // The name plate under the empty frame still says who it is.
}

// --- Speech bubbles on the first screen, one at a time.

const buttons = [...document.querySelectorAll(".portrait")];
const bubble = document.getElementById("bubble");

function select(chosen) {
  for (const button of buttons) {
    button.classList.toggle("is-selected", button === chosen);
    button.setAttribute("aria-expanded", String(button === chosen));
  }
  document.getElementById("cue").hidden = Boolean(chosen);
  bubble.replaceChildren();
  if (!chosen) return;
  const speech = document.createElement("p");
  speech.className = `speech ${chosen === buttons[0] ? "from-start" : "from-end"}`;
  bubble.append(label(speech, chosen.dataset.says));
}

for (const button of buttons) {
  button.addEventListener("click", () => select(button.classList.contains("is-selected") ? null : button));
}
document.getElementById("cast").addEventListener("keydown", (event) => {
  if (event.key === "Escape") select(null);
});
