// 공유 미리보기 그림의 뒤에 까는 것: 실제 사진(sources/photos.json)이 있으면 그 사진을, 없으면 점 지도를 깐다.
// 사진은 사이트에 싣는 파일을 그대로 쓴다. 1200x630보다 큰 꼴이 둘(첫 화면의 큰 머리 hero, 화면 머리 띠 band)이므로 있는 것 가운데 앞의 것을 고른다.
import { heroMap } from "/site/js/ui/heromap.js";

export async function lay(back, id, at) {
  if (!id) {
    const map = heroMap();
    map.className = "map-back";
    back.append(map);
    return;
  }
  const photo = (await (await fetch("/sources/photos.json")).json()).photos.find((one) => one.id === id);
  const image = new Image();
  image.alt = "";
  image.src = `/site/assets/photos/${id}-${photo.cuts.hero ? "hero" : "band"}.webp`;
  if (at) image.style.objectPosition = at;
  back.dataset.photo = id;
  back.append(image);
  await image.decode();
}
