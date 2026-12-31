// 문서 하나의 화면에 놓는 사진의 이름: 한 부문만 다루는 문서는 그 부문의 사진, 나머지는 규정 원문의 사진(photo/where.js)
const BY_SECTOR = { "guide-5a": "cement", "guide-5b": "hydrogen", "guide-5c": "fertilisers", "guide-5d": "steel", "guide-5e": "aluminium", "guide-5f": "electricity" };
const SECTORS = new Set(Object.values(BY_SECTOR));

export function pictureOf(id) {
  const sector = BY_SECTOR[id] || String(id || "").replace(/^(fact|imp|faq)-/, "");
  return SECTORS.has(sector) ? `sector-${sector}` : "laws";
}
