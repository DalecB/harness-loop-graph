---
name: 하네스 작업 현황
description: .agent/ 기록을 기능 단위로 모아 "지금 나를 기다리는 것"부터 보여 주는 단일 HTML 대시보드
colors:
  bg: "light-dark(#ffffff, #0e0f11)"
  panel: "light-dark(#f7f7f8, #16171a)"
  hover: "light-dark(#f0f0f3, #1d1e22)"
  ink: "light-dark(#18181b, #ececef)"
  muted: "light-dark(#5d6067, #a1a3aa)"
  line: "light-dark(#e6e6ea, #27282d)"
  accent: "light-dark(#5b5bd6, #9b9bf5)"
  accent-soft: "light-dark(#eeeefc, #23234a)"
  amber: "light-dark(#a35200, #f5b14a)"
  amber-soft: "light-dark(#fff4e5, #2e2210)"
typography:
  headline:
    fontFamily: "IBM Plex Sans KR, Apple SD Gothic Neo, Malgun Gothic, Noto Sans KR, system-ui, sans-serif"
    fontSize: "26px"
    fontWeight: 600
    lineHeight: 1.2
    letterSpacing: "-0.02em"
  title:
    fontFamily: "IBM Plex Sans KR, Apple SD Gothic Neo, Malgun Gothic, Noto Sans KR, system-ui, sans-serif"
    fontSize: "15px"
    fontWeight: 600
    lineHeight: 1.55
  body:
    fontFamily: "IBM Plex Sans KR, Apple SD Gothic Neo, Malgun Gothic, Noto Sans KR, system-ui, sans-serif"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.55
  body-secondary:
    fontFamily: "IBM Plex Sans KR, Apple SD Gothic Neo, Malgun Gothic, Noto Sans KR, system-ui, sans-serif"
    fontSize: "13px"
    fontWeight: 400
    lineHeight: 1.55
  label:
    fontFamily: "IBM Plex Sans KR, Apple SD Gothic Neo, Malgun Gothic, Noto Sans KR, system-ui, sans-serif"
    fontSize: "12px"
    fontWeight: 400
    lineHeight: 1.55
  stat-value:
    fontFamily: "IBM Plex Sans KR, Apple SD Gothic Neo, Malgun Gothic, Noto Sans KR, system-ui, sans-serif"
    fontSize: "26px"
    fontWeight: 600
    lineHeight: 1.3
    letterSpacing: "-0.01em"
  mono:
    fontFamily: "ui-monospace, SFMono-Regular, Menlo, monospace"
    fontSize: "12.5px"
    fontWeight: 400
    lineHeight: 1.6
rounded:
  bar: "2px"
  tag: "4px"
  control: "6px"
  panel: "8px"
  pill: "10px"
spacing:
  xs: "4px"
  sm: "8px"
  md: "12px"
  row-y: "14px"
  lg: "16px"
  xl: "20px"
  xxl: "32px"
  section: "36px"
