#!/usr/bin/env python3
"""심화 레퍼런스 페이지 빌드 스크립트.

content/<이름>.html (본문 조각)을 공통 머리말 · 헤더 · 목차와 합쳐
저장소 루트의 <이름>.html 로 만들고, 사이트 전체 검색 색인
assets/search-index.js 를 다시 만들어요.

- 목차: 본문의 <section id="..." data-toc="목차 이름"> 에서 자동 생성
- 검색: data-kw 속성이 있는 요소마다 한 항목
  (제목 = data-title 또는 data-toc, 설명 = data-desc)
- 첫걸음(index.html) 항목은 tools/beginner-index.json 에서 가져와요.
  index.html 의 검색 내용을 바꿨다면 이 파일도 함께 고쳐 주세요.

사용법:  python3 tools/build.py
"""
import html
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent

PAGES = [
    {"file": "advanced.html", "content": "advanced", "nav": "허브", "title": "KRONOS 2 심화 레퍼런스",
     "kicker": "심화 레퍼런스", "h1": "더 깊이 쓰고 싶을 때 펼쳐 보는 KRONOS 2",
     "lead": "첫걸음을 마쳤다면, 여기서 음색 편집 · 이펙트 · 연결과 설정을 필요한 만큼만 찾아보세요.", "toc": False},
    {"file": "sound-editing.html", "content": "sound-editing", "nav": "음색 편집 · 엔진", "title": "음색 편집 · 엔진별 심화 — KRONOS 2 심화 레퍼런스",
     "kicker": "심화 레퍼런스 · 01", "h1": "음색 편집 · 엔진별 심화",
     "lead": "빠른 편집부터 HD-1의 오실레이터 · 필터 · 앰프 · 모듈레이션, 그리고 엔진별 핵심 파라미터까지.", "toc": True},
    {"file": "effects.html", "content": "effects", "nav": "이펙트", "title": "이펙트 — KRONOS 2 심화 레퍼런스",
     "kicker": "심화 레퍼런스 · 02", "h1": "이펙트",
     "lead": "IFX 12 · MFX 2 · TFX 2의 구조와 라우팅, 실시간 제어(Dmod), 템포 싱크, 프리셋까지.", "toc": True},
    {"file": "connect-setup.html", "content": "connect-setup", "nav": "연결 · 설정", "title": "연결 · 설정 — KRONOS 2 심화 레퍼런스",
     "kicker": "심화 레퍼런스 · 03", "h1": "연결 · 설정",
     "lead": "뒷면 단자, 컴퓨터(DAW) 연결, 오디오 입출력, 그리고 튜닝 · 건반 감도 · 페달 같은 Global 설정.", "toc": True},
]

HEAD = """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="KORG KRONOS 2 비공식 심화 레퍼런스 (시스템 v3.1 기준)">
<link rel="icon" href="favicon.ico" sizes="48x48">
<link rel="icon" type="image/png" sizes="32x32" href="assets/icon/favicon-32.png">
<link rel="icon" type="image/png" sizes="16x16" href="assets/icon/favicon-16.png">
<link rel="apple-touch-icon" href="assets/icon/apple-touch-icon.png">
<link rel="manifest" href="site.webmanifest">
<meta name="theme-color" content="#0B0C0E">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap" rel="stylesheet">
<script src="https://cdn.tailwindcss.com"></script>
<script src="assets/tw-config.js"></script>
<link rel="stylesheet" href="assets/common.css">
<link rel="stylesheet" href="assets/advanced.css">
<link rel="stylesheet" href="assets/presentation.css">
</head>
<body class="min-h-screen">
<a href="#main" class="sr-only focus:not-sr-only focus:absolute focus:top-2 focus:left-2 focus:z-50 focus:px-4 focus:py-2 focus:rounded-lg focus:bg-led-blue focus:text-[#04141F] focus:font-bold">본문으로 건너뛰기</a>
<div class="flex min-h-screen">
  <div class="wood wood-l hidden md:block w-7 flex-none" aria-hidden="true"></div>
  <div class="flex-1 min-w-0">
    <div class="max-w-6xl mx-auto px-4 sm:px-8 pb-16">
"""

