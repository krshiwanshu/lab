"use strict";

document.documentElement.classList.add("js");

// All content and navigation remain available without JavaScript.
for (const year of document.querySelectorAll("[data-year]")) {
  year.textContent = String(new Date().getFullYear());
}

// Native horizontal scrolling remains available without JavaScript.
// Buttons and keyboard shortcuts move between cards only when requested.
const leadershipTrack = document.getElementById("leadership-track");
if (leadershipTrack) {
  const previous = document.querySelector("[data-leadership-prev]");
  const next = document.querySelector("[data-leadership-next]");
  const cards = [...leadershipTrack.querySelectorAll(".leadership-card")];
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");

  const maximumScroll = () =>
    Math.max(0, leadershipTrack.scrollWidth - leadershipTrack.clientWidth);

  function updateControls() {
    previous.disabled = leadershipTrack.scrollLeft <= 2;
    next.disabled = leadershipTrack.scrollLeft >= maximumScroll() - 2;
  }

  function moveTo(left) {
    leadershipTrack.scrollTo({
      left,
      behavior: reducedMotion.matches ? "auto" : "smooth",
    });
  }

  function move(direction) {
    const stops = [
      ...new Set(
        cards.map((card) =>
          Math.min(card.offsetLeft - cards[0].offsetLeft, maximumScroll()),
        ),
      ),
    ];
    const current = leadershipTrack.scrollLeft;
    const destination =
      direction > 0
        ? (stops.find((stop) => stop > current + 2) ?? maximumScroll())
        : (stops.reverse().find((stop) => stop < current - 2) ?? 0);
    moveTo(destination);
  }

  previous.addEventListener("click", () => move(-1));
  next.addEventListener("click", () => move(1));
  leadershipTrack.addEventListener("scroll", updateControls, { passive: true });
  leadershipTrack.addEventListener("keydown", (event) => {
    if (event.target !== leadershipTrack) return;
    const actions = {
      ArrowLeft: () => move(-1),
      ArrowRight: () => move(1),
      Home: () => moveTo(0),
      End: () => moveTo(maximumScroll()),
    };
    if (actions[event.key]) {
      event.preventDefault();
      actions[event.key]();
    }
  });
  new ResizeObserver(updateControls).observe(leadershipTrack);
  updateControls();
}

// Keep the first seven complete points visible; longer lists scroll in place.
for (const region of document.querySelectorAll("[data-scroll-after]")) {
  const list = region.querySelector("ul");
  const limit = Number(region.dataset.scrollAfter);
  const hint = region.nextElementSibling;
  let scheduled = false;
  function measureExperience() {
    scheduled = false;
    const points = [...list.children].filter((item) => item.tagName === "LI");
    const scrollable = points.length > limit;
    region.classList.toggle("is-scrollable", scrollable);
    hint.hidden = !scrollable;
    if (scrollable) {
      const height = Math.ceil(
        points[limit - 1].getBoundingClientRect().bottom -
          region.getBoundingClientRect().top +
          region.scrollTop +
          4,
      );
      region.style.setProperty("--experience-visible-height", `${height}px`);
      region.setAttribute("tabindex", "0");
      region.setAttribute("role", "region");
      region.setAttribute("aria-label", region.dataset.scrollLabel);
    } else {
      region.style.removeProperty("--experience-visible-height");
      for (const attribute of ["tabindex", "role", "aria-label"])
        region.removeAttribute(attribute);
    }
  }
  function scheduleMeasure() {
    if (!scheduled) {
      scheduled = true;
      requestAnimationFrame(measureExperience);
    }
  }
  new ResizeObserver(scheduleMeasure).observe(list);
  new MutationObserver(scheduleMeasure).observe(list, {
    childList: true,
    subtree: true,
    characterData: true,
  });
  document.fonts.ready.then(scheduleMeasure);
  scheduleMeasure();
}

const architectureButtons = document.querySelectorAll("[data-architecture]");
const architectureCaptions = {
  before:
    "Separate calls compete for the same resources. Per-pod task saturation becomes the bottleneck.",
  after:
    "Batch related IDs. Bound concurrent calls. Leave room for the rest of the system.",
};

for (const button of architectureButtons) {
  button.addEventListener("click", () => {
    const selected = button.dataset.architecture;
    for (const other of architectureButtons) {
      other.setAttribute("aria-pressed", String(other === button));
    }
    for (const diagram of document.querySelectorAll("[data-diagram]")) {
      diagram.hidden = diagram.dataset.diagram !== selected;
    }
    const caption = document.getElementById("diagram-caption");
    if (caption) caption.textContent = architectureCaptions[selected];
  });
}

for (const button of document.querySelectorAll("[data-copy-email]")) {
  let resetTimer;
  button.addEventListener("click", async () => {
    const email = button.dataset.copyEmail;
    const label = button.querySelector("[data-copy-label]");
    const status = button
      .closest(".contact-panel")
      .querySelector(".copy-status");
    clearTimeout(resetTimer);
    button.disabled = true;
    try {
      // Clipboard access can be denied or unavailable on non-HTTPS previews.
      if (!navigator.clipboard?.writeText)
        throw new Error("Clipboard unavailable");
      await navigator.clipboard.writeText(email);
      label.textContent = "Copied";
      status.textContent = "Email address copied to your clipboard.";
      resetTimer = setTimeout(() => {
        label.textContent = "Copy email";
        status.textContent = "";
      }, 4500);
    } catch {
      label.textContent = "Copy email";
      status.textContent =
        "Select the address above to copy it, or choose Say hello.";
      const address = button
        .closest(".contact-panel")
        .querySelector(".email-address");
      const selection = window.getSelection();
      if (selection && address) {
        const range = document.createRange();
        range.selectNodeContents(address);
        selection.removeAllRanges();
        selection.addRange(range);
      }
    } finally {
      button.disabled = false;
    }
  });
}
