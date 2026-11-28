"use strict";

// Keep the current page and section, without cookies or browser storage.
const languageSelect = document.getElementById("site-language");
if (languageSelect) {
  languageSelect.addEventListener("change", () => {
    const destination = new URL(languageSelect.value, window.location.origin);
    destination.search = window.location.search;
    destination.hash = window.location.hash;
    window.location.assign(destination.href);
  });
  // A page restored from the back/forward cache can retain the old selection.
  window.addEventListener("pageshow", () => {
    const current = languageSelect.querySelector("option[selected]");
    if (current) languageSelect.value = current.value;
  });
}
