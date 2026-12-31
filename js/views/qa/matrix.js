// 역할과 주제의 표: 줄은 문서의 장, 칸은 역할. 칸에는 질문의 수를 적고, 많을수록 바탕을 짙게 한다. 칸을 누르면 그 역할과 장의 질문만 보인다.
import { matrix } from "../../qa/find.js";
import { h, table } from "../../ui/dom.js";

const ANY = "전체 주제";

export function matrixTable(book, state, choose) {
  const { columns, rows, total, most } = matrix(book, state, state.text, state.bodies);
  const cell = (row, column, size, share) => {
    const on = state.role === column.key && state.section === row.key && (state.all || state.role || state.section);
    return h("td", { class: "num" }, h("button", {
      type: "button", class: "qa-cell", "aria-pressed": String(Boolean(on)), disabled: size || on ? null : true, style: `--w:${share.toFixed(3)}`,
      "aria-label": `${column.name}, ${row.name}, 질문 ${size}개`, text: size,
      onclick: (event) => {
        const at = event.currentTarget.closest("table").querySelectorAll(".qa-cell");
        const index = [...at].indexOf(event.currentTarget);
        choose({ role: column.key, section: row.key, ...(column.key || row.key ? {} : { all: true }) }, true);
        const again = document.querySelectorAll(".qa-table .qa-cell")[index];   // 표를 다시 그리므로 초점을 같은 칸으로 돌려놓는다
        if (again) again.focus({ preventScroll: true });
      },
    }));
  };
  const line = (row, sizes, whole) => h("tr", { "data-whole": whole ? "" : null }, [
    h("th", { scope: "row", text: row.name }), ...columns.map((column, at) => cell(row, column, sizes[at], whole ? 0 : sizes[at] / most))]);
  return table(["주제", ...columns.map((column) => ({ text: column.name, num: true }))],
    [line({ key: "", name: ANY }, total, true), ...rows.map((row) => line(row, row.cells, false))], "역할과 주제별 질문의 수");
}
