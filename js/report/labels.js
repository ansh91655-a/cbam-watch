// 배출량 보고서 안내에서 되풀이해 쓰는 이름: 칸의 구분, 근거 자료, 간접배출량을 산정하는지, 온실가스.
export const NEED = { must: "필수", when: "해당 시", optional: "선택", auto: "자동 계산" };
export const SOURCE = { template: "양식", manual: "사용 설명서" };

export const INDIRECT = {
  yes: { name: "산정함", text: "간접배출량을 산정해 입력합니다. H 시트에 전력의 수급과 배출계수를 작성합니다." },
  precursor: { name: "전구물질 분만 해당", text: "제품 자체의 간접배출량은 산정하지 않습니다. 간접배출량을 산정하는 전구물질을 쓰면 그 값만 제품에 더해지며, 이 계산은 양식이 자동으로 처리합니다." },
  no: { name: "산정하지 않음", text: "이 품목에는 간접배출량을 산정하지 않습니다." },
};
export const GASES = { n2o: "아산화질소", pfc: "과불화탄소" };
