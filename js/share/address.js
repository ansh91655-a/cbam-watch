// 화면의 주소(#…)를 링크로 보낼 주소로 바꾼다. 보낼 주소는 글마다 만들어 둔 작은 쪽(s/<주소>.html)이고, 대화방에 그 글의 제목과 설명, 그림이 뜬다(tools/publish/share).
// 글마다의 쪽이 없는 화면은 메뉴의 쪽 뒤에 #값을 붙인다. 쪽을 열면 그 값까지 넘겨 같은 화면이 열린다.
//   #item-20261222-ec-1a2b       → s/item-20261222-ec-1a2b.html
//   #law-32023R0956.art-7.2      → s/law-32023R0956.html#art-7.2
//   #cn-72081000                 → s/cn.html#72081000
// 화면 요소를 다루지 않으므로 node로 시험한다(tests/test_share.py).

// 화면의 주소를 이름, 값, 값 안의 자리로 가른다
function split(hash) {
  const [name, ...rest] = String(hash || "").replace(/^#/, "").split("-");
  const value = rest.join("-");
  const dot = value.indexOf(".");
  return { name, value, first: dot < 0 ? value : value.slice(0, dot), tail: dot < 0 ? "" : value.slice(dot + 1) };
}

// list: { folder, pages: { 화면의 이름: [글마다의 쪽이 있는 값] } } (data/share.json)
// 보낼 수 있는 쪽이 없는 화면이면 null(그때는 지금 주소를 그대로 보낸다)
export function sharePath(hash, list) {
  const { name, value, first, tail } = split(hash);
  const pages = list && list.pages ? list.pages[name] : null;
  if (!pages) return null;
  const page = (route, more) => `${list.folder}/${route}.html${more ? `#${more}` : ""}`;
  if (!value) return page(name, "");
  if (name === "item") return page(`item-${value}`, "");   // 소식은 모두 쪽이 있다(목록에는 적지 않는다)
  return pages.includes(first) ? page(`${name}-${first}`, tail) : page(name, value);
}
