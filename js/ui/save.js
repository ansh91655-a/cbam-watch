// 글을 파일로 내려받게 한다(표의 CSV, 달력 파일).
import { h } from "./dom.js";

// iPhone의 카카오톡 안에서 연 화면은 파일을 데이터 주소로 줄 때만 저장한다(카카오 안내: https://devtalk.kakao.com/t/topic/146168).
const byDataUrl = () => /KAKAOTALK/i.test(navigator.userAgent) && /iPhone|iPad|iPod/i.test(navigator.userAgent);

function press(href, name) {
  const link = h("a", { href, download: name });
  document.body.append(link);
  link.click();
  link.remove();
}

function save(name, text, type) {
  const blob = new Blob([text], { type });
  if (byDataUrl()) {
    const reader = new FileReader();
    reader.onload = () => press(reader.result, name);
    reader.readAsDataURL(blob);
    return;
  }
  const href = URL.createObjectURL(blob);
  press(href, name);
  setTimeout(() => URL.revokeObjectURL(href), 2000);
}

// 표 계산 프로그램이 한글을 제대로 읽도록 맨 앞에 BOM을 붙인다
export const saveCsv = (name, text) => save(name, `\uFEFF${text}`, "text/csv;charset=utf-8");
export const saveIcs = (name, text) => save(name, text, "text/calendar;charset=utf-8");
