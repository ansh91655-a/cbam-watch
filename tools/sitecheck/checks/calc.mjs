// 인증서 비용 추정 화면을 실제로 다뤄 본다: 품목을 찾아 고르고, 신고 방법과 연도를 바꾸고, 전구물질과 탄소가격을 넣고, 결과가 제대로 나오는지 본다.
// 값을 넣는 화면이라 열어 보기만 해서는 드러나지 않는 문제(초점을 잃음, 결과에 깨진 값, 좁은 화면에서 넘침, 넣은 값이 사라짐)를 잡는다.
import { go, measure, open } from "../browser.mjs";
import { violations } from "./axe.mjs";

const pause = (ms) => new Promise((done) => setTimeout(done, ms));

async function press(page, text) {
  const hit = await page.evaluate((label) => {
    const node = [...document.querySelectorAll("main button")].find((one) => one.textContent.trim() === label);
    if (node) node.click();
    return Boolean(node);
  }, text);
  await pause(250);
  return hit;
}

// 칸에 글자를 넣는다. 넓은 화면에서는 넣는 칸이 제 안에서 밀리므로, 칸이 보이게 한 뒤에 넣는다. 칸이 없으면 false
async function fillIn(page, selector, text) {
  const found = await page.evaluate((query) => {
    const node = document.querySelector(query);
    if (node) node.scrollIntoView({ block: "center" });
    return Boolean(node);
  }, selector);
  if (!found) return false;
  await page.type(selector, text);
  await pause(250);
  return true;
}

const focused = (page) => page.evaluate(() => (document.activeElement ? document.activeElement.id || document.activeElement.tagName : ""));

// 전구물질을 따로 넣고 탄소가격 차감을 넣어 본다. 그런 다음 다른 화면에 다녀와도 넣은 값이 남아 있는지 본다.
async function detail(page, fail) {
  if (!(await press(page, "별도 입력"))) { fail("전구물질", "'별도 입력' 단추가 없음"); return; }
  if (!(await fillIn(page, "#calc-pre-q", "7208 10"))) { fail("전구물질", "전구물질을 찾는 칸이 없음"); return; }
  const added = await page.evaluate(() => {
    const hit = document.querySelector(".calc-pre-add .calc-hit");
    if (hit) hit.click();
    return Boolean(hit);
  });
  await pause(300);
  const mass = await focused(page);
  if (!added) fail("전구물질", "'7208 10'으로 찾은 품목이 없음");
  else if (!/^calc-pre-\d+-mass$/.test(mass)) fail("전구물질", "더한 뒤에 초점이 들어간 양을 넣는 칸으로 가지 않음");
  else {
    await page.type(`#${mass}`, "1.05");
    await pause(250);
    if (!(await page.$(".calc-lines"))) fail("전구물질", "계산 내역에 전구물질의 줄이 나오지 않음");
    if (!(await press(page, "미포함(공정 값만)"))) fail("전구물질", "넣은 배출량의 범위를 고르는 단추가 없음");
    else if (!(await page.$(`#${mass.replace("-mass", "-see")}`))) fail("전구물질", "공정만의 값을 넣기로 했는데 전구물질의 내재배출량 칸이 나오지 않음");
  }
  if (!(await press(page, "실질적으로 지불된 탄소가격"))) fail("탄소가격 차감", "'실질적으로 지불된 탄소가격' 단추가 없음");
  else if (!(await press(page, "항목별 계산"))) fail("탄소가격 차감", "'항목별 계산' 단추가 없음");
  else {
    for (const [selector, text] of [["#calc-cp-price", "10500"], ["#calc-cp-rate", "1480"], ["#calc-cp-free", "90"]]) {
      if (!(await fillIn(page, selector, text))) fail("탄소가격 차감", `칸이 없음: ${selector}`);
    }
    const shown = await page.$$eval(".calc-steps dt", (nodes) => nodes.map((node) => node.textContent));
    if (!shown.includes("탄소가격 차감")) fail("탄소가격 차감", "계산 내역에 탄소가격 차감이 나오지 않음");
    if (!(await page.$('.splitbar-seg[data-tone="cut"]'))) fail("탄소가격 차감", "막대에 탄소가격 차감의 몫이 없음");
  }
  // 다른 화면에 다녀와도 넣은 값이 남아 있어야 한다
  await go(page, "#price");
  await go(page, "#calc");
  const kept = await page.evaluate(() => ({ direct: (document.querySelector("#calc-direct") || {}).value, rows: document.querySelectorAll(".calc-pre").length, stats: Boolean(document.querySelector(".calc-stats")) }));
  if (kept.direct !== "2.9" || kept.rows !== 1 || !kept.stats) fail("넣은 값", `다른 화면에 다녀오니 넣은 값이 남아 있지 않음(직접배출량 ${kept.direct}, 전구물질 ${kept.rows}줄)`);
}

