// 사람이 하듯 옮겨 다녀 본다: 예시 단추를 누르고, 뒤로 가기로 돌아오고, 지금 보는 메뉴를 다시 누르고, 자료를 받지 못한 채 열어 본다.
// 열어 보기만 해서는 드러나지 않는 문제(눌러도 결과가 없음, 돌아오면 보던 자리와 조건을 잃음, 받지 못한 것을 없다고 함)를 잡는다.
import { go, open } from "../browser.mjs";

const pause = (ms) => new Promise((done) => setTimeout(done, ms));
const AWAY = "#about";     // 다녀올 화면
const NEAR = 3;            // 돌아온 자리가 이만큼(px) 안이면 제자리로 본다
const BACK = { "#price": 1500, "#cn-7208": 2000, "#calendar": 2500, "#terms": 3000, "#rules": 2000 };   // 돌아와 볼 화면과 내려가 둘 자리

const scrollY = (page) => page.evaluate(() => Math.round(window.scrollY));

// 화면 안의 링크를 누른 것처럼 다른 화면에 갔다가 뒤로 돌아온다. 떠날 때의 스크롤 자리를 돌려준다
async function roundTrip(page) {
  const was = await scrollY(page);
  await page.evaluate((href) => { const link = Object.assign(document.createElement("a"), { href }); document.body.append(link); link.click(); link.remove(); }, AWAY);
  await pause(600);
  await page.evaluate(() => window.history.back());
  await pause(1200);
  return was;
}

async function examples(page, fail) {
  await go(page, "#cn");
  for (const at of [0, 5]) {   // 코드 하나와 품목명 하나
    const text = await page.evaluate((index) => { const button = document.querySelectorAll(".cn-examples button")[index]; button.click(); return button.textContent; }, at);
    await pause(300);
    if (!await page.$(".cn-verdict, .cn-named-list")) fail("#cn", `예시 '${text}'을(를) 눌러도 결과가 나오지 않음`);
  }
}

async function returns(page, fail) {
  for (const [view, top] of Object.entries(BACK)) {
    await go(page, view);
    await page.evaluate((y) => window.scrollTo(0, y), top);
    await pause(200);
    const was = await roundTrip(page);
    const now = await scrollY(page);
    if (Math.abs(now - was) > NEAR) fail(view, `뒤로 돌아오면 자리가 어긋남: ${was} → ${now}`);
  }
}

const listed = (page) => page.evaluate(() => ({ count: document.querySelector(".filters .count").textContent, text: document.querySelector("#news-q").value }));

async function conditions(page, fail) {
  await go(page, "#news");
  const whole = await listed(page);
  await page.type("#news-q", "검증");
  await pause(400);
  const before = await listed(page);
  await roundTrip(page);
  const after = await listed(page);
  if (before.count === whole.count) fail("#news", "검색어를 넣어도 건수가 그대로임");
  if (after.count !== before.count || after.text !== before.text) fail("#news", `뒤로 돌아오면 검색 조건을 잃음: ${before.count} → ${after.count}`);
  await page.evaluate(() => { window.scrollTo(0, 900); document.querySelector('.side-topics a[href="#news"]').click(); });
  await pause(800);
  const again = await listed(page);
  if (again.count !== whole.count || again.text || await scrollY(page)) fail("#news", "지금 보는 메뉴를 다시 눌러도 처음 모습으로 열리지 않음");
}

// 역할을 적지 않은 주소로 옮겨 가면 화면이 제 주소를 고쳐 적는다. 그때에도 탭의 이름이 그 화면의 것이어야 한다
async function titles(page, fail) {
  for (const [view, name] of [["#prepare", "준비 목록"], ["#roadmap", "첫 CBAM 신고"]]) {
    await go(page, "#price");
    await go(page, view);
    const title = await page.title();
    if (!title.includes(name)) fail(view, `탭의 이름이 앞 화면의 것으로 남음: ${title}`);
  }
}

