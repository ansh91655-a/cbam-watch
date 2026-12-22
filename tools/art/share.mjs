// 글마다 다른 공유 미리보기 그림(site/assets/share/<version>/<key>.jpg)을 찍는다. 적을 말과 삽화는 sources/share.json의 pictures에 있다.
// 쓰는 법: node tools/art/share.mjs [이름 …]   (이름을 적으면 그것만 다시 찍는다. tools/sitecheck의 설치가 필요하다)
// 그림을 고칠 때에는 sources/share.json의 version을 올린다: 카카오톡은 주소가 같은 그림을 다시 받지 않는다. 앞 번호의 폴더는 지워도 된다(이미 보낸 대화의 그림은 카카오톡에 남아 있다).
import { mkdir, readFile, writeFile } from "node:fs/promises";
import { launch } from "../sitecheck/browser.mjs";
import { serve } from "../sitecheck/serve.mjs";

const book = JSON.parse(await readFile("sources/share.json", "utf-8"));
const only = new Set(process.argv.slice(2));
const wanted = book.pictures.filter((one) => !only.size || only.has(one.key));
const out = `site/assets/share/${book.version}`;
await mkdir(out, { recursive: true });

const site = await serve(".");
const browser = await launch();
try {
  const page = await browser.newPage();
  await page.setViewport({ width: 1200, height: 630, deviceScaleFactor: 1 });
  for (const { key } of wanted) {
    await page.goto(`${site.url}tools/art/share.html?key=${key}`, { waitUntil: "load", timeout: 20000 });
    await page.waitForSelector("body[data-ready]", { timeout: 15000 });
    await new Promise((done) => setTimeout(done, 120));
    await writeFile(`${out}/${key}.jpg`, await page.screenshot({ type: "jpeg", quality: 84 }));
  }
  console.log(`${wanted.length}개: ${out}`);
} finally {
  await browser.close();
  await site.close();
}
