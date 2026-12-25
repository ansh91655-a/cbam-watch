// 자료 점검표: 양식을 열기 전에 모아 둘 자료. 부문을 고르면 그 부문에 필요한 것만 남는다.
// 체크 표시는 이 브라우저에만 남는다(js/prepare/done.js. 준비 목록과 열쇠가 다르다).
import { cleared, keeper, pruned, REPORT_KEY, toggled } from "../../prepare/done.js";
import { hrefOf } from "../../report/place.js";
import { h } from "../../ui/dom.js";
import { icon } from "../../ui/icons.js";
import { basis, head, sheetLinks } from "./marks.js";

function storage() {
  try { return window.localStorage; } catch (error) { return null; }
}

const fits = (item, sector) => !sector || !item.sectors || item.sectors.includes(sector);

// 부문에 맞는 항목만 남긴 묶음들
export function picked(book, sector) {
  return book.groups.map((group) => ({ ...group, items: group.items.filter((item) => fits(item, sector)) })).filter((group) => group.items.length);
}

export function checkPage(book, asked) {
  const sector = (book.sectors.find(([key]) => key === asked) || [""])[0];
  const names = new Map(book.sectors);
  const groups = picked(book, sector);
  const known = new Set(book.groups.flatMap((group) => group.items.map((item) => item.id)));
  const ids = groups.flatMap((group) => group.items.map((item) => item.id));
  const keep = keeper(storage(), REPORT_KEY);
  let done = keep.read();
  const boxes = new Map();
  const state = h("span", { class: "count", role: "status", tabindex: "-1" });
  const clear = h("button", { type: "button", class: "linklike", text: "체크 모두 해제" });
  const counts = groups.map(() => h("span", { class: "count" }));

  function show() {
    for (const [id, { box, node }] of boxes) {
      const on = done.has(id);
      box.checked = on;
      if (on) node.dataset.done = "true"; else delete node.dataset.done;
    }
    const all = ids.filter((id) => done.has(id)).length;
    state.textContent = all ? `확인한 항목 ${all}/${ids.length}` : `항목 ${ids.length}개`;
    clear.hidden = !all;
    groups.forEach((group, at) => {
      const part = group.items.filter((item) => done.has(item.id)).length;
      counts[at].textContent = part ? `${part}/${group.items.length}` : `${group.items.length}개`;
    });
  }

  // 적기 전에 저장소를 다시 읽는다(다른 탭에서 한 표시를 덮어쓰지 않게)
  const save = (next) => { done = pruned(next(keep.read()), known); keep.write(done); show(); };
  clear.addEventListener("click", () => { save((now) => cleared(now, ids)); state.focus(); });

  function row(item) {
    const box = h("input", { type: "checkbox", class: "prep-box", "aria-label": `확인함: ${item.title}` });
    const node = h("li", { class: "prep-item" }, [
      h("label", { class: "prep-check" }, box),
      h("div", { class: "prep-body prep-split" }, [
        h("p", { class: "prep-head" }, [h("strong", { text: item.title }), !sector && item.sectors ? h("span", { class: "pill", text: item.sectors.map((key) => names.get(key)).join(", ") }) : null]),
        h("p", { class: "prep-text", text: item.text }),
        h("div", { class: "prep-side" }, h("div", { class: "prep-ways" }, [sheetLinks(item.sheets, "입력하는 시트"), basis(item)])),
      ]),
    ]);
    boxes.set(item.id, { box, node });
    box.addEventListener("change", () => save((now) => toggled(now, item.id, box.checked)));
    return node;
  }

  const chip = (key, name) => h("a", { class: "chip", href: hrefOf("check", key), "aria-current": key === sector ? "true" : null, text: name });
  const page = [
    h("section", { class: "stack", "aria-labelledby": "h-rep-check" }, [
      head("h-rep-check", sector ? `자료 점검표: ${names.get(sector)}` : "자료 점검표"),
      h("p", { class: "sec-lead", text: book.lead }),
      h("nav", { class: "chips prep-roles", "aria-label": "부문 선택" }, [chip("", "전체"), ...book.sectors.map(([key, name]) => chip(key, name))]),
      h("div", { class: "prep-bar" }, [
        h("div", { class: "prep-state" }, [state, clear]),
        h("button", { type: "button", class: "btn", onclick: () => window.print() }, [icon("download", 15), h("span", { text: "인쇄 또는 PDF 저장" })]),
      ]),
    ]),
    ...groups.map((group, at) => h("section", { class: "prep-group", "aria-labelledby": `h-rep-group-${group.id}` }, [
      h("div", { class: "sec-head" }, [h("h3", { id: `h-rep-group-${group.id}`, text: group.title }), counts[at]]),
      h("ol", { class: "prep-list" }, group.items.map(row)),
    ])),
    h("p", { class: "prep-note", text: "체크 표시는 이 브라우저에만 저장되며 외부로 전송되지 않습니다." }),
  ];
  show();
  return page;
}
