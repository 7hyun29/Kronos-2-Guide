/* KRONOS 2 가이드 — 심화 페이지 공통 스크립트
   - 헤더 통합 검색 (window.KRONOS_INDEX, assets/search-index.js)
   - 목차 현재 위치 표시
   - #요소id 로 들어오면 그 위치로 이동 · 강조
   페이지별 스크립트는 window.KRONOS_REVEAL(id)를 정의해 숨은 패널(탭 등)을 먼저 열 수 있어요. */
(function () {
  'use strict';
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => Array.from(el.querySelectorAll(s));
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const here = (location.pathname.split('/').pop() || 'index.html');

  const PAGE_LABEL = {
    'index.html': '첫걸음',
    'advanced.html': '심화 · 허브',
    'sound-editing.html': '심화 · 음색 편집',
    'effects.html': '심화 · 이펙트',
    'connect-setup.html': '심화 · 연결 · 설정'
  };
  const STEP_LABEL = { 1: '1단계', 2: '2단계', 3: '3단계', 4: '4단계', 5: '5단계', 6: '6단계 FAQ' };

  /* ---------- 이동 · 강조 ---------- */
  function flash(el) {
    if (!el) return;
    el.classList.remove('flash'); void el.offsetWidth; el.classList.add('flash');
  }
  function reveal(id) {
    if (typeof window.KRONOS_REVEAL === 'function') window.KRONOS_REVEAL(id);
    requestAnimationFrame(() => {
      const el = document.getElementById(id);
      if (!el) return;
      el.scrollIntoView({ behavior: 'smooth', block: 'start' });
      flash(el);
    });
  }
  window.KRONOS_GO = reveal;

  /* ---------- 통합 검색 ---------- */
  const INDEX = (window.KRONOS_INDEX || []).slice();
  const norm = (s) => String(s).toLowerCase().replace(/[\s·\-_/()]+/g, '');
  INDEX.forEach((it) => { it._h = norm(it.title + it.desc + it.kw); });

  const input = $('#search'), box = $('#search-results'), clr = $('#search-clear');
  let results = [], active = -1;

  function where(it) {
    const p = PAGE_LABEL[it.page] || it.page;
    return it.page === 'index.html' && it.tab ? p + ' · ' + STEP_LABEL[it.tab] : p;
  }
  function hl(text, q) {
    const t = esc(text);
    const words = q.trim().split(/\s+/).filter(Boolean).map((w) => w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'));
    return words.length ? t.replace(new RegExp('(' + words.join('|') + ')', 'gi'), '<mark>$1</mark>') : t;
  }
  function search(q) {
    const raw = q.trim();
    if (clr) clr.classList.toggle('hidden', !raw);
    if (!raw) { closeBox(); return; }
    const words = raw.split(/\s+/).map(norm).filter(Boolean);
    const whole = norm(raw);
    if (!whole) { results = []; active = -1; renderBox(raw); return; }
    results = INDEX.map((it) => {
      let score = 0;
      if (it._h.includes(whole)) score += 10;
      if (norm(it.title).includes(whole)) score += 5;
      words.forEach((w) => { if (it._h.includes(w)) score += 2; });
      if (it.page === here) score += 1;
      const ok = words.every((w) => it._h.includes(w)) || it._h.includes(whole);
      return { it, score: ok ? score : 0 };
    }).filter((r) => r.score > 0).sort((a, b) => b.score - a.score).slice(0, 10).map((r) => r.it);
    active = results.length ? 0 : -1;
    renderBox(raw);
  }
  function renderBox(q) {
    if (!results.length) {
      box.innerHTML = `<div class="p-4 text-sm text-ink-sub">"${esc(q)}"에 맞는 내용을 못 찾았어요. 다른 말로 검색해 보세요. 예: 리버브, 필터, 페달</div>`;
    } else {
      box.innerHTML = results.map((r, i) => `
        <button type="button" role="option" id="sr-${i}" data-i="${i}" aria-selected="${i === active}"
          class="sr w-full text-left flex flex-col gap-0.5 px-4 py-3 border-t border-line first:border-t-0 ${i === active ? 'bg-[#12293A]' : 'hover:bg-metal-600'}">
          <span class="font-bold text-[15px] text-ink">${hl(r.title, q)}</span>
          <span class="text-[13px] ${i === active ? 'text-led-blue-soft' : 'text-ink-sub'}">${esc(where(r))} · ${esc(r.desc)}</span>
        </button>`).join('');
    }
    box.classList.remove('hidden');
    input.setAttribute('aria-expanded', 'true');
    if (active >= 0) input.setAttribute('aria-activedescendant', 'sr-' + active); else input.removeAttribute('aria-activedescendant');
  }
  function closeBox() { box.classList.add('hidden'); input.setAttribute('aria-expanded', 'false'); input.removeAttribute('aria-activedescendant'); }
  function go(it) {
    closeBox();
    if (it.page !== here) { location.href = it.page + '#' + it.id; return; }
    reveal(it.id);
  }
  if (input && box) {
    input.addEventListener('input', () => search(input.value));
    input.addEventListener('focus', () => { if (input.value.trim()) search(input.value); });
    input.addEventListener('keydown', (e) => {
      if (box.classList.contains('hidden') && e.key !== 'Escape') return;
      if (e.key === 'ArrowDown') { e.preventDefault(); if (results.length) { active = (active + 1) % results.length; renderBox(input.value); } }
      else if (e.key === 'ArrowUp') { e.preventDefault(); if (results.length) { active = (active - 1 + results.length) % results.length; renderBox(input.value); } }
      else if (e.key === 'Enter') { e.preventDefault(); if (results[active]) go(results[active]); }
      else if (e.key === 'Escape') closeBox();
    });
    box.addEventListener('mousedown', (e) => e.preventDefault());
    box.addEventListener('click', (e) => { const b = e.target.closest('.sr'); if (b) go(results[Number(b.dataset.i)]); });
    document.addEventListener('click', (e) => { if (!e.target.closest('#search-results') && e.target !== input) closeBox(); });
    if (clr) clr.addEventListener('click', () => { input.value = ''; search(''); input.focus(); });
    $$('.quick-q').forEach((b) => b.addEventListener('click', () => { input.value = b.textContent.trim(); input.focus(); search(input.value); }));
  }

  /* ---------- 목차 현재 위치 ---------- */
  const tocLinks = $$('[data-toc-link]');
  if (tocLinks.length && 'IntersectionObserver' in window) {
    const map = new Map(tocLinks.map((a) => [a.getAttribute('href').slice(1), a]));
    const io = new IntersectionObserver((entries) => {
      entries.forEach((en) => {
        if (!en.isIntersecting) return;
        tocLinks.forEach((a) => a.removeAttribute('aria-current'));
        const a = map.get(en.target.id);
        if (a) a.setAttribute('aria-current', 'true');
      });
    }, { rootMargin: '-20% 0px -70% 0px' });
    map.forEach((_, id) => { const el = document.getElementById(id); if (el) io.observe(el); });
  }
  tocLinks.forEach((a) => a.addEventListener('click', (e) => {
    e.preventDefault();
    const id = a.getAttribute('href').slice(1);
    try { history.replaceState(null, '', '#' + id); } catch (err) { /* ignore */ }
    reveal(id);
  }));

  /* ---------- 처음 들어올 때 #id ---------- */
  function fromHash() {
    const id = location.hash.slice(1);
    if (id && /^[A-Za-z0-9-]+$/.test(id) && document.getElementById(id)) reveal(id);
  }
  window.addEventListener('hashchange', fromHash);
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', fromHash); else setTimeout(fromHash, 0);
})();