// 해설서의 근거 문장을 펼쳐 읽다가 다른 화면에 다녀오면 그대로 펼쳐져 있어야 한다
async function folded(page, fail) {
  const view = "#handbook-defaults";
  await go(page, view);
  await page.evaluate(() => document.querySelectorAll(".psg-open")[1].click());
  await page.waitForSelector(".psg-group", { timeout: 5000 }).catch(() => fail(view, "근거 문장이 펼쳐지지 않음"));
  await page.evaluate(() => { const last = [...document.querySelectorAll(".psg-way")].pop(); if (last) window.scrollTo(0, last.getBoundingClientRect().top + window.scrollY - 400); });
  await pause(200);
  const was = await roundTrip(page);
  const now = await scrollY(page);
  if (!await page.$(".psg-group")) fail(view, "뒤로 돌아오면 펼친 근거 문장이 닫혀 있음");
  if (Math.abs(now - was) > NEAR) fail(view, `근거 문장을 펼친 채 뒤로 돌아오면 자리가 어긋남: ${was} → ${now}`);
}

// 비용 추정의 결과 줄: 결과가 화면 아래에 있을 때만 보인다. 맨 위와 맨 아래로 단숨에 옮겨도 맞아야 한다
async function resultLine(page, fail) {
  const view = "#calc-73181535";
  await go(page, view);
  const seen = async (y) => {
    await page.evaluate((top) => window.scrollTo({ top, behavior: "instant" }), y);
    await pause(300);
    return page.evaluate(() => ({ shown: !document.querySelector(".result-bar").hidden, below: document.querySelector(".calc-out").getBoundingClientRect().top > window.innerHeight }));
  };
  for (const y of [0, 1e6, 0]) {
    const { shown, below } = await seen(y);
    if (shown !== below) fail(view, `결과가 화면 ${below ? "아래에 있는데 결과 줄이 없음" : "아래에 없는데 결과 줄이 보임"}`);
  }
}

// 자료 하나를 끊은 채 열면 '없다'가 아니라 '불러오지 못했다'고 하고, 다시 이어진 뒤 누르면 나온다: [주소, 끊을 자료, 다시 나와야 할 것]
const CUTS = [["#news", "data/items.json", ".news-group"], ["#news", "data/topics.json", ".news-group"], ["#search-인증서", "data/items.json", ".search-body a[href^='#item-']"],
  ["#calendar", "data/duties.json", "#main table, #main li time"], ["#toolkit", "data/toolkit.json", "#main a[href^='#toolkit-']"], ["#terms", "data/terms.json", "#main .term-table"], ["#calc", "data/calc.json", "#main form, #main select"],
  ["#countries", "data/countries.json", "#main table"], ["#cn", "data/cn.json", "#cn-q"], ["#rules", "data/regulations.json", "#main a[href^='#rules-']"], ["#handbook", "data/handbook.json", "#main a[href^='#handbook-']"],
  ["#law-32023R0956", "data/laws/32023R0956.json", "#main article, #main .law-body"], ["#qa", "data/qa.json", "#main input"], ["#prepare-operator", "data/prepare.json", "#main li"]];

async function unloaded(browser, base, width, fail, [view, file, wanted]) {
  const page = await browser.newPage();
  let cut = true;
  await page.setRequestInterception(true);
  page.on("request", (request) => (cut && request.url().includes(file) ? request.abort() : request.continue()));
  await page.setViewport({ width, height: 900, deviceScaleFactor: 1 });
  await page.goto(`${base}${view}`, { waitUntil: "networkidle2", timeout: 60000 });
  const said = await page.$eval("#main", (node) => node.innerText);
  if (!/불러오지 못(했습니다|해)/.test(said)) fail(`${view} ${file}`, "자료를 받지 못했는데 그렇게 알리지 않음");
  cut = false;
  await page.evaluate(() => { const link = [...document.querySelectorAll("#main a")].find((one) => one.textContent === "다시 불러오기"); if (link) link.click(); });
  await pause(1500);
  if (!await page.$(wanted)) fail(`${view} ${file}`, "'다시 불러오기'를 눌러도 나오지 않음");
  await page.close();
}

export async function visit(browser, base) {
  const failures = [];
  let checked = 0;
  for (const width of [390, 1440]) {
    const fail = (where, why) => failures.push({ check: "visit", where: `${where} (너비 ${width})`, why });
    const { page, took } = await open(browser, base, width);
    for (const step of [examples, returns, conditions, titles, folded, resultLine]) { await step(page, fail); checked += 1; }
    for (const error of took()) fail("화면 오류", error);
    await page.close();
    for (const cut of CUTS) { await unloaded(browser, base, width, fail, cut); checked += 1; }
  }
  return { name: "옮겨 다니며 다뤄 보기", checked, failures };
}
