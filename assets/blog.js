"use strict";

const noteSearch = document.querySelector("[data-blog-search]");
if (noteSearch) {
  const notes = [...document.querySelectorAll("[data-blog-post]")];
  const count = document.querySelector("[data-blog-count]");
  const empty = document.querySelector("[data-blog-empty]");
  const normalize = (text) => text.normalize("NFKD").toLowerCase();
  function filterNotes() {
    const query = normalize(noteSearch.value.trim());
    const terms = query.split(/\s+/).filter(Boolean);
    let matches = 0;
    for (const note of notes) {
      note.hidden = !terms.every((term) =>
        normalize(note.dataset.search).includes(term),
      );
      if (!note.hidden) matches++;
    }
    count.textContent = `${matches} ${matches === 1 ? "note" : "notes"}${query ? " found" : ""}`;
    empty.hidden = matches > 0;
    const url = new URL(location.href);
    if (noteSearch.value.trim())
      url.searchParams.set("q", noteSearch.value.trim());
    else url.searchParams.delete("q");
    history.replaceState(null, "", url);
  }
  noteSearch.value = new URLSearchParams(location.search).get("q") || "";
  noteSearch.addEventListener("input", filterNotes);
  filterNotes();
}