HEADER = """      <header class="flex flex-wrap gap-6 items-end justify-between pt-8 pb-6">
        <div class="flex flex-col gap-2 min-w-[260px]">
          <nav aria-label="가이드 전환" class="mode-switch inline-flex self-start p-1 rounded-full bg-metal-700 border border-line">
            <a href="index.html" class="px-3.5 py-1.5 rounded-full text-[13px] font-bold">첫걸음 가이드</a>
            <a href="advanced.html" aria-current="page" class="px-3.5 py-1.5 rounded-full text-[13px] font-bold">심화 레퍼런스</a>
          </nav>
          <div class="flex items-center gap-2.5 font-display font-bold text-xs tracking-[.22em] text-led-orange mt-1">
            <span class="w-2 h-2 rounded-full led-b" aria-hidden="true"></span>
            KORG KRONOS 2 · 시스템 v3.1 기준 · {kicker}
          </div>
          <h1 class="text-3xl sm:text-4xl font-bold tracking-tight leading-tight">{h1}</h1>
          <p class="text-ink-sub text-[15px] max-w-2xl">{lead}</p>
        </div>

        <div class="relative flex-1 basis-[340px] max-w-xl flex flex-col gap-2.5">
          <label for="search" class="text-[13px] text-ink-sub">사이트 전체에서 검색</label>
          <div class="flex items-center gap-3 h-[52px] px-4 rounded-xl bg-metal-700 border border-line-strong shadow-[inset_0_2px_6px_rgba(0,0,0,.5)] focus-within:border-led-blue focus-within:shadow-[inset_0_2px_6px_rgba(0,0,0,.5),0_0_0_3px_rgba(61,184,255,.18)] transition">
            <svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#3DB8FF" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg>
            <input id="search" type="search" autocomplete="off" role="combobox" aria-expanded="false" aria-controls="search-results" aria-autocomplete="list"
              placeholder="예: 리버브 길게, 필터 컷오프, DAW 연결"
              class="flex-1 min-w-0 h-full bg-transparent outline-none text-ink text-[15px] placeholder:text-[#7D848D]">
            <button id="search-clear" type="button" class="hidden text-ink-sub hover:text-ink text-sm px-1" aria-label="검색어 지우기">✕</button>
          </div>
          <div id="search-results" role="listbox" aria-label="검색 결과"
            class="hidden absolute left-0 right-0 top-[86px] z-30 rounded-xl overflow-hidden bg-metal-700 border border-line-strong shadow-[0_20px_40px_rgba(0,0,0,.6)] max-h-[60vh] overflow-y-auto"></div>
          <div class="flex flex-wrap gap-2">
{quick}
          </div>
        </div>
      </header>

      <nav aria-label="심화 레퍼런스 주제" class="sticky top-0 z-20 -mx-4 sm:mx-0 px-4 sm:px-0 py-2 bg-metal-950/90 backdrop-blur">
        <div class="flex gap-2.5 p-2.5 rounded-2xl bg-gradient-to-b from-[#1C1F23] to-metal-900 border border-line overflow-x-auto">
{topics}
        </div>
      </nav>
"""

QUICK = ["필터 컷오프", "리버브 길게", "드로바", "DAW 연결", "벨로시티 커브"]

FOOT = """      <footer class="mt-16 pt-6 border-t border-line text-[13px] text-ink-sub flex flex-wrap gap-3 justify-between">
        <span>비공식 학습 가이드 · KORG KRONOS 시스템 소프트웨어 v3.1 매뉴얼(Operation Guide · Parameter Guide)을 바탕으로 정리했어요.</span>
        <span>자세한 내용은 Korg 공식 매뉴얼을 확인하세요. KORG, KRONOS, KARMA는 각 소유자의 상표예요.</span>
      </footer>
    </div>
  </div>
  <div class="wood wood-r hidden md:block w-7 flex-none" aria-hidden="true"></div>
</div>
<script src="assets/search-index.js"></script>
{page_script}<script src="assets/site.js"></script>
</body>
</html>
"""

SECTION_RE = re.compile(r'<section\b[^>]*\bid="([^"]+)"[^>]*\bdata-toc="([^"]+)"', re.S)
KW_RE = re.compile(r'<[a-z0-9]+\b([^>]*\bdata-kw="[^"]*"[^>]*)>', re.S)
ATTR_RE = re.compile(r'\b(id|data-kw|data-title|data-toc|data-desc)="([^"]*)"')


