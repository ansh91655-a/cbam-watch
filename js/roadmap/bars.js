// 첫 신고 일정의 그림에 놓는 기간의 띠: 줄(lane)마다 띠의 자리와 너비를 그림 너비의 비율(%)로 셈한다.
// 화면 요소를 다루지 않으므로 node로 시험한다(tests/test_roadmap.py).
import { nextDay } from "../calendar/ics.js";

const LANES = ["term", "work", "next"];   // 언제의 수입분·보고기간인지, 그동안 할 일, 다음 신고를 위한 할 일
const FAR = 70;                            // 띠가 이보다 오른쪽에서 시작하면 이름을 띠의 오른쪽 끝에 맞춘다
const ROOM = 20;                           // 다음 띠까지의 사이가 이보다 좁으면 이름만 적고 날짜는 적지 않는다

const round = (value) => Math.round(value * 10000) / 100;

// 돌려주는 것: [{ lane, bars: [{ ...기간, left, width, cut(그림의 끝에서 잘렸는지), side("left"·"right"), tight(이름만 적을 자리인지) }] }]. 빈 줄은 뺀다.
export function lanesOf(periods, key, span) {
  return LANES.map((lane) => ({
    lane,
    bars: (periods || []).filter((one) => one.lane === lane && (one.roles || []).includes(key)).map((one) => {
      const start = Math.max(0, span.at(one.from));
      const end = Math.min(1, span.at(nextDay(one.to)));   // 마지막 날의 끝까지 그린다
      return { ...one, left: round(start), width: round(end - start), cut: span.at(nextDay(one.to)) > 1, side: round(start) > FAR ? "right" : "left" };
    }).filter((bar) => bar.width > 0 && bar.left < 100).sort((a, b) => a.left - b.left)
      .map((bar, index, all) => ({ ...bar, tight: Boolean(all[index + 1]) && all[index + 1].left - bar.left < ROOM })),
  })).filter((one) => one.bars.length);
}