components:
  nav-item:
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "7px 10px"
  nav-item-current:
    backgroundColor: "{colors.accent-soft}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
  nav-item-hover:
    backgroundColor: "{colors.hover}"
  list-row:
    backgroundColor: "{colors.bg}"
    textColor: "{colors.ink}"
    typography: "{typography.body}"
    padding: "14px 16px"
  list-row-hover:
    backgroundColor: "{colors.hover}"
  list-row-selected:
    backgroundColor: "{colors.accent-soft}"
  tag:
    textColor: "{colors.muted}"
    typography: "{typography.label}"
    rounded: "{rounded.tag}"
    padding: "0 6px"
  tag-estimated:
    textColor: "{colors.amber}"
    typography: "{typography.label}"
    rounded: "{rounded.tag}"
    padding: "0 6px"
  count-badge:
    backgroundColor: "{colors.amber-soft}"
    textColor: "{colors.amber}"
    typography: "{typography.label}"
    rounded: "{rounded.pill}"
    padding: "0 7px"
    height: "20px"
  tab:
    textColor: "{colors.muted}"
    padding: "10px 12px"
  tab-selected:
    textColor: "{colors.ink}"
  button-secondary:
    backgroundColor: "{colors.bg}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "6px 12px"
  button-icon:
    backgroundColor: "{colors.bg}"
    textColor: "{colors.muted}"
    rounded: "{rounded.control}"
    size: "32px"
  chip:
    backgroundColor: "{colors.bg}"
    textColor: "{colors.ink}"
    typography: "{typography.body-secondary}"
    rounded: "{rounded.pill}"
    padding: "3px 12px"
  chip-pressed:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.bg}"
    rounded: "{rounded.pill}"
  stat:
    textColor: "{colors.ink}"
    typography: "{typography.stat-value}"
    padding: "14px 16px"
  stat-approvals:
    textColor: "{colors.amber}"
    typography: "{typography.stat-value}"
  matrix-cell:
    rounded: "{rounded.control}"
    padding: "6px 8px"
  matrix-cell-hover:
    backgroundColor: "{colors.hover}"
  dot:
    textColor: "{colors.muted}"
    typography: "{typography.label}"
    rounded: "{rounded.pill}"
    height: "28px"
  dot-review:
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    height: "28px"
  dot-review-approve:
    backgroundColor: "{colors.accent-soft}"
    textColor: "{colors.accent}"
    rounded: "{rounded.control}"
  dot-review-changes:
    backgroundColor: "{colors.amber-soft}"
    textColor: "{colors.amber}"
    rounded: "{rounded.control}"
  thumb:
    backgroundColor: "{colors.panel}"
    rounded: "{rounded.control}"
  heat-cell:
    backgroundColor: "{colors.panel}"
    rounded: "{rounded.tag}"
    width: "36px"
    height: "28px"
  panel-list:
    backgroundColor: "{colors.bg}"
    rounded: "{rounded.panel}"
  drawer:
    backgroundColor: "{colors.bg}"
    width: "min(520px, 100%)"
---

# Design System: 하네스 작업 현황

## Overview

**Creative North Star: "조용한 작업대"**

매일 여러 번 열어 보는 도구다. 차분하고 정확해야 한다. 사용자가 두 번의 재선택 끝에 고른 방향은 은유 없는 SaaS 표준이고, 품질 기준은 Linear, Vercel, Sentry, GitHub다. 화면은 흰 바탕(다크 모드에선 거의 검정)에 회색 글자, 인디고 강조색 하나로 끝난다. 장식은 넣지 않는다. 위계는 굵기와 회색의 농도, 1px 선으로만 만든다.

첫 화면은 "지금 나를 기다리는 것"에 답한다. 제목 아래 요약 한 줄이 승인·미확인 건수를 먼저 말하고, 요약 숫자는 떠 있는 지표 카드가 아니라 테두리 하나로 묶은 숫자 띠에 둔다. 전체 현황은 기다리는 일과 최근 결정을 두 칸으로 나란히 놓고, 그 아래 기능 × 저장소 표, 활동 열지도, 저장소 기록 원문이 이어진다. 기능 화면은 한 번에 한 기능만 보여 주고, 행 사이 여백을 넉넉히 두어 밀도보다 읽힘을 택한다. 카드를 쌓지 않고 테두리 하나로 묶은 행 목록을 쓰며, 행을 누르면 오른쪽에서 상세 패널이 미끄러져 나온다. 움직임은 이 180ms 슬라이드 하나뿐이다.

기록이 자유 문장이라 어떤 값은 추정이다. 추정은 숨기지 않고 호박색(amber)으로 표시한다. 이 화면에서 "봐야 한다"를 색으로 말하는 건 호박색뿐이며, 빨강과 초록은 쓰지 않는다.

