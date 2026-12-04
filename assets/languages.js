"use strict";

// Keep the current page and section, without cookies or browser storage.
const languageLinks = document.querySelectorAll(".language-picker a");
function updateLanguageLinks() {
  for (const link of languageLinks) {
    const destination = new URL(link.href);
    destination.search = window.location.search;
    destination.hash = window.location.hash;
    link.href = destination.href;
  }
}
updateLanguageLinks();
window.addEventListener("hashchange", updateLanguageLinks);
window.addEventListener("pageshow", updateLanguageLinks);
