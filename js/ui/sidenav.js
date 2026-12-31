// 좁은 화면에서 가로로 넘겨 보는 메뉴 줄: 화면 안의 고르기(소식의 주제 .side-nav, 규제의 묶음 .slide-chips, 자료의 종류 .tool-chips), 화면 머리 띠의 탭(.tabs), 머리글의 주 메뉴(.site-nav).
// 고른 것이 줄의 밖에 있으면(끝에 있는 '영국·해외', '원문·자료') 보이는 자리로 옮긴다. 화면을 그린 뒤에 app.js가 부른다.
function reveal(nav, on) {
  if (!on || nav.scrollWidth <= nav.clientWidth) return;
  const left = on.getBoundingClientRect().left - nav.getBoundingClientRect().left;   // 줄의 왼쪽 끝에서 고른 것까지
  nav.scrollLeft = Math.max(0, nav.scrollLeft + left - (nav.clientWidth - on.offsetWidth) / 2);
}

export function showPicked(root) {
  for (const nav of root.querySelectorAll(".side-nav, .slide-chips, .tool-chips")) reveal(nav, nav.querySelector('[aria-current="true"]'));
  for (const nav of root.querySelectorAll(".tabs")) reveal(nav, nav.querySelector("[aria-current]"));
  const menu = document.querySelector(".site-nav");
  if (menu) reveal(menu, menu.querySelector(':scope > [aria-current="page"]'));
}
