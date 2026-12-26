// 장면 넘기기: 화면 전체에 깔린 사진과 그 위의 글이 함께 다음 장면으로 넘어간다(첫 화면의 큰 머리).
// 시간은 재지 않는다. 고른 단추의 선이 다 차면(css/hero.css의 움직임이 끝나면) 다음 장면으로 넘어가므로, 선이 멈추면 넘김도 멈춘다.
//   멈추는 때: 멈춤 단추를 눌렀을 때, 글이나 단추를 가리키거나 자판으로 초점을 옮겼을 때, 큰 머리가 화면 밖으로 나갔을 때.
//   움직임 줄이기를 켠 사람에게는 선이 차지 않아 저절로 넘어가지 않는다. 단추로 넘겨 볼 수 있다.
// 첫 장면의 사진만 바로 받고, 나머지는 화면이 다 뜬 뒤에 한 장면씩 미리 받는다.
import { h } from "./dom.js";
import { moving } from "./motion.js";

const WAIT_MS = 1500;   // 아직 받지 못한 사진을 기다리는 시간. 넘으면 바탕색 위에서 넘긴다

const ready = (node) => {
  const image = node.querySelector("img");
  const loaded = image && image.decode ? image.decode().catch(() => {}) : Promise.resolve();
  return Promise.race([loaded, new Promise((resolve) => { window.setTimeout(resolve, WAIT_MS); })]);
};

// scenes: [{ key, name, fact, picture(eager) → 사진, note → 글 }]. { pictures, notes, bar, attach(root) }를 돌려준다. 놓는 자리는 부르는 쪽이 정한다.
export function stage(scenes) {
  const slots = scenes.map((scene, index) => h("span", { class: "scene", "data-key": scene.key, "data-on": index === 0 ? "first" : null }, index === 0 ? scene.picture(true) : null));
  const notes = scenes.map((scene, index) => h("div", { class: "scene-note", "data-key": scene.key, "data-on": index === 0 ? "first" : null, inert: index === 0 ? null : true }, scene.note));
  const tabs = scenes.map((scene, index) => h("button", { class: "scene-tab", type: "button", "aria-pressed": index === 0 ? "true" : "false", onclick: () => go(index) }, [
    h("span", { class: "st-line", "aria-hidden": "true" }, h("i", { onanimationend: () => go((index + 1) % scenes.length) })),
    h("span", { class: "st-name", text: scene.name }),
    h("span", { class: "st-fact", text: scene.fact }),
  ]));
  const pause = h("button", { class: "scene-pause", type: "button", "aria-label": "자동 넘김 멈춤", "aria-pressed": "false" });
  const bar = h("div", { class: "scene-bar", role: "group", "aria-label": "첫 화면의 장면 선택" }, [...tabs, scenes.length > 1 && moving() ? pause : null]);
  let at = 0;
  let asked = 0;

  const load = (index) => {
    const slot = slots[index];
    if (!slot.firstChild) slot.append(scenes[index].picture(true));
    return ready(slot);
  };

  async function go(index) {
    if (index === at) return;
    const mine = asked += 1;
    await load(index);
    if (mine !== asked) return;   // 기다리는 사이에 다른 장면을 골랐다
    for (const list of [slots, notes]) {
      for (const node of list) node.removeAttribute("data-out");
      list[at].removeAttribute("data-on");
      list[at].setAttribute("data-out", "");
      list[index].setAttribute("data-on", "");
    }
    notes[at].inert = true;
    notes[index].inert = false;
    tabs[at].setAttribute("aria-pressed", "false");
    tabs[index].setAttribute("aria-pressed", "true");
    at = index;
    load((index + 1) % scenes.length);
  }

  // root: 큰 머리. 멈춤의 표시(data-paused, data-held, data-away)를 여기에 단다
  function attach(root) {
    pause.addEventListener("click", () => {
      const held = root.toggleAttribute("data-paused");
      pause.setAttribute("aria-pressed", String(held));
    });
    // 손가락으로 눌러도 초점이 간다. 그때 멈추면 다시 움직이게 할 길이 없으므로 자판으로 옮긴 초점(:focus-visible)에서만 멈춘다.
    // 가리킴과 초점은 따로 오가므로 따로 센다. 마우스가 지나갔다고 초점이 있는 글을 넘겨 버리지 않는다(:hover로 물으면 손가락으로 누른 뒤에도 참이라 멈춘 채로 남는다)
    const why = { over: false, focus: false };
    const hold = (key, value) => { why[key] = value; root.toggleAttribute("data-held", why.over || why.focus); };
    for (const area of [...notes, ...tabs]) {
      area.addEventListener("pointerenter", () => hold("over", true));
      area.addEventListener("pointerleave", () => hold("over", false));
      area.addEventListener("focusin", (event) => { if (event.target.matches(":focus-visible")) hold("focus", true); });
      area.addEventListener("focusout", () => hold("focus", false));
    }
    if (typeof IntersectionObserver === "function") {
      new IntersectionObserver((entries) => root.toggleAttribute("data-away", !entries[entries.length - 1].isIntersecting), { threshold: 0.15 }).observe(root);
    }
    if (scenes.length < 2) return;
    const next = () => window.setTimeout(() => load(1), 300);
    if (document.readyState === "complete") next(); else window.addEventListener("load", next, { once: true });
  }

  return { pictures: h("div", { class: "scenes", "aria-hidden": "true" }, slots), notes: h("div", { class: "scene-notes" }, notes), bar, attach };
}
