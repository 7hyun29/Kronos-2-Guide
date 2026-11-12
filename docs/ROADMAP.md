# 심화 레퍼런스 작업 기록

첫걸음 가이드(`index.html`, 6단계)와 **심화 레퍼런스 4페이지 완성**(2026-11-12).

## 완료
- `advanced.html`(허브), `sound-editing.html`, `effects.html`, `connect-setup.html`
- 공통 자산 `assets/`, 빌드 `tools/build.py`, 전체 통합 검색(첫걸음 ↔ 심화 이동)
- `index.html` 헤더에 첫걸음 / 심화 전환, `#요소id`로 들어오면 해당 단계 탭을 열고 이동

## 다음에 해볼 만한 것
- Sequencer · 녹음 심화 (MIDI · 오디오 트랙, 패턴, RPPR)
- Combination 심화 (Key Zone · Velocity Zone, Timbre 설정)
- Wave Sequence · Drum Kit 편집

## 결정된 구조
- 첫걸음 `index.html`은 그대로 두고, 헤더에 **첫걸음 / 심화 레퍼런스** 전환 추가
- 심화는 페이지를 나눔: `advanced.html`(허브), `sound-editing.html`, `effects.html`, `connect-setup.html`
- 공통 파일: `assets/common.css`, `assets/advanced.css`, `assets/presentation.css`, `assets/tw-config.js`(Tailwind 설정), `assets/site.js`(검색 · 이동), `assets/search-index.js`(사이트 전체 검색 색인)
- 검색은 사이트 전체 통합. 다른 페이지 결과는 `페이지.html#요소id`로 이동, `index.html`은 `#요소id`로 들어오면 해당 단계 탭을 열고 스크롤
- 매뉴얼 기준: 시스템 v3.1, 엔진 이름은 SGX-2로 통일, 부팅 시간 수치는 넣지 않음

## 넣을 주제 (사용자 선택)
1. 음색 편집 · 엔진별 심화 — HD-1 구조(OSC → Filter → Driver → Amp → EQ, EG · LFO · AMS), Tone Adjust, 엔진별 핵심 파라미터(SGX-2 · EP-1 · CX-3 · AL-1 · MS-20EX · PolysixEX · MOD-7 · STR-1)
2. 이펙트
3. 연결 · 설정 — MIDI · USB로 DAW 연결, 오디오 입출력, Global 설정(페달 · 튜닝 · 벨로시티 커브 등)

## 이펙트 조사 메모 (Operation Guide "Using Effects", p.219~)
- 구성: Insert 12(IFX1–12), Master 2(MFX1–2), Total 2(TFX1–2), 모두 스테레오 입출력. 이펙트 종류 197개
- 카테고리: Dynamics 000–010, EQ/Filter 011–026, OD/Amp/Mic 027–039, Cho/Fln/Phs 040–054, Mod/P.Shift 055–076, Delay 077–099, Reverb/ER 100–108, Mono-Mono 109–140, Mono/Mono 141–185, Vintage 186–197(EP-1 · CX-3용)
- 신호 흐름: OSC/Timbre → (Bus Select) IFX → Send1/2 → MFX → Return1/2 → TFX → MAIN L/R. Set List는 TFX2 뒤에 9밴드 그래픽 EQ
- Bus Select: L/R(TFX 거쳐 MAIN), IFX1–12, 1–4 · 1/2 · 3/4(INDIVIDUAL 출력, 이펙트 안 거침), Off(MFX에만 보냄)
- Program: P8 Insert Effect → Routing / Insert FX 페이지, P9 Master/Total Effect → Routing. Combination · Sequencer: P8 Routing1/2(Timbre/Track별)
- IFX: 팝업에서 카테고리별 선택, On/Off, Chain 체크로 직렬 연결, IFX 뒤 Pan · Bus Sel · Send1/2 · REC Bus · Ctrl Bus. Copy/Swap Insert Effect 메뉴
- MFX: Send1/2가 0이면 안 들림. Wet만 출력, Return1/2로 출력 레벨
- TFX: 최종 보정, Off면 원음 통과
- Combination에서 실제 Send = Timbre Send × Program 안의 Send. Program 쪽이 0이면 0
- Dmod: 컨트롤러 · MIDI로 이펙트 파라미터 실시간 조절. 예) IFX1 = 091 L/C/R BPM Delay, Input Level Dmod +100, Source = JS+Y(CC#01) → 조이스틱으로 딜레이 양 조절. SW1 = SW1 Mod.CC#80 Toggle → Feedback Source에 지정
- MIDI/Tempo Sync: BPM = MIDI로 두면 딜레이 · LFO가 TEMPO 노브 · KARMA 템포를 따라감
- FX Control Bus(2개): 사이드체인(보코더 · 컴프 · 게이트), REC Bus: 특정 소리만 샘플링/녹음
- 오디오 입력에 이펙트: Global P0 Basic Setup → Audio 페이지에서 입력별 Bus Select · Send · Pan · Level, 저장은 Write Global Setting. 6-in 6-out 이펙터, 보코더(외부 마이크로 내부 소리 제어) 가능. 하울링(발진) 주의
- Effect Preset(P): 이펙트별 설정을 프리셋으로 저장 (p.231), Common FX LFO (p.230) — 아직 세부 미확인
- 처리량은 P0의 Perf Meters 탭에서 확인

## (기록) 조사 당시 남았던 항목 — 모두 반영됨
- Common FX LFO, Effect Presets 세부 (Operation Guide p.230–231)
- 음색 편집: HD-1 Program P1–P9 페이지 구성, 엔진별 Tone Adjust 항목 (Parameter Guide)
- 연결 · 설정: USB-MIDI · MIDI 채널 · Local Control · MIDI Clock, AUDIO OUTPUT MAIN/INDIVIDUAL, S/P DIF, USB 오디오, Global 튜닝 · 트랜스포즈 · 벨로시티/애프터터치 커브 · 페달 설정
