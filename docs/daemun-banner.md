# 대문 이미지 디자이너 (`daemun-banner`)

커뮤니티 채널 대문(헤더·배너)을 만드는 **Claude Code용** 스킬입니다. 이 포크에서 추가했고, 원본 Vane 스킬들과 달리 Codex가 아니라 Claude Code에서 실행합니다.

| 1280×533 (wide) | 600×400 (std) |
| :---: | :---: |
| ![와이드 예시](../previews/daemun-banner/example-wide-1280x533.png) | ![3:2 예시](../previews/daemun-banner/example-std-600x400.png) |

## 작동 방식

1. **Claude가 설계합니다.** 아키타입을 고르고, 영역 배치, 문구 강조 순서, 팔레트(hex), 레터링, 장식 밀도를 정해 영어 프롬프트로 씁니다.
2. **GPT가 그립니다.** `scripts/codex_image.py`가 Codex Claude Code 플러그인(`codex-companion.mjs task --write`)을 통해 Codex 내장 `image_gen`을 한 번 호출합니다. 프롬프트는 고쳐 쓰지 않고 그대로 전달됩니다.
3. **Claude가 검수하고 고칩니다.** 문구를 음절 단위로 대조하고 캐릭터, 크롭, 축소 가독성을 확인합니다. 문제가 있으면 `--edit`로 한 가지씩 수정합니다.
4. **규격을 맞춥니다.** `scripts/fit_banner.py`가 `wide`(1280×533), `std`(600×400) 또는 지정 크기로 크롭하고 축소합니다. 와이드는 레터박스로 생성한 뒤 `--letterbox`로 본체 띠를 자동 감지해 잘라냅니다.

아키타입은 9종입니다: A 스티커 팝, B 무대 기념, C 에디토리얼 글리치 콜라주, D 거대 타이틀, E 좌우 분할, F 대각선 액션, G 엠블럼 배지, H 슬라이스 라인업, I 풍경 속 작은 인물. D~I는 [Vane 영화 포스터 레이아웃](../skills/vane-cinematic-poster/references/layouts.md)에서 가로 배너에 맞게 옮긴 것입니다.

## 준비

- Codex CLI와 ChatGPT 로그인: Claude Code에서 `/codex:setup`으로 확인합니다.
- Python 3와 Pillow, Node.js가 필요합니다.

## 설치

Claude Code 사용자 스킬 폴더에 연결합니다. 저장소를 수정하면 바로 반영됩니다.

```powershell
New-Item -ItemType Junction -Path "$env:USERPROFILE\.claude\skills\daemun-banner" -Target "<저장소 경로>\skills\daemun-banner"
```

## 사용

새 Claude Code 세션에서 이렇게 요청합니다.

> 대문 만들어줘. 타이틀 "○○ 컨테스트 개최!", 서브 "…", 채널명 "…", 1280×533. 캐릭터 참고 이미지는 이 파일들.

생성은 1장에 약 1분 30초, 수정은 약 1분 걸립니다. 사용량은 로그인한 ChatGPT 계정의 Codex 한도에서 차감됩니다. 예시 이미지는 스킬을 테스트할 때 만든 오리지널 캐릭터입니다.
