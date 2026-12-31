// EU 집행위원회 문서에 붙이는 날짜의 글. 문서가 스스로 적은 날짜(issued)와 이 사이트가 그 판을 처음 받은 날(received, 원문 대장에서는 date)은 뜻이 다르다.
// 문서에 날짜가 적혀 있으면 그 날짜만, 없으면 받은 날을 '수집'이라고 밝혀 적는다. 화면 요소를 다루지 않는다(tests/test_doc_dates.py).
export function dated(doc) {
  if (doc.issued) return doc.issued;
  const received = doc.received || doc.date;
  return received ? `${received} 수집` : "";
}