def topic_nav(current):
    out = []
    for i, p in enumerate(PAGES):
        on = p["file"] == current
        num = "★" if i == 0 else str(i)
        cur = ' aria-current="page"' if on else ""
        out.append(
            f'          <a href="{p["file"]}"{cur} class="topic-link flex-1 basis-[170px] min-w-[160px] min-h-[52px] flex items-center gap-3 px-4 rounded-[10px] bg-[#181B1F] border border-line text-[#B7BDC5] transition">'
            f'<span class="tab-num flex-none w-7 h-7 inline-flex items-center justify-center rounded-full font-mono font-bold text-[13px] bg-line text-ink-soft">{num}</span>'
            f'<span class="text-sm font-bold leading-snug">{p["nav"]}</span></a>')
    return "\n".join(out)


def build_toc(body):
    items = SECTION_RE.findall(body)
    links = "\n".join(
        f'            <li><a href="#{sid}" data-toc-link class="toc-link block px-3 py-2 rounded-lg border border-transparent text-sm text-ink-sub hover:text-ink">{html.escape(label)}</a></li>'
        for sid, label in items)
    return f"""        <aside class="min-w-0 lg:sticky lg:top-24 self-start">
          <nav aria-label="이 페이지 목차" class="rounded-2xl bg-metal-700 border border-line p-3">
            <div class="px-3 pt-1 pb-2 font-mono font-bold text-[11px] tracking-[.18em] text-led-orange">이 페이지</div>
            <ol class="flex lg:flex-col gap-1 overflow-x-auto lg:overflow-visible">
{links}
            </ol>
          </nav>
        </aside>
"""


def collect_index(page_file, body):
    entries = []
    for m in KW_RE.finditer(body):
        attrs = dict(ATTR_RE.findall(m.group(1)))
        if "id" not in attrs:
            raise SystemExit(f"{page_file}: data-kw 요소에 id가 없어요: {m.group(0)[:80]}")
        title = attrs.get("data-title") or attrs.get("data-toc")
        if not title:
            raise SystemExit(f"{page_file}: #{attrs['id']} 에 data-title/data-toc가 없어요")
        entries.append({"page": page_file, "id": attrs["id"], "title": html.unescape(title),
                        "desc": html.unescape(attrs.get("data-desc", "")), "kw": html.unescape(attrs["data-kw"])})
    return entries


def main():
    index = json.loads((ROOT / "tools" / "beginner-index.json").read_text(encoding="utf-8"))
    ids_seen = {}
    for p in PAGES:
        src = (ROOT / "content" / f'{p["content"]}.html').read_text(encoding="utf-8")
        script = ""
        m = re.search(r"<!--\s*page-script\s*-->(.*)$", src, re.S)
        if m:
            script, src = m.group(1).strip() + "\n", src[:m.start()]
        for sid in re.findall(r'\bid="([^"]+)"', src):
            if sid in ids_seen.get(p["file"], set()):
                raise SystemExit(f'{p["file"]}: id 중복 "{sid}"')
            ids_seen.setdefault(p["file"], set()).add(sid)
        quick = "\n".join(
            f'            <button type="button" class="quick-q min-h-[36px] px-3.5 rounded-full bg-metal-600 border border-[#343A42] text-ink-soft text-[13px] hover:border-led-blue">{q}</button>'
            for q in QUICK)
        out = HEAD.format(title=p["title"])
        out += HEADER.format(kicker=p["kicker"], h1=p["h1"], lead=p["lead"], quick=quick, topics=topic_nav(p["file"]))
        if p["toc"]:
            out += '      <div class="mt-8 grid grid-cols-1 gap-8 lg:grid-cols-[220px_minmax(0,1fr)]">\n' + build_toc(src)
            out += '        <main id="main" class="min-w-0 flex flex-col gap-14">\n' + src.strip() + "\n        </main>\n      </div>\n"
        else:
            out += '      <main id="main" class="mt-8">\n' + src.strip() + "\n      </main>\n"
        out += FOOT.format(page_script=script)
        (ROOT / p["file"]).write_text(out, encoding="utf-8")
        index += collect_index(p["file"], src)
    js = ("/* 자동 생성 파일 — tools/build.py 가 만들어요. 직접 고치지 마세요. */\n"
          "window.KRONOS_INDEX = " + json.dumps(index, ensure_ascii=False, indent=0) + ";\n")
    (ROOT / "assets" / "search-index.js").write_text(js, encoding="utf-8")
    print(f"pages: {len(PAGES)}, search entries: {len(index)}")


if __name__ == "__main__":
    main()
