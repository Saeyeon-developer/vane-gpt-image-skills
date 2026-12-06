# 대문 프롬프트 가이드

프롬프트 본문은 영어로 쓰고, 이미지에 들어갈 문구만 원문(한국어 등) 그대로 둔다. 섹션 머리말은 대문자로 써서 GPT가 구획을 분명히 읽게 한다. 모든 결정은 이미 Claude가 내렸으므로 형용사를 나열하지 말고 **위치·크기·색·재질**로 말한다.

## 골격

```
Design a finished horizontal community-channel header banner (landscape 3:2 canvas, 1536x1024).
Archetype: <A~I 이름> — <한 문장 요약>.

LETTERBOX: The canvas is 1536x1024, but the banner itself is a <1536x640> horizontal strip
centered vertically (from y=<192> to y=<832>), i.e. a <2.4:1> banner. Above and below the strip,
fill with plain flat <hex> and nothing else. Every element of the design — background art, frame,
repeating text strips, stickers, title, decorations — must sit entirely inside the strip,
with text and faces at least 5% away from the strip's edges.
All LAYOUT percentages below are relative to the strip, not the canvas.
(최종이 3:2면 이 섹션 대신 "Keep all text and faces at least 5% away from every edge.")
(띠 높이 = 1536 / 목표비율, 위 여백 = (1024 - 띠 높이) / 2)

LAYOUT (percentages of the canvas):
- Title block: centered horizontally, vertical center at <y>%, width about <w>% ...
- Characters: ...
- Info line / badge: ...
- Background layers: ...

TEXT — render exactly these strings and no other readable text:
1. Main title: "<문구>" (<N> Korean syllables: <음-절-분-해>). <레터링 처리>. Largest element.
2. Subtitle: "<문구>" (<N> syllables). <처리>. About 35% of title height.
3. Small badge: "<문구>". <처리>.
Decorative filler text, if any, must be in English capitals only (e.g. "<WORD>").

CHARACTERS:
- [Image 1] <이름>: <위치/크기/포즈/표정>. Match the reference exactly: <머리색, 눈색(오드아이면 좌우), 귀·뿔·장식, 의상 핵심>.
- ...

STYLE & RENDERING: <일러스트 매체, 선 굵기, 셰이딩, 질감>.
COLOR PALETTE: main <hex>, secondary <hex>, accent <hex>, neutrals <hex>.
DECORATION: <장식 목록과 위치>, kept away from the title letters and faces.

AVOID: misspelled or extra Korean text, gibberish glyphs, watermarks, signatures, UI frames,
logos not listed above, cropped heads, extra fingers, duplicated characters.
```

## 한국어 문구 규칙

- 타이틀 한 줄은 8음절 이하, 전체 2줄 이하로 한다. 길면 서브 타이틀로 나눈다.
- 문구마다 음절 수와 음절 분해("페-일-린")를 함께 적는다. 받침이 많은 글자, 겹받침, 비슷한 모양(ㅐ/ㅔ, ㅚ/ㅙ)은 분해가 특히 효과적이다.
- 같은 문구가 두 번 나오지 않게 "exactly once"를 붙인다.
- 영어로 대체할 수 있는 장식 텍스트(반복 띠, 잡지 조각, 코드명)는 영어로만 둔다.
- 최종 규격에서 높이 12px 미만이 될 글자는 넣지 않는다. 600×400이면 생성 캔버스 기준 높이 30px 이상이 필요하다.

## 레터링 어휘

| 원하는 느낌 | 영어 표현 |
|---|---|
| 버블 스티커 | chunky rounded bubble lettering, glossy candy highlights, inner gradient <hex→hex>, thick white outer stroke plus a second darker outline, slight 3D drop |
| 금박 명판 | elegant gold-foil Korean serif (Myeongjo-style), embossed bevel, subtle specular shine, set inside an ornate framed plaque |
| 글리치 에디토리얼 | heavy condensed Korean gothic, RGB chromatic-aberration split, thin scanlines, enclosed in corner brackets 「 」 |
| 붓 자막 | hand-brushed Korean calligraphy subtitle, black ink on a white strip |
| 입체 압출 | massive extruded block letters, beveled metal faces, strong rim light |
| 손글씨 감성 | thin handwritten Korean script, generous letter spacing, soft shadow |
| 이탤릭 액션 | slanted ultra-bold gothic, motion-blur trails, hard drop shadow |
| 네온 | neon tube lettering, outer glow in <hex>, dark wall behind |

## 캐릭터 지정

- 참고 이미지마다 역할을 하나만 준다: `character reference` / `style reference only` / `edit target`.
- 오드아이·비대칭 장식은 "left eye blue, right eye red (character's own left/right)"처럼 좌우를 명시한다.
- SD/치비는 "super-deformed chibi, about 2.5 heads tall, die-cut sticker with 6px white border"처럼 비율과 테두리를 쓴다.
- 반투명 배경 캐릭터: "large faded illustration of <이름> at 40% opacity tinted <hex>, bleeding off the left edge".

## 수정 프롬프트

```
Edit the provided image (edit target). Change only this: <한 가지>.
Everything else — layout, characters, colors, all other text — stays identical.
```

문구를 고칠 때는 틀린 글자와 올바른 글자를 모두 적는다: `The subtitle currently reads "대운" — it must read "대회" (대-회).`
