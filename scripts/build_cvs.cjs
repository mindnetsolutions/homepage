#!/usr/bin/env node
"use strict";

// Render one A4 page per language from the same published copy as the website.
const fs = require("node:fs/promises");
const path = require("node:path");
const { chromium } = require("playwright");
const root = path.resolve(__dirname, "..");
const escape = text => String(text).replace(/[&<>"']/g, c => ({"&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;", "'":"&#39;"}[c]));

async function main() {
  const labels = JSON.parse(await fs.readFile(path.join(root, "localization/cv-labels.json"), "utf8"));
  const css = await fs.readFile(path.join(__dirname, "cv-print.css"), "utf8");
  const translations = JSON.parse(await fs.readFile(path.join(root, "localization/translations.json"), "utf8"));
  const catalog = new Map(translations.translations.map(row => [row[0], row]));
  const languages = ["de", "en", "fr", "es", "it"];
  const directory = path.join(root, "assets/cv");
  await fs.mkdir(directory, {recursive:true});
  const options = {headless:true};
  if (process.env.CHROMIUM_PATH) options.executablePath = process.env.CHROMIUM_PATH;
  else { try { await fs.access("/usr/bin/chromium"); options.executablePath = "/usr/bin/chromium"; } catch {} }
  if (process.getuid && process.getuid() === 0) options.args = ["--no-sandbox"];
  const browser = await chromium.launch(options);
  try {
    const page = await browser.newPage();
    for (const [index, language] of languages.entries()) {
      const prefix = language === "de" ? "" : language + "/";
      const home = await fs.readFile(path.join(root, prefix, "index.html"), "utf8");
      const history = await fs.readFile(path.join(root, prefix, "projekthistorie/index.html"), "utf8");
      const data = await page.evaluate(({home, history}) => {
        const parse = html => new DOMParser().parseFromString(html, "text/html");
        const h = parse(home), p = parse(history);
        const text = node => node ? node.textContent.trim().replace(/\s+/g, " ") : "";
        const entry = node => ({
          period:text(node.querySelector(".history-period")),
          client:text(node.querySelector(".client")),
          position:text(node.querySelector("h3")),
          detail:text(node.querySelector(".history-tasks li")),
          study:text(node.querySelector("div:last-child > p:not(.client)"))
        });
        return {
          summary:text(h.querySelector(".hero-description")),
          location:text(h.querySelector(".profile-card > span")),
          since:text(h.querySelector(".profile-facts > span")),
          jobs:[...p.querySelectorAll("#berufliche-stationen .history-entry")].map(entry),
          studies:[...p.querySelectorAll("#studium .history-entry")].slice(0,2).map(entry),
          certificates:[...p.querySelectorAll(".qualification-list li")].map(node => ({year:text(node.querySelector("strong")),name:text(node.querySelector("span"))}))
        };
      }, {home, history});
      if (data.jobs.length !== 9 || data.studies.length !== 2 || data.certificates.length !== 4 || !data.summary) throw Error(`Incomplete CV source for ${language}`);
      const l = labels[language];
      const translated = source => {
        const value = index === 0 ? source : catalog.get(source)?.[index];
        if (!value) throw Error(`Missing CV translation for ${language}: ${source}`);
        return value;
      };
      const historyLink = "https://mindnet.solutions/" + prefix + "projekthistorie/";
      const skill = (heading, tools) => `<div class="skill"><strong>${escape(heading)}</strong><p>${escape(tools)}</p></div>`;
      const html = `<!doctype html><html lang="${language}"><head><meta charset="utf-8"><title>Georg Szekely — ${escape(l.title)}</title><style>${css}</style></head><body><main class="sheet">
        <header class="masthead"><p class="eyebrow">mindnet.solutions · ${escape(l.title)}</p><h1><span class="degree">Dipl.-Ing.</span> Georg Szekely</h1><p class="role">${escape(l.role)}</p><div class="contact"><span>${escape(data.location)}</span><a href="mailto:kontakt@mindnet.solutions">kontakt@mindnet.solutions</a><a href="tel:+491742490824">+49 174 2490824</a><a href="https://mindnet.solutions/${prefix}">mindnet.solutions</a></div></header>
        <p class="summary">${escape(data.summary)}</p>
        <div class="columns"><aside><h2>${escape(l.skills)}</h2>
        ${skill(l.performance, "JMeter · Gatling / Scala · REST APIs · PL/SQL")}${skill(l.automation,"Selenium · Cypress · UFT · Java")}${skill(l.delivery,"Jenkins · Docker · Kubernetes")}${skill(l.ai,"Agentic Coding · MCP")}
        <h2>${escape(l.education)}</h2>${data.studies.map(s => `<section class="study"><p class="period">${escape(s.period)}</p><h3>${escape(s.position)}</h3><p>${escape(s.study)}</p></section>`).join("")}
        <h2>${escape(l.certificates)}</h2>${data.certificates.map(c => `<p class="certificate"><strong>${escape(c.year)}</strong><br>${escape(c.name)}</p>`).join("")}
        <h2>${escape(l.languages)}</h2><p>${escape(l.languageNames)}</p></aside>
        <section><h2>${escape(l.experience)}</h2><p class="overlap">${escape(translated("Einzelne Projekte liefen parallel; die Zeiträume können sich daher überschneiden."))}</p>
        ${data.jobs.map((j,i) => `<article class="job"><p class="period">${escape(j.period)}</p><h3>${escape(j.client)}</h3><p class="position">${escape(j.position)}</p>${i<3?`<p class="detail">${escape(j.detail)}</p>`:""}</article>`).join("")}</section></div>
        <footer><span>${escape(data.since)}</span><a href="${historyLink}">${escape(translated("Gesamte Projekthistorie"))}</a></footer>
        </main></body></html>`;
      await page.setContent(html, {waitUntil:"load"});
      await page.emulateMedia({media:"print"});
      await page.evaluate(() => document.fonts.ready);
      const overflow = await page.evaluate(() => {
        const sheet=document.querySelector(".sheet"), footer=document.querySelector("footer");
        return sheet.scrollHeight > sheet.clientHeight + 1 || footer.getBoundingClientRect().bottom > sheet.getBoundingClientRect().bottom - 20;
      });
      if (overflow) throw Error(`CV exceeds its A4 page: ${language}`);
      const output=path.join(directory, `georg-szekely-${language}.pdf`);
      await page.pdf({path:output,format:"A4",preferCSSPageSize:true,printBackground:true,tagged:true});
      console.log(`Created ${path.relative(root,output)}`);
    }
  } finally { await browser.close(); }
}
main().catch(error => { console.error(error); process.exitCode=1; });
