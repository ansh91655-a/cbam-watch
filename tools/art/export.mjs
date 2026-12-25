// 아이콘의 PNG와 공유 미리보기 그림을 찍는다. 아이콘(tools/art/mark.py)이나 tools/art/social.html을 고친 뒤 손으로 돌린다.
// 쓰는 법: python3 -m tools.art.mark && node tools/art/export.mjs   (tools/sitecheck의 설치가 필요하다)
import { mkdir, writeFile } from "node:fs/promises";
import { launch } from "../sitecheck/browser.mjs";
import { serve } from "../sitecheck/serve.mjs";

const OUT = "site/assets/icon";
export const SHARE = "share-4.jpg";  // 그림을 고치면 번호를 올리고 site/index.html의 og:image도 함께 고친다
const ICONS = [
  ["favicon.svg", 32, "icon-32.png"],
  ["bleed.svg", 180, "icon-180.png"],
  ["mark.svg", 192, "icon-192.png"],
  ["mark.svg", 512, "icon-512.png"],
  ["maskable.svg", 512, "icon-maskable-512.png"],
];

const site = await serve(".");
const browser = await launch();
try {
  await mkdir(OUT, { recursive: true });
  for (const [source, size, name] of ICONS) {
    const page = await browser.newPage();
    await page.setViewport({ width: size, height: size, deviceScaleFactor: 1 });
    await page.setContent(`<style>*{margin:0}body{background:transparent}img{display:block;width:${size}px;height:${size}px}</style><img src="${site.url}${OUT}/${source}">`, { waitUntil: "load", timeout: 15000 });
    await writeFile(`${OUT}/${name}`, await page.screenshot({ type: "png", omitBackground: true }));
    await page.close();
    console.log(name);
  }
  const page = await browser.newPage();
  await page.setViewport({ width: 1200, height: 630, deviceScaleFactor: 1 });
  await page.goto(`${site.url}tools/art/social.html`, { waitUntil: "load", timeout: 20000 });
  await page.waitForSelector("body[data-ready]", { timeout: 15000 });
  await new Promise((done) => setTimeout(done, 120));
  await writeFile(`${OUT}/${SHARE}`, await page.screenshot({ type: "jpeg", quality: 88 }));
  console.log(SHARE);
} finally {
  await browser.close();
  await site.close();
}
