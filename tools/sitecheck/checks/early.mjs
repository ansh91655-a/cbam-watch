// 주소로 바로 연 화면: 먼저 받기 시작한 자료와 머리 사진(site/js/early.js)을 그 화면이 다 쓰는지, 여는 동안 화면이 밀리지 않는지.
// 글꼴이 오기 전후로 글줄이 달라지는 만큼은 어디서나 조금 밀리므로 그보다 큰 것만 잡는다.
// 화면마다 새 탭으로 연다(이미 열린 탭에서 주소만 바꾸면 먼저 받기가 돌지 않는다).
const SETTLE_MS = 700;
const LARGE_VIEWS = 3;      // 큰 화면에서는 사진만 큰 것으로 바뀌므로 첫 화면과 머리 띠가 있는 화면 둘만 본다
const MOST_SHIFT = 0.05;   // 밀린 정도(layout shift)의 합. 0.1부터 읽기에 거슬린다고 본다

function look() {
  const link = document.head.querySelector('link[rel="preload"][as="image"]');
  const used = [...document.querySelectorAll("main img")].map((one) => one.currentSrc);
  return {
    left: Object.keys(window.CBAM_EARLY || { "목록이 없음": 1 }), photo: link && !used.includes(link.href) ? link.getAttribute("href") : "",
    shift: window.seenShift || 0, opening: Boolean(document.querySelector("main .opening")),
  };
}

export async function early(browser, base, plan) {
  const failures = [];
  let checked = 0;
  for (const [width, views] of [[390, plan.openings], [1440, plan.openings], [2560, plan.openings.slice(0, LARGE_VIEWS)]]) {
    for (const view of views) {
      const page = await browser.newPage();
      await page.emulateMediaFeatures([{ name: "prefers-reduced-motion", value: "reduce" }]);
      await page.setViewport({ width, height: 900, deviceScaleFactor: 1 });
      await page.evaluateOnNewDocument(() => {
        window.seenShift = 0;
        new PerformanceObserver((list) => { for (const one of list.getEntries()) if (!one.hadRecentInput) window.seenShift += one.value; }).observe({ type: "layout-shift", buffered: true });
      });
      await page.goto(`${base}${view}`, { waitUntil: "networkidle2", timeout: 60000 });
      await new Promise((done) => setTimeout(done, SETTLE_MS));
      const seen = await page.evaluate(look);
      const why = [];
      if (seen.opening) why.push("여는 동안의 빈 틀이 그대로 남음");
      if (seen.left.length) why.push(`먼저 받고 쓰지 않은 자료: ${seen.left.join(", ")}`);
      if (seen.photo) why.push(`먼저 받고 쓰지 않은 사진: ${seen.photo}`);
      if (seen.shift > MOST_SHIFT) why.push(`여는 동안 화면이 밀림: ${seen.shift.toFixed(3)}`);
      if (why.length) failures.push({ check: "early", where: `${view} (너비 ${width})`, why: why.join("; ") });
      checked += 1;
      await page.close();
    }
  }
  return { name: "먼저 받는 자료와 여는 동안의 밀림", checked, failures };
}
