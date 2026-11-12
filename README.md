# KRONOS 2 첫걸음 가이드

KORG KRONOS 2를 처음 쓰는 연주자를 위한 6단계 인터랙티브 학습 사이트예요.
시스템 소프트웨어 **v3.1** 매뉴얼(Operation Guide · Parameter Guide)을 바탕으로 정리한 **비공식** 가이드입니다.

## 구성

| 단계 | 내용 |
| --- | --- |
| 1단계 · 전원 & 기본 화면 | 켜고 끄는 순서, 4가지 모드 차이, 앞면 버튼 다이어그램, 저장(Write) 체크리스트 |
| 2단계 · 9개 사운드 엔진 | SGX-2 · EP-1 · AL-1 등 엔진별 한 줄 요약 카드와 필터 |
| 3단계 · 합주 · 공연 준비 | Quick Layer / Quick Split, Set List 등록 · 저장, 풋스위치 전환 |
| 4단계 · KARMA & 아르페지에이터 | KARMA로 반주 패턴 만들기, Drum Track, 미니 시뮬레이터 |
| 5단계 · 샘플 & 샘플링 | 샘플 종류(ROM · EXs · User Sample Bank), 컴퓨터에서 받은 WAV · AIFF · SoundFont · Akai 불러오기, Samples Not Loaded 해결, KSC 자동 로드, 마이크 샘플링 · 리샘플링, 샘플 저장 |
| 6단계 · 문제 해결 FAQ | 소리가 안 날 때, 화면 터치 보정, 백업, 샘플링 문제, 공장 초기화 등 |

헤더의 검색창에서 "음색 합치기", "세트리스트 저장", "화면 터치 보정"처럼 하고 싶은 일을 입력하면 해당 내용으로 바로 이동해요.

## 심화 레퍼런스

첫걸음을 마친 뒤 필요한 만큼 찾아보는 상세 페이지예요. 헤더의 **첫걸음 가이드 / 심화 레퍼런스** 버튼으로 오가요.

| 페이지 | 내용 |
| --- | --- |
| `advanced.html` | 허브 · 자주 찾는 것 바로가기 |
| `sound-editing.html` | RT 노브 · Tone Adjust · COMPARE, HD-1 구조(오실레이터 · 필터 · 앰프 · LFO · EG · AMS), 벡터, EXi 고르기, 엔진별 핵심 파라미터 |
| `effects.html` | IFX · MFX · TFX 구조, Bus Select 라우팅, 197가지 종류, Dmod, 템포 싱크, Common FX LFO, 프리셋, 사이드체인, 외부 입력 · 보코더 |
| `connect-setup.html` | 뒷면 단자 지도, USB로 DAW 연결, Local Control, MIDI 채널 · 클럭, 오디오 입출력 · S/P DIF, 튜닝 · 벨로시티 커브 · 페달, Global 설정 |

헤더 검색은 첫걸음과 심화 레퍼런스 전체를 한 번에 찾아요.

## 파일 구조

- `index.html` — 첫걸음 가이드 (단독 실행 가능, 인라인 스타일)
- `advanced.html` 외 3개 — 심화 레퍼런스 (빌드 결과물)
- `content/*.html` — 심화 페이지 본문 원본. **심화 페이지는 이 파일을 고친 뒤 `python3 tools/build.py`로 다시 만들어요**
- `assets/` — 공통 스타일(`common.css`, `advanced.css`), Tailwind 설정(`tw-config.js`), 공통 스크립트(`site.js`), 전체 검색 색인(`search-index.js`, 자동 생성)
- `tools/build.py` — 심화 페이지 · 검색 색인 빌드, `tools/beginner-index.json` — 첫걸음 검색 항목

## 실행

`index.html`을 브라우저로 열면 바로 볼 수 있어요. 심화 페이지는 `assets/` 폴더가 같은 위치에 있어야 해요.
Tailwind CSS와 Google Fonts를 CDN으로 불러오므로 인터넷 연결이 필요해요.

GitHub Pages로 공개하려면 저장소 **Settings → Pages**에서 `main` 브랜치의 루트(`/`)를 선택하세요.
(비공개 저장소의 Pages는 유료 플랜에서만 쓸 수 있어요.)

## 안내

KORG, KRONOS, KARMA는 각 소유자의 상표예요. 정확한 내용은 Korg 공식 매뉴얼을 확인하세요.
