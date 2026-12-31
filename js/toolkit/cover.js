// 자료의 표지 그림: 책자, 표, 발표자료, 영상, 공고, 법령을 모양으로 구분한다. 꾸밈이므로 읽어 주지 않는다(종류의 이름은 줄에 글로 적는다).
// 색은 css/toolkit-tiles.css의 --cover로 정한다.
const NS = "http://www.w3.org/2000/svg";
const PAGE = '<path class="cv-page" d="M6 3h30l12 12v46H6z" /><path class="cv-fold" d="M36 3v12h12z" />';
const LINES = (rows) => rows.map(([y, width]) => `<rect class="cv-line" x="13" y="${y}" width="${width}" height="2.4" rx="1.2" />`).join("");
const ART = {
  book: '<path class="cv-fill" d="M9 3h36a3 3 0 0 1 3 3v52a3 3 0 0 1-3 3H9a4 4 0 0 1-4-4V7a4 4 0 0 1 4-4z" /><path class="cv-dark" d="M9 3h4v58H9a4 4 0 0 1-4-4V7a4 4 0 0 1 4-4z" /><rect class="cv-page" x="19" y="13" width="23" height="15" rx="1.5" /><rect class="cv-ink" x="22.5" y="17.5" width="16" height="2.2" rx="1.1" /><rect class="cv-ink" x="22.5" y="22" width="10" height="2.2" rx="1.1" /><rect class="cv-light" x="19" y="51" width="13" height="2.2" rx="1.1" />',
  sheet: `${PAGE}<rect class="cv-fill" x="12" y="23" width="30" height="7" /><path class="cv-grid" d="M12 23h30v30H12zM12 30h30M12 37.7h30M12 45.4h30M22 23v30M32 23v30" /><rect class="cv-fill" x="12" y="13" width="15" height="3" rx="1.5" />`,
  slides: '<rect class="cv-page" x="2" y="12" width="50" height="37" rx="3" /><path class="cv-fill" d="M5 12h44a3 3 0 0 1 3 3v6H2v-6a3 3 0 0 1 3-3z" /><rect class="cv-fill" x="10" y="35" width="6" height="8" /><rect class="cv-fill" x="20" y="29" width="6" height="14" /><rect class="cv-fill" x="30" y="32" width="6" height="11" /><rect class="cv-fill" x="40" y="26" width="6" height="17" /><path class="cv-stand" d="M27 49v7M19 57h16" />',
  video: '<rect class="cv-fill" x="2" y="13" width="50" height="35" rx="4" /><circle class="cv-page" cx="27" cy="29" r="9.5" /><path class="cv-ink" d="M24.3 24.4v9.2l7.6-4.6z" /><rect class="cv-light" x="8" y="42.4" width="38" height="2" rx="1" /><rect class="cv-page" x="8" y="42.4" width="14" height="2" rx="1" />',
  notice: `${PAGE}<path class="cv-fill" d="M6 3h30v12h12v6H6z" /><path class="cv-dark" d="M36 3v12h12z" />${LINES([[29, 28], [35, 28], [41, 28], [47, 17]])}`,
  law: `${PAGE}<text class="cv-sign" x="27" y="43" text-anchor="middle">§</text><rect class="cv-fill" x="13" y="50" width="28" height="3" rx="1.5" />`,
};

export function cover(form) {
  const svg = document.createElementNS(NS, "svg");
  for (const [key, value] of Object.entries({ viewBox: "0 0 54 64", width: 54, height: 64, "aria-hidden": "true", class: "cover", "data-form": form })) svg.setAttribute(key, value);
  svg.innerHTML = ART[form] || ART.notice;   // 이 파일에 든 고정된 그림이다. 데이터가 아니다.
  return svg;
}