// 원화 환율을 넣고 요약본을 찍어 본다. 인쇄 창은 띄우지 않고(window.print를 바꿔치기), 찍을 한 장이 지어지는지와 찍은 뒤에 걷히는지만 본다
async function print(page, fail) {
  const pressed = await page.evaluate(() => {
    window.print = () => { window.sheetSeen = document.documentElement.hasAttribute("data-paper") ? document.querySelector(".calc-paper").textContent : ""; };
    const button = document.querySelector(".calc-field:has(#calc-won) button");
    if (button) button.click();
    return Boolean(button);
  });
  await pause(200);
  if (!pressed) fail("원화 환율", "참고 환율을 넣는 단추가 없음");
  else if (!(await page.$(".calc-stats .calc-won"))) fail("원화 환율", "환율을 넣었는데 원화 금액이 나오지 않음");
  const after = await page.evaluate(() => {
    const button = document.querySelector(".calc-print .btn");
    if (button) button.click();
    const seen = window.sheetSeen || "";
    window.dispatchEvent(new Event("afterprint"));
    return { button: Boolean(button), seen, left: document.querySelector(".calc-paper").childElementCount || document.documentElement.hasAttribute("data-paper") };
  });
  if (!after.button) fail("요약본", "인쇄 단추가 없음");
  else if (!["추정 조건", "연도별 추정", "유의 사항과 근거"].every((title) => after.seen.includes(title))) fail("요약본", "찍을 한 장이 다 지어지지 않음");
  else if (/NaN|undefined|null|Infinity/.test(after.seen)) fail("요약본", "깨진 값이 찍힘");
  if (after.left) fail("요약본", "찍은 뒤에 한 장이 걷히지 않음");
}

async function walk(browser, base, width, failures) {
  const { page, took } = await open(browser, base, width);
  const fail = (step, why) => failures.push({ check: "calc", where: `#calc (너비 ${width}) ${step}`, why });
  await go(page, "#calc");
  took();
  if (!(await page.$("#calc-q"))) { fail("열기", "품목 찾는 칸이 없음"); await page.close(); return 1; }
  await page.type("#calc-q", "7225 30");
  await pause(250);
  const hits = await page.$$eval(".calc-hit", (nodes) => nodes.length);
  if (!hits) fail("품목 찾기", "'7225 30'으로 찾은 품목이 없음");
  else {
    await page.click(".calc-hit");
    await pause(300);
    if ((await focused(page)) !== "calc-tonnes") fail("품목 고르기", "고른 뒤에 초점이 수입 물량 칸으로 가지 않음");
    if (!(await page.$(".calc-stats"))) fail("품목 고르기", "추정 결과가 나오지 않음");
    if (!(await press(page, "실제배출량으로 신고"))) fail("신고 방법", "'실제배출량으로 신고' 단추가 없음");
    else {
      if ((await focused(page)) !== "calc-direct") fail("신고 방법", "초점이 직접배출량 칸으로 가지 않음");
      if (await page.$(".calc-stats")) fail("신고 방법", "값을 넣기 전인데 결과가 보임");
      await page.type("#calc-direct", "2.9");
      await pause(250);
      if (!(await page.$(".calc-compare"))) fail("실제 배출량", "기본값으로 신고할 때와의 견줌이 나오지 않음");
      await detail(page, fail);
    }
    await page.select("#calc-year", "2031");
    await pause(250);
    if (!(await page.$(".calc-flag"))) fail("연도", "가정한 값이 있다는 안내가 나오지 않음");
    if (!(await press(page, "개정안"))) fail("CBAM 계수", "'개정안' 단추가 없음");
    const rows = await page.$$eval('.calc-out [aria-label="연도별 추정"] tbody tr', (nodes) => nodes.length);
    if (rows < 5) fail("연도별 추정", `표의 행이 ${rows}개뿐임`);
    await print(page, fail);
    const seen = await measure(page);
    if (seen.overflow || seen.wide.length) fail("결과", `가로로 넘침(${seen.wide.join(", ") || `${seen.width}px`})`);
    if (seen.broken.length) fail("결과", `깨진 값이 찍힘(${seen.broken.join(", ")})`);
    for (const one of await violations(page)) fail("접근성", `${one.id}(${one.impact}) ${one.count}곳: ${one.at}`);
    // 초기화: 넣은 것을 지우고 품목을 찾는 칸으로 돌아간다
    if (!(await press(page, "초기화"))) fail("초기화", "'초기화' 단추가 없음");
    else if ((await focused(page)) !== "calc-q" || (await page.$(".calc-stats"))) fail("초기화", "누른 뒤에 품목을 찾는 칸으로 돌아가지 않음");
  }
  for (const error of took()) fail("화면 오류", error);
  await page.close();
  return 1;
}

export async function calc(browser, base, plan) {
  const failures = [];
  if (!plan.good) return { name: "인증서 비용 추정 다뤄 보기", checked: 0, failures: [{ check: "calc", where: "#calc", why: "추정에 쓸 품목 자료가 사이트에 없음" }] };
  let checked = 0;
  // 폰, 노트북, 그리고 넣는 칸이 따로 밀리는 넓은 화면
  for (const width of [390, 1280, 1920]) checked += await walk(browser, base, width, failures);
  return { name: "인증서 비용 추정 다뤄 보기", checked, failures };
}
