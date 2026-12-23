// Draws the logos for light and dark pages. Run: node art/logos.mjs <chrome> <logo folder> <folder with @playwright/test>
import { createRequire } from "node:module";
import { readFileSync } from "node:fs";
const [, , exe, from, pw] = process.argv;
const { chromium } = createRequire(pw + "/")("@playwright/test");
const KIND = { svg: "image/svg+xml", png: "image/png", avif: "image/avif" };
const src = (f) => `data:${KIND[f.split(".").pop()]};base64,${readFileSync(`${from}/${f}`).toString("base64")}`;
const LOGOS = { nordspike: ["nordspike.svg", 34], enefit: ["enefit.avif", 40], "optimal-offspring": ["optimal-offspring.svg", 64], "automated-money": ["automated-money-crest.svg", 76] };
const b = await chromium.launch({ executablePath: exe });
const p = await b.newPage({ deviceScaleFactor: 2 });
const draw = async (html, path) => { await p.setContent(`<style>body{margin:0;background:none}#a{display:inline-flex;align-items:center}</style><div id="a">${html}</div>`); await p.waitForTimeout(200); await p.locator("#a").screenshot({ path, omitBackground: true }); };
for (const [name, [file, h]] of Object.entries(LOGOS)) for (const [theme, ink] of [["light", ""], ["dark", " invert(1)"]])
  await draw(`<img src="${src(file)}" style="height:${h}px;filter:brightness(0)${ink}">`, `art/logo-${name}-${theme}.png`);
await draw(`<img src="${src("cyberfocus.svg")}" style="height:29px">`, "art/logo-cyberfocus.png");
await draw(`<div style="display:flex;align-items:center;gap:26px;background:#fff;padding:12px 18px;border-radius:6px"><img src="${src("eu.png")}" style="height:56px"><img src="${src("eis.svg")}" style="height:46px"></div>`, "art/backed.png");
await b.close();