**Key Characteristics:**
- 248px 왼쪽 레일과 최대 1160px 본문 열, 휴대폰에서는 레일이 위쪽 가로 스크롤 띠가 된다
- 카드 대신 1px 선으로 나눈 행 목록, 둥근 모서리 8px은 패널에만
- 인디고 하나로 선택·현재 위치·진행·링크·활동량을 표시, 호박색은 주의가 필요한 숫자와 추정 표시에만
- IBM Plex Sans KR 한 벌, 본문 14px, 보조 13px, 라벨 12px
- 그림자는 오른쪽 상세 패널 하나에만
- 라이트/다크 모두 `light-dark()` 한 줄로 정의

## Colors

무채에 가까운 회색 위에 인디고 하나, 예외 표시용 호박색 하나만 둔 절제된 팔레트다. 모든 색은 `:root`에서 `light-dark(라이트, 다크)`로 한 번에 정의하고, `data-theme` 속성으로 강제 전환할 수 있다.

### Primary
- **차분한 인디고** (#5b5bd6 / 다크 #9b9bf5): 현재 선택된 기능, 선택된 탭의 밑줄, 진행 단계 막대의 완료 구간, 저장소별 활동 막대, 활동 열지도의 농도(`color-mix`로 14 / 30 / 50 / 72 / 100% 다섯 단계), 리뷰 "통과" 점의 글자, 증거 썸네일 호버 테두리, 링크, 포커스 링, 추천 문구 앞의 "추천". 화면에서 "지금 어디에 있고 어디까지 왔나"를 말하는 색이다.
- **옅은 인디고** (#eeeefc / 다크 #23234a): 현재 기능 내비 항목과 선택된 행의 바탕, 리뷰 "통과" 점의 바탕, 텍스트 선택 영역.

### Secondary
- **번트 앰버** (#a35200 / 다크 #f5b14a): 레일의 대기 건수 배지 숫자, 숫자 띠의 "승인 대기" 값, 리뷰 "수정 요청" 점의 글자, "상태 추정"·"확인 남음 N" 태그의 글자와 테두리.
- **옅은 앰버** (#fff4e5 / 다크 #2e2210): 대기 건수 배지와 "수정 요청" 점의 바탕.

### Neutral
- **종이 흰색** (#ffffff / 다크 #0e0f11): 페이지, 행, 상세 패널 바탕.
- **옅은 회색 판** (#f7f7f8 / 다크 #16171a): 왼쪽 레일, 표 머리줄, 안내 상자(`.how`), 코드 블록, 썸네일 자리, 활동 열지도의 0건 칸 바탕.
- **호버 회색** (#f0f0f3 / 다크 #1d1e22): 행·내비·버튼에 마우스를 올렸을 때만.
- **잉크** (#18181b / 다크 #ececef): 본문과 제목, 결정 행의 필드 이름(`.fk`), 눌린 필터 칩의 바탕(글자는 `bg`).
- **흐린 잉크** (#5d6067 / 다크 #a1a3aa): 아이디, 날짜, 보조 설명, 비선택 탭, 표 머리, 그룹 소제목.
- **머리카락 선** (#e6e6ea / 다크 #27282d): 행 사이 구분선, 패널 테두리, 단계 막대의 미완료 구간.

### Named Rules
**The One Indigo Rule.** 강조색은 인디고 하나다. 선택·현재·진행·링크·포커스, 그리고 활동량의 농도 외에는 쓰지 않는다. 농도는 새 색을 만들지 않고 `color-mix(in srgb, var(--accent) N%, var(--bg))`로 낸다.

**The Amber Means Look Rule.** 호박색은 "봐야 할 것"에만 쓴다. 지금 쓰이는 곳은 다섯이다: 레일의 대기 건수 배지, 숫자 띠의 승인 대기 값, 리뷰 "수정 요청" 점, 기록에서 추정한 상태("상태 추정"), 세션 메모의 "확인 남음" 태그. 완료·T3·승인됨·통과 같은 상태는 중립 회색이나 인디고로 두고, 빨강·초록 상태색은 쓰지 않는다.

## Typography

**Body Font:** IBM Plex Sans KR (대체 서체 Apple SD Gothic Neo, Malgun Gothic, Noto Sans KR, system-ui)
**Mono Font:** ui-monospace, SFMono-Regular, Menlo (코드 블록과 키 표시에만)

**Character:** 한글과 라틴을 한 벌로 다루는 엔지니어링 톤의 산세리프. 표시용 서체를 따로 두지 않고 크기와 굵기 차이만으로 위계를 만든다. 숫자에는 `font-variant-numeric: tabular-nums`(`.num`)를 걸어 건수와 날짜가 세로로 맞는다.

### Hierarchy
- **Headline** (600, 26px, 1.2, 자간 -0.02em): 화면 제목 하나(`h1`). 기능 이름 또는 "전체 현황".
- **Stat value** (600, 26px, 1.3, 자간 -0.01em): 숫자 띠의 값만. 위에 13px 흐린 이름, 아래에 12px 흐린 내역을 붙인다.
- **Lede** (400, 15px, 흐린 잉크): 제목 바로 아래 한 줄 요약.
- **Title** (600, 15px): 구역 제목(`h2`), 작업 제목(`h3`), 상세 패널 제목. 옆에 흐린 400 굵기 건수를 붙인다. 전체 현황의 기능별 소제목(`h3.fh`)과 저장소 기록 소제목은 한 단계 낮춰 14px 600.
- **Body** (400, 14px, 1.55): 행 제목은 500, 그 밖의 본문은 400. 긴 글은 70ch에서 끊는다.
- **Secondary** (400, 13px, 흐린 잉크): 아이디, 날짜, 행 부제, 표 머리, 안내문, 그룹 소제목(500), 필터 칩, 테스트 수 변화 줄, 매트릭스 칸의 상태 문장.
- **Label** (400–600, 12px): 태그, 배지, 단계 이름, 레일 내비의 단계 부제, 시도·리뷰 점, 썸네일 캡션, 열지도 숫자와 범례, 키 표시.

### Named Rules
**The Fixed Ramp Rule.** 26 / 15 / 14 / 13 / 12px(코드 12.5px) 밖의 크기를 새로 만들지 않는다. 위계가 더 필요하면 굵기(400/500/600)와 회색으로 해결한다.

## Layout

두 칸 그리드다. 왼쪽은 248px 레일로 기능 목록과 건수를 담고, 화면 높이에 고정(sticky)된다. 오른쪽 본문은 좌우 `max(4vw, 16px)` 여백 안에 최대 1160px 열 하나다.

- **전체 현황:** 제목 → 요약 → 숫자 띠 → 두 칸(왼쪽 3fr "기다리는 일", 오른쪽 2fr "최근 결정" 5건, 사이 32px) → 기능 × 저장소 표 → 활동 → 기타(저장소 기록 원문, 접힘) → 경고(접힘).
- **기능 화면:** 제목 → 요약 → 숫자 띠 → "나를 기다리는 것" → 진행 단계 → 탭(작업 / 결정 / 증거 / 문서 / 지난 승인 / 활동).

숫자 띠는 `auto-fit, minmax(150px, 1fr)` 그리드로 여섯 칸까지 한 줄에 놓는다. 구역 사이 36px, 탭 위 40px, 작업 묶음 사이 32px, 행 안쪽 14px 16px, 그 밖의 간격은 4–8–12–16–20px 단위로 움직인다.

1000px 이하에서는 두 칸이 한 칸으로 쌓인다. 760px 이하에서는 레일이 위로 올라가 가로로 스크롤되는 띠가 되고, 내비 항목은 테두리 있는 알약 모양으로 바뀐다. 행과 단계 줄은 두 칸으로 접히고, 숫자 띠는 2열, 작업 계약(`.contract`)은 1열이 되며, 표의 "저장소별 단계" 열은 숨긴다. 가로 스크롤은 `.scroll`, `.tabs`, 레일 띠 안에서만 허용하고 페이지 전체는 `overflow-x: clip`으로 막는다. 안전 영역(`env(safe-area-inset-*)`)을 좌우 여백과 상세 패널에 반영한다.

## Elevation & Depth

기본은 평면이다. 깊이는 판 색(`panel`)과 1px 선으로만 나눈다. 그림자는 오른쪽 상세 패널 하나에만 있고, 본문 위에 떠 있다는 사실을 알리는 용도다.

### Shadow Vocabulary
- **패널 그림자** (`box-shadow: 0 12px 32px -8px light-dark(rgba(20,20,40,.18), rgba(0,0,0,.6))`): 상세 패널(`.drawer`) 전용.

### Named Rules
**The One Floating Thing Rule.** 떠 있는 것은 상세 패널 하나다. 행, 목록, 탭, 버튼에는 그림자를 넣지 않는다.

## Shapes

모서리는 2 / 4 / 6 / 8 / 10px 다섯 단계뿐이고 역할에 따라 정해진다. 목록·표·숫자 띠·안내 상자·빈 상태 같은 패널은 8px, 내비 항목·버튼·매트릭스 칸·리뷰 점·썸네일·포커스 링은 6px, 태그·키 표시·열지도 칸은 4px, 건수 배지·필터 칩·시도 점은 10px 알약, 진행 막대·활동 막대·범례 견본은 2px. 테두리는 언제나 1px `line` 색이고, 빈 상태만 점선이다. 아이콘은 닫기 버튼의 인라인 SVG(1.6px 선, 둥근 끝) 하나뿐이다.

## Components

### Buttons
- **Shape:** 살짝 둥근 모서리 (6px).
- **Secondary ("더 보기"):** 흰 바탕, 1px 선 테두리, 6px 12px.
- **Icon (닫기):** 32px 정사각, 흰 바탕, 1px 선, 흐린 잉크 14px SVG.
- **Hover / Focus:** 호버는 바탕만 `hover` 회색으로. 포커스는 모든 요소 공통으로 2px 인디고 외곽선, 2px 띄움, 6px 둥글기.

### Chips (태그·배지·필터 칩·점)
- **태그:** 12px, 줄높이 18px, 4px 둥글기, 1px 선 테두리, 흐린 잉크. T3는 잉크 색 600 굵기로 한 단계 세게. 추정 태그는 호박색 글자에 호박색 45% 테두리.
- **건수 배지:** 레일에서만. 12px 600 굵기, 옅은 앰버 바탕에 앰버 숫자, 10px 알약, 높이 20px. 0건이면 배지를 그리지 않는다.
- **필터 칩(`.chip`):** 증거 탭의 종류 필터. 흰 바탕, 1px 선, 10px 알약, 3px 12px, 13px. 각 칩에 건수를 붙인다. 호버는 회색, 눌림(`aria-pressed=true`)은 잉크 바탕에 흰 글자로 뒤집는다. 인디고를 쓰지 않는다.
- **시도·리뷰 점(`.dot`):** 작업마다 시도와 리뷰를 시간순으로 한 줄에 늘어놓는다. 28px 높이, 최소 28px 폭, 12px. 시도는 10px 알약에 흐린 숫자, 리뷰는 6px 사각에 잉크 "R1". 리뷰 통과는 옅은 인디고 바탕에 인디고 600, 수정 요청은 옅은 앰버 바탕에 앰버 600. 테두리 대신 바탕이 판정을 말한다.

### Cards / Containers
- **목록 패널(`.list`):** 8px 둥글기, 1px 선 테두리, 안쪽 행들은 위쪽 1px 선으로 나눈다. 카드처럼 떠 있지 않다.
- **빈 상태(`.empty`):** 1px 점선, 8px 둥글기, 18px 16px, 흐린 잉크 한 문장.
- **안내 상자(`.how`):** 판 색 바탕, 1px 선, 8px, 13px 글.
- **숫자 띠(`.stats`):** 8px 패널 하나를 여러 칸으로 나누고 칸 사이를 왼쪽 1px 선으로 가른다. 칸마다 13px 흐린 이름 / 26px 600 값(tabular-nums) / 12px 흐린 내역. 내역은 숫자가 무엇으로 이루어졌는지 적는다(T3 사람 N건, 완료·시도·리뷰, 이미지·영상·로그, 일수·오늘). 승인 대기 값만 앰버. 칸은 떠 있지 않다.
- **두 칸(`.two`):** 3fr / 2fr, 사이 32px, 위쪽 맞춤. 1000px 이하에서 쌓인다.
- **접힘(`details`):** 오래된 시도·리뷰(최근 4건 밖)는 `.older`에, 저장소 기록 원문(저장소마다 BASELINE · PROGRESS · LESSONS)은 `.records`에 접어 둔다. 요약 줄은 13px 흐린 잉크, 원문은 `.rawtxt`(pre-wrap, 70ch).

### Navigation
- **레일 내비:** 투명 바탕의 전폭 버튼, 7px 10px, 6px 둥글기. 호버는 회색, 현재 기능은 옅은 인디고 바탕에 500 굵기(`aria-current=page`). 이름이 길면 말줄임.
- **레일 내비 부제:** 기능 이름 아래 12px 흐린 잉크로 저장소들의 현재 단계를 "리뷰 · dev"처럼 적는다.
- **탭:** 아래 1px 선 위에 놓인 글자 탭. 비선택은 흐린 잉크, 선택은 잉크 500 굵기에 2px 인디고 밑줄. 옆에 12px 건수.
- **휴대폰:** 레일 내비가 테두리 있는 가로 알약 줄로 바뀌고, 그룹 라벨과 키 안내는 숨긴다.

### 행 (Signature)
목록의 기본 단위. 76px 아이디 열 / 제목 / 메타(날짜) 세 칸 그리드, 부제는 두 번째 칸부터 끝까지. 제목 500, 나머지 13px 흐린 잉크. 추천이 있으면 부제에 인디고 "추천"을 앞세운다. 행 전체가 버튼이며 호버는 회색, 선택(`aria-selected`)은 옅은 인디고.

결정 행은 부제 자리에 필드 목록(`.fields`)을 둔다. 기록의 필드 중 앞 세 개를 한 줄씩, 잉크 500 필드 이름(`.fk`) 뒤에 흐린 값을 붙이고 각 줄은 2줄에서 자른다. 결정 탭은 날짜별로 묶어 "오늘 · 날짜 · N건" 그룹 소제목 아래 목록을 둔다(최근 날짜 먼저).

### 진행 단계 트랙 (Signature)
저장소마다 누를 수 있는 한 줄: 저장소 이름과 브랜치(170px) / 4칸 트랙(구현·리뷰·dev·master)과 그 아래 상태 문장 / "확인 남음 N" 앰버 태그와 최근 날짜. 각 칸 위에 4px 높이, 2px 둥글기 막대가 있고 완료 구간은 인디고, 나머지는 선 색. 현재 단계 이름만 잉크 500. 상태 문장(`.status`)은 13px 흐린 잉크로 2줄에서 자른다. 누르면 세션 원문이 상세 패널로 열린다.

### 기능 × 저장소 표 (Signature)
전체 현황의 매트릭스. 행 머리는 기능 이름 링크(500, 최소 150px)와 그 아래 "대기 N", 열은 저장소. 칸(`.cell`)은 최소 200px의 투명 버튼으로 6px 둥글기, 6px 8px 안쪽, 호버 회색. 칸 안에 진행 단계 트랙, 2줄로 자른 상태 문장, 있으면 "확인 남음 N" 앰버 태그. 세션이 없는 칸은 가운데 흐린 "—". 표 아래 한 줄로 추정값임을 밝힌다.

### 증거 썸네일 격자
`auto-fill, minmax(160px, 1fr)`, 사이 12px. 그림은 4:3, 위쪽 기준 `object-fit: cover`, 1px 선, 6px 둥글기, 판 색 바탕. 이미지는 `build.py --thumbs`가 HTML 안에 넣은 data-URI JPEG 축소본을 먼저 쓰고, 없으면 원본 경로를 쓴다. 영상은 같은 상자에 "영상 · 확장자 · 크기" 글자. 아래 12px 캡션(파일 경로, 말줄임)과 12px 흐린 보조 줄(저장소 · 작업 · 날짜). 호버는 테두리만 인디고. 이미지·영상이 아닌 파일은 격자 아래 표로 둔다.

### 상세 패널 (Signature)
행을 누르면 오른쪽에서 `min(520px, 100%)` 폭 패널이 `transform` 180ms `cubic-bezier(.16,1,.3,1)`로 들어온다. 동작 줄이기 설정이면 전환 없이 나타난다. 머리줄(제목 + 닫기)과 본문(96px 라벨 칸의 정의 목록 → 안내 상자 → 원문)으로 나뉜다. j/k로 행을 옮기고 Esc로 닫는다. 화면을 다시 그릴 때마다 j/k 위치는 처음으로 돌아간다.

### 활동 열지도와 막대
- **열지도(`.heat`):** 날짜 × 시간대 표. 칸은 36 × 28px, 4px 둥글기, 3px 간격, 12px 숫자. 0건은 판 색, 1–29 / 30–59 / 60–99 / 100–199 / 200+ 다섯 단계는 인디고 농도(14 / 30 / 50 / 72 / 100%). 아래에 2px 둥글기 14px 견본으로 "적음 … 많음" 범례와 구간 숫자를 적는다. 횟수만 세고 내용은 싣지 않는다.
- **저장소별 막대:** 저장소 이름 110px / 막대 / 건수 56px 세 칸. 막대는 10px 높이, 2px 둥글기, 인디고. 길이는 CSSOM으로 넣는다(인라인 style 속성 없이).
- **테스트 수 변화 줄(`.metric`):** 작업의 시도·리뷰 점 아래 13px 한 줄. "테스트 수 처음 → 마지막 (+차이)"를 tabular-nums로. 색은 넣지 않는다.

## Do's and Don'ts

### Do:
- **Do** 첫 화면을 "나를 기다리는 것"으로 시작하고, 승인 대기와 실환경 확인을 소제목으로 나눈다. 요약 숫자는 테두리 하나로 묶은 숫자 띠에 내역과 함께 둔다.
- **Do** 색은 `:root`의 `light-dark()` 토큰으로만 쓴다. 새 색이 필요하면 토큰을 먼저 정의한다.
- **Do** 추정값과 주의가 필요한 숫자에는 호박색을 쓴다: "상태 추정"·"확인 남음" 태그, 승인 대기 값, 대기 배지, 수정 요청 점(The Amber Means Look Rule).
- **Do** 숫자와 날짜에는 `.num`(tabular-nums)을 건다.
- **Do** 목록은 1px 선으로 나눈 행으로, 테두리 8px 패널 하나에 담는다.
- **Do** 모든 화면 글자는 `textContent`로 넣고, UI 문구는 한국어로 쓴다.

### Don't:
- **Don't** 요약 숫자를 떠 있는 지표 카드로 쪼개지 않는다. 숫자 띠 하나, 활동 열지도 하나 외에 차트를 더하지 않는다.
- **Don't** 빨강·초록 상태색을 쓰지 않는다. 완료와 T3도 중립 회색이다.
- **Don't** 운송·지하철·시간표 같은 은유 세계를 끌어오지 않는다.
- **Don't** 상세 패널 말고는 그림자를 넣지 않는다.
- **Don't** 인디고 말고 두 번째 강조색을 만들지 않는다. 열지도 농도도 인디고 `color-mix`로만 낸다.
- **Don't** 행을 떠 있는 카드로 쪼개지 않는다.
