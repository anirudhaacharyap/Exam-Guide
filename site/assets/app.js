/* RL Lines: behaviour for the landing page, unit reader and revision page. No dependencies. */
(() => {
  'use strict';
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const store = {
    get(k, d) { try { const v = localStorage.getItem(k); return v == null ? d : JSON.parse(v); } catch { return d; } },
    set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch {} },
  };
  // Which subject this page belongs to: RL lives at the root (keys rl:*), others under /<subject>/ (keys <subject>:*).
  const SUBJ = document.body.dataset.subject || 'rl';
  const NS = SUBJ + ':';
  const BASE = SUBJ === 'rl' ? '' : '/' + SUBJ;
  const HOME = '/' + SUBJ + '/';
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const fine = matchMedia('(hover: hover) and (pointer: fine)').matches;
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const isTyping = (e) => { const t = e.target; return t && (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName)); };
  const LINE = { 1: '#1d5fd1', 2: '#11845b', 3: '#d08a06', 4: '#b4236f', 5: '#6a43c9' };
  const ICON_NEXT = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M4 10h12M11 5l5 5-5 5"/></svg>';
  const ICON_PREV = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M16 10H4M9 5l-5 5 5 5"/></svg>';

  /* ---------------- toast ---------------- */
  let toastTimer;
  function toast(msg) {
    const t = $('#toast'); if (!t) return;
    t.textContent = msg; t.classList.add('show');
    clearTimeout(toastTimer); toastTimer = setTimeout(() => t.classList.remove('show'), 2200);
  }

  /* ---------------- search ---------------- */
  const Search = (() => {
    const dlg = $('#search'), input = $('#search-input'), list = $('#search-results');
    let index = null, vocab = null, sel = -1, items = [], timer;
    const norm = (s) => s.toLowerCase().normalize('NFKD').replace(/[̀-ͯ]/g, '');
    const words = (s) => norm(s).match(/[a-z0-9Ͱ-Ͽ]+/g) || [];

    async function load() {
      if (index) return;
      const res = await fetch(BASE + '/search-index.json');
      const data = await res.json();
      index = data; vocab = new Set();
      for (const d of data.docs) {
        d.tl = norm(d.t); d.xl = norm(d.x); d.w = new Set(words(d.t + ' ' + d.x));
        d.w.forEach((w) => vocab.add(w));
      }
      vocab = [...vocab];
    }
    function lev(a, b, max) {
      if (Math.abs(a.length - b.length) > max) return max + 1;
      let prev = Array.from({ length: b.length + 1 }, (_, i) => i);
      for (let i = 1; i <= a.length; i++) {
        const cur = [i]; let best = i;
        for (let j = 1; j <= b.length; j++) {
          cur[j] = Math.min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
          best = Math.min(best, cur[j]);
        }
        if (best > max) return max + 1;
        prev = cur;
      }
      return prev[b.length];
    }
    function expand(tok, isLast) {
      const out = new Set([tok]);
      for (const w of vocab) {
        if (w === tok) continue;
        if (isLast && tok.length >= 2 && w.startsWith(tok)) { out.add(w); continue; }
        if (tok.length >= 4) { const max = tok.length >= 7 ? 2 : 1; if (lev(tok, w, max) <= max) out.add(w); }
      }
      return [...out];
    }
    function run(q) {
      const toks = words(q).filter((t) => t.length >= 2 || /\d/.test(t));
      if (!toks.length) { render([], q, []); return; }
      const groups = toks.map((t, i) => expand(t, i === toks.length - 1));
      const res = [];
      for (const d of index.docs) {
        let score = 0, ok = true;
        for (let i = 0; i < toks.length; i++) {
          let best = 0;
          for (const w of groups[i]) {
            const exact = w === toks[i];
            if (d.tl.includes(w)) best = Math.max(best, exact ? 10 : 6);
            else if (d.w.has(w)) best = Math.max(best, exact ? 3 : 1.5);
            else if (exact && d.xl.includes(w)) best = Math.max(best, 2);
          }
          if (!best) { ok = false; break; }
          score += best;
        }
        if (!ok) continue;
        if (d.tl.includes(norm(q.trim()))) score += 8;
        else if (d.xl.includes(norm(q.trim()))) score += 4;
        res.push({ d, score });
      }
      res.sort((a, b) => b.score - a.score || a.d.u - b.d.u);
      render(res.slice(0, 40), q, groups.flat());
    }
    function snippet(d, terms) {
      const x = d.x; const xl = d.xl;
      let pos = -1;
      for (const t of terms) { const p = xl.indexOf(t); if (p >= 0 && (pos < 0 || p < pos)) pos = p; }
      if (pos < 0) return esc(x.slice(0, 150)) + (x.length > 150 ? '…' : '');
      const start = Math.max(0, pos - 50);
      let s = (start ? '…' : '') + x.slice(start, start + 170) + (start + 170 < x.length ? '…' : '');
      s = esc(s);
      const re = new RegExp('(' + terms.filter((t) => t.length > 1).sort((a, b) => b.length - a.length).map((t) => t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|') + ')', 'gi');
      return s.replace(re, '<mark>$1</mark>');
    }
    function render(res, q, terms) {
      items = []; sel = -1;
      if (!q.trim()) { list.innerHTML = '<li class="sr-empty">Search every station in every unit. Try <b>Bellman</b>, <b>discount</b> or <b>recycling robot</b>.</li>'; return; }
      if (!res.length) { list.innerHTML = `<li class="sr-empty">Nothing matches “${esc(q)}”. Try a shorter word or a formula number like F18.</li>`; return; }
      const byUnit = new Map();
      for (const r of res) { if (!byUnit.has(r.d.u)) byUnit.set(r.d.u, []); byUnit.get(r.d.u).push(r); }
      let html = '';
      for (const [u, rs] of [...byUnit].sort((a, b) => b[1][0].score - a[1][0].score)) {
        const unit = index.units.find((x) => x.n === u);
        html += `<li class="sr-group" role="presentation"><span class="bullet" style="--line:${LINE[u]}">${u}</span>Unit ${u} · ${esc(unit.t)}</li>`;
        for (const { d } of rs) {
          const href = `${BASE}/unit-${u}/#${encodeURIComponent(d.a || d.s)}`;
          const where = unit.s[d.s] && unit.s[d.s] !== d.t ? unit.s[d.s] : '';
          html += `<li class="sr-item" role="presentation"><a role="option" href="${href}" style="--sr-line:${LINE[u]}" data-terms="${esc(terms.join(' '))}"><span class="sr-title">${esc(d.t)}</span>${where ? `<span class="sr-where">${esc(where)}</span>` : ''}<span class="sr-snip">${snippet(d, terms)}</span></a></li>`;
        }
      }
      list.innerHTML = html;
      items = $$('.sr-item a', list);
      move(0);
    }
    function move(i) {
      if (!items.length) return;
      if (sel >= 0) items[sel].setAttribute('aria-selected', 'false');
      sel = (i + items.length) % items.length;
      items[sel].setAttribute('aria-selected', 'true');
      items[sel].scrollIntoView({ block: 'nearest' });
    }
    function open() {
      if (!dlg) return;
      if (!dlg.open) dlg.showModal();
      input.select();
      load().then(() => { if (input.value) run(input.value); else render([], '', []); }).catch(() => { list.innerHTML = '<li class="sr-empty">Search needs one online visit first to download the index.</li>'; });
    }
    function close() { if (dlg && dlg.open) dlg.close(); }
    if (dlg) {
      input.addEventListener('input', () => { clearTimeout(timer); timer = setTimeout(() => index && run(input.value), 70); });
      input.addEventListener('keydown', (e) => {
        if (e.key === 'ArrowDown') { e.preventDefault(); move(sel + 1); }
        else if (e.key === 'ArrowUp') { e.preventDefault(); move(sel - 1); }
        else if (e.key === 'Enter' && items[sel]) { e.preventDefault(); items[sel].click(); }
      });
      list.addEventListener('click', (e) => {
        const a = e.target.closest('a'); if (!a) return;
        try { sessionStorage.setItem(NS + 'hit', a.dataset.terms || ''); } catch {}
        close();
      });
      dlg.addEventListener('click', (e) => { if (e.target === dlg) close(); });
      $('[data-action="close-search"]', dlg).addEventListener('click', close);
    }
    return { open, close };
  })();

  document.addEventListener('click', (e) => {
    const b = e.target.closest('[data-action]'); if (!b) return;
    const a = b.dataset.action;
    if (a === 'search') Search.open();
    else if (a === 'exam') { store.set(NS + 'exam', !EXAM); location.reload(); }
  });
  const EXAM = !!store.get(NS + 'exam', false);
  document.body.classList.toggle('exam-on', EXAM);
  $$('[data-action="exam"]').forEach((b) => { b.setAttribute('aria-pressed', String(EXAM)); b.title = EXAM ? 'Exam Mode is on: click to show every station' : 'Exam Mode: show only what to study for the exam'; });
  document.addEventListener('keydown', (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); Search.open(); }
    else if (e.key === '/' && !isTyping(e) && !e.ctrlKey && !e.metaKey) { e.preventDefault(); Search.open(); }
  });

  /* ---------------- checklists (same storage keys as the original guide) ---------------- */
  function bindChecklists(root, unitOf) {
    $$('.check input[data-k]', root).forEach((cb) => {
      const k = `${SUBJ}-u${unitOf(cb)}-${cb.dataset.k}`;
      try { cb.checked = localStorage.getItem(k) === '1'; } catch {}
      cb.addEventListener('change', () => { try { localStorage.setItem(k, cb.checked ? '1' : '0'); } catch {} });
    });
  }

  /* ---------------- scroll progress line ---------------- */
  function bindProgress() {
    const bar = $('#progress-bar'); if (!bar) return;
    let raf = 0;
    const update = () => {
      raf = 0;
      const h = document.documentElement.scrollHeight - innerHeight;
      bar.style.transform = `scaleX(${h > 0 ? Math.min(1, scrollY / h) : 1})`;
    };
    addEventListener('scroll', () => { if (!raf) raf = requestAnimationFrame(update); }, { passive: true });
    addEventListener('resize', update);
    return update;
  }

  /* ---------------- landing ---------------- */
  function initSubjects() {
    // Each subject row: one dot per unit, filled when every station of the unit is done.
    $$('.subject-row[data-subject]').forEach((row) => {
      const ns = row.dataset.subject + ':';
      let count = 0;
      $$('.st', row).forEach((st) => {
        const n = st.dataset.unit, c = store.get(`${ns}done:u${n}`, []).length;
        count += c;
        st.classList.toggle('done', c >= Number(st.dataset.total) || !!store.get(`${ns}cleared:u${n}`, false));
      });
      $('[data-done]', row).textContent = count;
      $('.route-fill', row).style.transform = `scaleX(${Math.min(1, count / Number(row.dataset.total))})`;
    });
  }

  function initHome() {
    // Countdown
    const cd = $('#countdown');
    if (cd) {
      const exam = new Date(cd.dataset.exam).getTime();
      const tick = () => {
        const ms = exam - Date.now();
        if (ms <= -6 * 3600e3) { cd.hidden = true; return; }
        cd.hidden = false;
        if (ms <= 0) { $('#cd-num').textContent = 'Today'; $('.cd-label', cd).textContent = 'Exam day. You have got this.'; return; }
        const d = Math.floor(ms / 864e5), h = Math.floor(ms / 36e5) % 24, m = Math.floor(ms / 6e4) % 60;
        $('#cd-num').innerHTML = (d ? `${d}<small>d</small>` : '') + `${h}<small>h</small>` + (d ? '' : `${String(m).padStart(2, '0')}<small>m</small>`);
        cd.classList.toggle('urgent', ms < 864e5);
      };
      tick(); setInterval(tick, 30e3);
    }
    // Progress on each line
    const last = store.get(NS + 'last', null);
    $$('.line-row[data-unit]').forEach((row) => {
      const n = row.dataset.unit;
      const done = new Set(store.get(`${NS}done:u${n}`, []));
      let count = 0;
      $$('.st', row).forEach((st) => {
        const ids = st.dataset.ids.split(' ');
        const c = ids.filter((id) => done.has(id)).length; count += c;
        st.classList.toggle('done', c === ids.length);
        if (last && String(last.u) === n && ids.includes(last.s)) st.classList.add('flag');
      });
      $('[data-done]', row).textContent = count;
      $('.route-fill', row).style.transform = `scaleX(${count / Number(row.dataset.total)})`;
      if (store.get(`${NS}cleared:u${n}`, false)) row.classList.add('cleared');
    });
    const storyRow = $('.line-row[data-story]');
    if (storyRow) {
      const read = new Set(store.get(NS + 'story:read', []));
      $$('.st', storyRow).forEach((st) => {
        const ids = st.dataset.ids.split(' ');
        st.classList.toggle('done', ids.every((id) => read.has(id)));
        if (last && last.u === 'story' && ids.includes(last.s)) st.classList.add('flag');
      });
      $('[data-done]', storyRow).textContent = read.size;
      $('.route-fill', storyRow).style.transform = `scaleX(${read.size / Number(storyRow.dataset.total)})`;
      if (read.size) $('.start-here', storyRow)?.remove();
    }
    if (last && last.u === 'story') {
      const r = $('#resume');
      r.href = `/story/#${encodeURIComponent(last.s)}`;
      r.style.setProperty('--line', '#16191f'); r.style.setProperty('--line-ink', '#16191f');
      $('#resume-text').textContent = `The whole story · ${last.title}`;
      r.hidden = false;
    } else if (last && $(`.line-row[data-unit="${last.u}"]`)) {
      const r = $('#resume');
      r.href = `${BASE}/unit-${last.u}/#${encodeURIComponent(last.s)}`;
      r.style.setProperty('--line', LINE[last.u]);
      r.style.setProperty('--line-ink', LINE[last.u]);
      $('#resume-text').textContent = `Unit ${last.u} · ${last.title}`;
      r.hidden = false;
    }
    // Quiz row: how far you have got
    const qz = store.get(NS + 'quiz', null), qRow = $('.tool-row[data-quiz]');
    if (qz && qRow && qz.st) {
      const all = Object.values(qz.st), seen = all.length, again = all.filter((x) => x.m).length;
      if (seen) $('.line-sub', qRow).textContent = seen + ' answered · ' + (again ? again + ' to revisit' : 'nothing to revisit');
    }
    // Install prompt
    let deferred;
    addEventListener('beforeinstallprompt', (e) => { e.preventDefault(); deferred = e; $('#install').hidden = false; });
    $('#install')?.addEventListener('click', async () => { if (!deferred) return; deferred.prompt(); await deferred.userChoice; deferred = null; $('#install').hidden = true; });
  }

  /* ---------------- revise page ---------------- */
  function initRevise() {
    bindChecklists(document, (cb) => cb.closest('[data-unit]')?.dataset.unit || 1);
    bindProgress()?.();
  }

  /* ---------------- the whole story ---------------- */
  function initStory() {
    const stops = $$('.sstop');
    const total = stops.length;
    const read = new Set(store.get(NS + 'story:read', []));
    const paint = () => {
      stops.forEach((s) => s.classList.toggle('read', read.has(s.id)));
      $('#story-count').textContent = read.size;
      $('#story-bar').style.transform = `scaleX(${read.size / total})`;
    };
    paint();
    // Resume: offer the saved place instead of jumping there without asking.
    const pos = store.get(NS + 'story:pos', null);
    const btn = $('#story-continue');
    if (pos && !location.hash && document.getElementById(pos) && pos !== stops[0].id) {
      const el = document.getElementById(pos);
      btn.href = '#' + pos; $('#story-continue-title').textContent = `stop ${el.dataset.k}: ${$('h3', el).lastChild.textContent}`;
      btn.hidden = false;
    }
    // A stop counts as read once it has been the one in the middle of the screen for a few seconds
    // and its end has come into view. Skimming past does not count.
    const seen = new Map();
    let current = null, since = 0;
    function tick() {
      const mid = innerHeight * 0.45;
      const now = performance.now();
      const at = stops.find((s) => { const r = s.getBoundingClientRect(); return r.top <= mid && r.bottom > mid; });
      if (at !== current) {
        if (current) seen.set(current.id, (seen.get(current.id) || 0) + (now - since));
        current = at; since = now;
        if (at) {
          store.set(NS + 'story:pos', at.id);
          store.set(NS + 'last', { u: 'story', s: at.id, title: $('h3', at).lastChild.textContent, t: Date.now() });
          if (!btn.hidden && at.id === pos) btn.hidden = true;
        }
      }
      for (const s of stops) {
        if (read.has(s.id)) continue;
        const r = s.getBoundingClientRect();
        const dwell = (seen.get(s.id) || 0) + (s === current ? now - since : 0);
        if (r.bottom <= innerHeight && dwell > 6000) { read.add(s.id); store.set(NS + 'story:read', [...read]); paint(); }
      }
    }
    let raf = 0;
    addEventListener('scroll', () => { cancelAnimationFrame(raf); raf = requestAnimationFrame(tick); }, { passive: true });
    setInterval(tick, 1000);
    tick();
  }

  /* ---------------- unit reader ---------------- */
  function initUnit() {
    const data = JSON.parse($('#unit-data').textContent);
    const U = data.num;
    const ALL = data.stops;
    const stops = EXAM ? ALL.filter((s) => s.ex) : ALL;
    const byId = new Map(ALL.map((s, i) => [s.id, { ...s, i }]));
    const vis = (s) => !EXAM || !!s.ex;
    const nextOf = (s) => ALL.slice(s.i + 1).find(vis);
    const prevOf = (s) => ALL.slice(0, s.i).reverse().find(vis);
    const startFrom = (id) => { const s = id && byId.get(id); if (!s) return stops[0].id; return vis(s) ? id : (nextOf(s) || stops[0]).id; };
    const DONE_KEY = `${NS}done:u${U}`;
    const done = new Set(store.get(DONE_KEY, []));
    const main = $('#main'), ns = $('#nextstop'), rail = $('#rail'), railList = $('#rail-list'), railTrack = $('#rail-track');
    let cur = null, shownAt = 0, nsVisible = false, doneTimer = 0;

    bindChecklists(document, () => U);
    const updateProgress = bindProgress();

    /* --- rail (hidden index) --- */
    function buildRail() {
      let html = '', part = null;
      const parents = new Map();
      for (const s of stops) { if (!parents.has(s.parent)) parents.set(s.parent, []); parents.get(s.parent).push(s.id); }
      for (const s of stops) {
        if (s.part !== part) { part = s.part; html += `<li class="rl-part">${esc(part)}</li>`; }
        if (s.sub && s.id === s.parent) {
          html += `<li class="rl-item" data-parent="${esc(s.id)}"><a href="#${esc(s.id)}"><span>${esc(s.title)}</span><span class="rl-min">${parents.get(s.parent).length} stops</span></a></li>`;
        }
        html += `<li class="rl-item${s.sub ? ' sub' : ''}" data-s="${esc(s.id)}"><a href="#${esc(s.id)}"><span>${esc(s.sub ? s.label : s.title)}</span><span class="rl-min">${s.v ? '<svg class="rl-vid" viewBox="0 0 20 20" aria-label="has video"><path d="M7 5.5v9l7.5-4.5z"/></svg>' : ''}${s.minutes} min</span></a></li>`;
      }
      railList.innerHTML = html;
      railTrack.innerHTML = stops.map((s, i) => `<i class="${s.sub && s.id !== s.parent ? 'sub' : ''}" style="top:${stops.length > 1 ? (i / (stops.length - 1)) * 100 : 50}%;--k:${i}" data-s="${esc(s.id)}"></i>`).join('');
      railList.addEventListener('click', (e) => { if (e.target.closest('a')) closeRail(); });
    }
    function paintRail() {
      const parentsDone = new Map();
      for (const s of stops) { const p = parentsDone.get(s.parent) ?? true; parentsDone.set(s.parent, p && done.has(s.id)); }
      $$('.rl-item[data-s]', railList).forEach((li) => { li.classList.toggle('done', done.has(li.dataset.s)); li.classList.toggle('here', li.dataset.s === cur); });
      $$('.rl-item[data-parent]', railList).forEach((li) => { li.classList.toggle('done', parentsDone.get(li.dataset.parent)); });
      $$('i', railTrack).forEach((d) => { d.classList.toggle('done', done.has(d.dataset.s)); d.classList.toggle('here', d.dataset.s === cur); });
      $('#rail-count').textContent = `${stops.filter((x) => done.has(x.id)).length} of ${stops.length} stations done${EXAM ? ' · Exam Mode' : ''}`;
    }
    let railPinned = false, railTimer = 0;
    const strip = $('#rail-strip'), mobileBtn = $('#mobile-index');
    rail.insertAdjacentHTML('beforeend', '<div class="rail-scrim"></div>');
    function openRail(pin) {
      clearTimeout(railTimer);
      if (pin) railPinned = true;
      if (rail.classList.contains('open')) return;
      rail.classList.add('open'); rail.classList.remove('peeking');
      strip.setAttribute('aria-expanded', 'true'); mobileBtn.setAttribute('aria-expanded', 'true');
      const here = $('.rl-item.here', railList);
      if (here) here.scrollIntoView({ block: 'center' });
    }
    function closeRail() {
      railPinned = false; clearTimeout(railTimer);
      rail.classList.remove('open');
      strip.setAttribute('aria-expanded', 'false'); mobileBtn.setAttribute('aria-expanded', 'false');
    }
    strip.addEventListener('click', () => (rail.classList.contains('open') && railPinned ? closeRail() : openRail(true)));
    mobileBtn.addEventListener('click', () => (rail.classList.contains('open') ? closeRail() : openRail(true)));
    $('.rail-scrim', rail).addEventListener('click', closeRail);
    if (fine) {
      strip.addEventListener('mouseenter', () => { clearTimeout(railTimer); railTimer = setTimeout(() => openRail(false), 90); });
      rail.addEventListener('mouseleave', () => { if (!railPinned) { clearTimeout(railTimer); railTimer = setTimeout(closeRail, 280); } });
      rail.addEventListener('mouseenter', () => { if (rail.classList.contains('open')) clearTimeout(railTimer); });
    }
    document.addEventListener('click', (e) => { if (rail.classList.contains('open') && !rail.contains(e.target) && e.target !== mobileBtn && !mobileBtn.contains(e.target)) closeRail(); });
    // Hint (first few visits) that the index lives on the left edge: the route lights up and names itself.
    const hints = Number(store.get(NS + 'railhint', 0)) || 0;
    if (hints < 3 && innerWidth > 900) {
      setTimeout(() => { if (!rail.classList.contains('open')) rail.classList.add('hint'); setTimeout(() => rail.classList.remove('hint'), 2600); }, 700);
      store.set(NS + 'railhint', hints + 1);
    }
    // Mobile: tuck the index pill while scrolling down.
    let lastY = scrollY;
    addEventListener('scroll', () => { const y = scrollY; if (Date.now() - shownAt > 700) { if (y > lastY + 4 && y > 200) mobileBtn.classList.add('tuck'); if (y < lastY - 4) mobileBtn.classList.remove('tuck'); } lastY = y; }, { passive: true });

    /* --- next stop panel --- */
    function renderNext(s) {
      const next = nextOf(s), prev = prevOf(s);
      const back = prev ? `<a class="btn btn-quiet" href="#${esc(prev.id)}">${ICON_PREV}<span>${esc(shortTitle(prev))}</span></a>` : '';
      if (next) {
        ns.innerHTML = `<div class="ns-track" aria-hidden="true"><span class="ns-dot here"></span><span class="ns-line"></span><span class="ns-dot next"></span></div>
<p class="ns-title"><span class="ns-k">Next stop:</span> ${esc(next.title)}</p>
${next.teaser ? `<p class="ns-teaser">${esc(next.teaser)}</p>` : '<div style="height:16px"></div>'}
<div class="ns-actions"><a class="btn btn-primary" href="#${esc(next.id)}" data-advance>Continue${ICON_NEXT}</a>${back}<span class="ns-time">${next.minutes} min read</span></div>`;
      } else {
        const left = stops.filter((x) => x.id !== s.id && !done.has(x.id));
        ns.innerHTML = `<div class="ns-track" aria-hidden="true"><span class="ns-dot here"></span><span class="ns-line"></span><span class="ns-dot next" style="border-radius:6px"></span></div>
<p class="ns-title"><span class="ns-k">End of the line:</span> Unit ${U} terminus</p>
<p class="ns-teaser">${left.length ? `${left.length} station${left.length > 1 ? 's are' : ' is'} still unvisited on this line. Finish them to clear the unit.` : 'Every station on this line is done. Clear the unit.'}</p>
<div class="ns-actions">${left.length ? `<a class="btn btn-primary" href="#${esc(left[0].id)}">Go to ${esc(shortTitle(left[0]))}${ICON_NEXT}</a>` : `<button class="btn btn-primary" type="button" data-finish>Clear Unit ${U}${ICON_NEXT}</button>`}${back}</div>`;
      }
      ns.classList.remove('seen');
    }
    const shortTitle = (s) => (s.title.length > 34 ? s.title.slice(0, 32).replace(/\s+\S*$/, '') + '…' : s.title);
    ns.addEventListener('click', (e) => {
      if (e.target.closest('[data-advance]')) markDone(cur);
      if (e.target.closest('[data-finish]')) { markDone(cur); maybeTerminus(true); }
    });
    const io = new IntersectionObserver((ents) => {
      for (const en of ents) {
        nsVisible = en.isIntersecting;
        if (en.isIntersecting) {
          ns.classList.add('seen');
          const wait = Math.max(0, 6000 - (Date.now() - shownAt));
          clearTimeout(doneTimer);
          doneTimer = setTimeout(() => { if (nsVisible) markDone(cur); }, wait);
        }
      }
    }, { threshold: 0.35 });
    io.observe(ns);

    function markDone(id) {
      if (!id || done.has(id)) return;
      done.add(id); store.set(DONE_KEY, [...done]);
      paintRail();
      if (cur === stops.at(-1).id) renderNext(byId.get(cur)), ns.classList.add('seen');
      maybeTerminus(false);
    }
    function maybeTerminus(force) {
      if (stops.some((x) => !done.has(x.id))) return;
      const CK = EXAM ? `${NS}cleared:exam:u${U}` : `${NS}cleared:u${U}`;
      if (!force && store.get(CK, false)) return;
      store.set(CK, true);
      showTerminus();
    }

    /* --- showing a station --- */
    function show(id, { anchor = null, initial = false } = {}) {
      const s = byId.get(id); if (!s) return;
      const changed = id !== cur;
      if (changed) {
        const art = $(`#stop-${CSS.escape(id)}`);
        $$('article.stop', main).forEach((a) => { a.hidden = a !== art; });
        if (!initial && !reduced) { art.classList.remove('entering'); void art.offsetWidth; art.classList.add('entering'); }
        cur = id; shownAt = Date.now(); clearTimeout(doneTimer); mobileBtn.classList.remove('tuck');
        renderNext(s); paintRail();
        const vi = stops.findIndex((x) => x.id === id);
        $('#tb-meta').innerHTML = vi < 0
          ? `Outside Exam Mode · ${s.minutes} min`
          : `<span class="tb-long">Station </span>${vi + 1}<span class="tb-long"> of </span><span class="tb-short">/</span>${stops.length}${EXAM ? '<span class="tb-long"> in Exam Mode</span>' : ''} · ${s.minutes} min`;
        $('#mobile-index-label').textContent = `${vi < 0 ? 'Extra' : `${vi + 1}/${stops.length}`} · ${s.sub ? s.label : s.title}`;
        const note = $('#exam-note');
        if (note) note.innerHTML = vi < 0
          ? '<b>Outside Exam Mode.</b> You opened a station that Exam Mode skips. Continue takes you to the next Exam Mode station. <button type="button" data-action="exam">Show every station</button>'
          : `<b>Exam Mode is on.</b> Showing ${stops.length} of ${ALL.length} stations: the concepts, worked numericals, quick revision and the exam forecast. <button type="button" data-action="exam">Turn off</button>`;
        document.title = `${s.title} · Unit ${U} · RL`;
        store.set(`${NS}pos:u${U}`, id);
        store.set(NS + 'last', { u: U, s: id, title: s.title, t: Date.now() });
      }
      if (anchor) {
        const el = document.getElementById(anchor);
        if (el) requestAnimationFrame(() => el.scrollIntoView({ block: 'start', behavior: initial || reduced ? 'auto' : 'smooth' }));
      } else if (changed) window.scrollTo(0, 0);
      highlightHits(id);
      updateProgress && requestAnimationFrame(updateProgress);
    }
    function resolve(hash) {
      const h = decodeURIComponent(hash.replace(/^#/, ''));
      if (!h) return { id: startFrom(store.get(`${NS}pos:u${U}`, null)) };
      if (h === 'deck') return { id: cur || store.get(`${NS}pos:u${U}`, null) || stops[0].id, deck: true };
      if (byId.has(h)) return { id: h };
      const el = document.getElementById(h);
      const art = el && el.closest('.stop');
      if (art) return { id: art.dataset.stop, anchor: h };
      return { id: stops[0].id };
    }
    function route(initial = false) {
      const r = resolve(location.hash);
      if (!byId.has(r.id)) r.id = stops[0].id;
      show(r.id, { anchor: r.anchor, initial });
      if (r.deck) Deck.open(); else if (Deck.isOpen()) Deck.close(true);
      Peek.hide();
    }
    addEventListener('hashchange', () => route(false));

    /* --- search hit highlight --- */
    function highlightHits(id) {
      let terms = '';
      try { terms = sessionStorage.getItem(NS + 'hit') || ''; sessionStorage.removeItem(NS + 'hit'); } catch {}
      if (!terms || !window.CSS || !CSS.highlights || typeof Highlight === 'undefined') return;
      const list = terms.split(' ').filter((t) => t.length > 1);
      const art = $(`#stop-${CSS.escape(id)}`);
      const ranges = [];
      const walker = document.createTreeWalker(art, NodeFilter.SHOW_TEXT, { acceptNode: (n) => (n.parentElement.closest('.katex, svg') ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT) });
      const re = new RegExp(list.map((t) => t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|'), 'gi');
      let n;
      while ((n = walker.nextNode())) {
        for (const m of n.data.matchAll(re)) { const r = new Range(); r.setStart(n, m.index); r.setEnd(n, m.index + m[0].length); ranges.push(r); }
      }
      if (!ranges.length) return;
      CSS.highlights.set('search-hit', new Highlight(...ranges));
      if (!location.hash.match(/^#(F|N|p2|as-|pyq)/)) {
        const top = ranges[0].getBoundingClientRect().top + scrollY - 120;
        requestAnimationFrame(() => window.scrollTo({ top, behavior: reduced ? 'auto' : 'smooth' }));
      }
      setTimeout(() => CSS.highlights.delete('search-hit'), 9000);
    }

    /* --- formula / numerical peek --- */
    /* --- diagram viewer: tap any diagram to see it full size --- */
    (() => {
      let dlg = null, lastFocus = null;
      function open(fig) {
        const src = fig.querySelector(':scope > svg'); if (!src) return;
        if (!dlg) {
          dlg = document.createElement('dialog'); dlg.className = 'figview'; dlg.setAttribute('aria-label', 'Diagram');
          dlg.innerHTML = '<div class="fv-head"><p class="fv-cap"></p><button class="icon-btn" type="button" data-fv="close" aria-label="Close diagram"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M5 5l10 10M15 5 5 15"/></svg></button></div><div class="fv-stage"></div><p class="fv-hint" hidden>Turn your phone sideways to see the whole diagram, or drag to move around it.</p>';
          document.body.append(dlg);
          dlg.addEventListener('click', (e) => { if (e.target.closest('[data-fv="close"]')) close(); });
          dlg.addEventListener('close', () => { document.documentElement.style.overflow = ''; lastFocus && lastFocus.focus(); });
          addEventListener('resize', () => { if (dlg.open) size(); });
        }
        const svg = src.cloneNode(true);
        // The copy needs its own ids, or its arrowheads point back at the original.
        const ids = [...svg.querySelectorAll('[id]')].map((e) => e.id);
        svg.querySelectorAll('[id]').forEach((e) => { e.id = 'fv-' + e.id; });
        svg.querySelectorAll('*').forEach((e) => { for (const a of [...e.attributes]) { if (!a.value.includes('#')) continue; let v = a.value; for (const id of ids) v = v.split('url(#' + id + ')').join('url(#fv-' + id + ')').replace(new RegExp('^#' + id + '$'), '#fv-' + id); if (v !== a.value) e.setAttribute(a.name, v); } });
        svg.removeAttribute('style'); svg.removeAttribute('class');
        $('.fv-stage', dlg).replaceChildren(svg);
        const cap = fig.querySelector('figcaption'); $('.fv-cap', dlg).innerHTML = cap ? cap.innerHTML : '';
        dlg.dataset.vbw = parseFloat(getComputedStyle(fig).getPropertyValue('--vbw')) || 640;
        dlg.dataset.vbh = parseFloat(getComputedStyle(fig).getPropertyValue('--vbh')) || 300;
        lastFocus = document.activeElement;
        document.documentElement.style.overflow = 'hidden';
        dlg.showModal(); size();
        $('[data-fv="close"]', dlg).focus();
      }
      function size() {
        const vbw = +dlg.dataset.vbw, vbh = +dlg.dataset.vbh;
        const stage = $('.fv-stage', dlg); const pad = 48;
        const fitW = Math.min(stage.clientWidth - pad, (stage.clientHeight - pad) * vbw / vbh);
        // Never smaller than the drawing itself (a phone pans instead of squinting); never more than 2.2× up.
        const w = Math.round(Math.min(Math.max(fitW, vbw), vbw * 2.2));
        stage.style.setProperty('--fv-w', w + 'px');
        stage.style.justifyItems = w > stage.clientWidth - pad ? 'start' : 'center';
        $('.fv-hint', dlg).hidden = !(vbw > stage.clientWidth - pad && innerHeight > innerWidth);
      }
      function close() { dlg && dlg.open && dlg.close(); }
      main.addEventListener('click', (e) => {
        const z = e.target.closest('.fig-zoom'); const s = !z && e.target.closest('.fig > svg');
        if (!z && !s) return;
        if (s && e.target.closest('.ref')) return;
        e.preventDefault(); open((z || s).closest('.fig'));
      });
    })();

    const Peek = (() => {
      const box = $('#peek'); let openFor = null, hideT = 0, showT = 0;
      function wrapRefs(root) {
        const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
          acceptNode: (n) => (/\b[FN]\d{1,2}\b/.test(n.data) && !n.parentElement.closest('.katex, .pill, h1, h2, h3, h4, a, button, svg, .tag, .meta, script, style, th') ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT),
        });
        const nodes = []; let n; while ((n = walker.nextNode())) nodes.push(n);
        for (const node of nodes) {
          const own = node.parentElement.closest('.card')?.id;
          const frag = document.createDocumentFragment(); let last = 0; let any = false;
          node.data.replace(/\b([FN])(\d{1,2})\b/g, (m, a, b, off) => {
            const target = document.getElementById(m);
            if (!target || !target.classList.contains('card') || m === own) return m;
            frag.append(node.data.slice(last, off));
            const btn = document.createElement('button');
            btn.type = 'button'; btn.className = 'ref'; btn.dataset.ref = m; btn.textContent = m;
            btn.setAttribute('aria-expanded', 'false'); btn.setAttribute('aria-controls', 'peek');
            btn.setAttribute('aria-label', `${m}: show ${a === 'F' ? 'formula' : 'numerical'}`);
            frag.append(btn); last = off + m.length; any = true; return m;
          });
          if (any) { frag.append(node.data.slice(last)); node.replaceWith(frag); }
        }
      }
      function content(ref) {
        const card = document.getElementById(ref);
        const head = card.querySelector('h3, h4');
        const title = head ? head.cloneNode(true) : document.createElement('span');
        title.querySelectorAll('.pill, .src').forEach((x) => x.remove());
        const body = document.createElement('div'); body.className = 'peek-body reader';
        if (ref[0] === 'F') {
          for (const el of card.children) { if (el !== head) body.append(el.cloneNode(true)); }
        } else {
          const q = card.querySelector('.q'), fin = card.querySelector('.final');
          if (q) body.append(q.cloneNode(true));
          if (fin) { const h = document.createElement('p'); h.className = 'small'; h.textContent = 'Final answer'; body.append(h, fin.cloneNode(true)); }
        }
        body.querySelectorAll('[id]').forEach((x) => x.removeAttribute('id'));
        body.querySelectorAll('.q').forEach((x) => (x.style.marginTop = '0'));
        return `<div class="peek-head"><span class="peek-grip" aria-hidden="true"></span><span class="pill">${esc(ref)}</span><b>${esc(title.textContent.trim())}</b><a class="peek-open" href="#${esc(ref)}">Open</a><button class="icon-btn peek-x" type="button" aria-label="Close preview"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M5 5l10 10M15 5 5 15"/></svg></button></div>${body.outerHTML}`;
      }
      const sheet = () => innerWidth < 640;
      function cue() { box.classList.toggle('more', box.scrollHeight - box.scrollTop - box.clientHeight > 8); }
      box.addEventListener('scroll', cue, { passive: true });
      function place(btn) {
        const r = btn.getBoundingClientRect();
        if (sheet()) {
          box.classList.add('sheet');
          Object.assign(box.style, { left: '8px', right: '8px', top: 'auto', bottom: '0', width: 'auto', maxHeight: '' });
          box.style.setProperty('--origin', '50% 100%'); cue(); return;
        }
        box.classList.remove('sheet');
        box.style.right = 'auto'; box.style.bottom = 'auto'; box.style.width = '';
        const gap = 10, edge = 12, topbar = 64;
        const below = innerHeight - r.bottom - gap - edge, above = r.top - gap - topbar;
        const goBelow = below >= 260 || below >= above;
        box.style.maxHeight = Math.max(160, Math.min(520, goBelow ? below : above)) + 'px';
        const w = box.offsetWidth, h = box.offsetHeight;
        const left = Math.min(Math.max(edge, r.left + r.width / 2 - w / 2), innerWidth - w - edge);
        const top = goBelow ? r.bottom + gap : r.top - gap - h;
        box.style.left = left + 'px'; box.style.top = top + 'px';
        box.style.setProperty('--origin', `${r.left + r.width / 2 - left}px ${goBelow ? '0' : '100%'}`);
        cue();
      }
      // Re-place once maths and fonts inside the preview have settled.
      const ro = 'ResizeObserver' in window ? new ResizeObserver(() => { if (openFor && !box.hidden) place(openFor); }) : null;
      ro && ro.observe(box);
      function show(btn) {
        clearTimeout(hideT);
        const ref = btn.dataset.ref;
        if (openFor === btn && !box.hidden) return;
        if (openFor) openFor.setAttribute('aria-expanded', 'false');
        box.innerHTML = content(ref);
        box.setAttribute('aria-label', `${ref} preview`);
        box.hidden = false; box.classList.remove('show'); box.scrollTop = 0;
        // On phones the sheet takes the lower half: keep the tapped chip visible above it.
        if (sheet()) { const r = btn.getBoundingClientRect(); const want = innerHeight * 0.28; if (Math.abs(r.top - want) > 40) window.scrollBy({ top: r.top - want, behavior: reduced ? 'auto' : 'smooth' }); }
        place(btn);
        requestAnimationFrame(() => { place(btn); box.classList.add('show'); });
        openFor = btn; btn.setAttribute('aria-expanded', 'true');
      }
      function hide(returnFocus) {
        clearTimeout(showT); clearTimeout(hideT);
        if (box.hidden) return;
        box.classList.remove('show');
        const b = openFor; openFor = null;
        if (b) { b.setAttribute('aria-expanded', 'false'); if (returnFocus) b.focus(); }
        setTimeout(() => { if (!openFor) box.hidden = true; }, reduced ? 0 : 160);
      }
      main.addEventListener('click', (e) => {
        const b = e.target.closest('.ref'); if (!b) return;
        e.preventDefault();
        if (openFor === b && !box.hidden) hide(); else show(b);
      });
      box.addEventListener('click', (e) => {
        const b = e.target.closest('.ref'); if (b) { e.preventDefault(); show(b); return; }
        if (e.target.closest('.peek-open')) hide();
        if (e.target.closest('.peek-x')) hide(true);
      });
      // Swipe the sheet down to dismiss it.
      let sy = null;
      box.addEventListener('touchstart', (e) => { if (sheet() && e.target.closest('.peek-head')) sy = e.touches[0].clientY; }, { passive: true });
      box.addEventListener('touchmove', (e) => { if (sy == null) return; const dy = Math.max(0, e.touches[0].clientY - sy); box.style.transform = `translateY(${dy}px)`; }, { passive: true });
      box.addEventListener('touchend', (e) => { if (sy == null) return; const dy = e.changedTouches[0].clientY - sy; sy = null; box.style.transform = ''; if (dy > 70) hide(); });
      if (fine) {
        main.addEventListener('mouseover', (e) => { const b = e.target.closest('.ref'); if (!b) return; clearTimeout(hideT); clearTimeout(showT); showT = setTimeout(() => show(b), 220); });
        main.addEventListener('mouseout', (e) => { const b = e.target.closest('.ref'); if (!b) return; clearTimeout(showT); hideT = setTimeout(() => hide(), 260); });
        box.addEventListener('mouseenter', () => clearTimeout(hideT));
        box.addEventListener('mouseleave', () => { hideT = setTimeout(() => hide(), 260); });
      }
      document.addEventListener('click', (e) => { if (!box.hidden && !box.contains(e.target) && !e.target.closest('.ref')) hide(); });
      document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !box.hidden) hide(true); });
      addEventListener('scroll', () => { if (!box.hidden && !sheet() && openFor) { const r = openFor.getBoundingClientRect(); if (r.bottom < 0 || r.top > innerHeight) hide(); else place(openFor); } }, { passive: true });
      return { wrapRefs, hide };
    })();

    /* --- formula flashcards --- */
    const Deck = (() => {
      const el = $('#deck'); const cards = data.cards;
      let queue = [], pos = 0, known = 0, flipped = false, lastFocus = null;
      const shuffle = (a) => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
      function reset(mix) { queue = cards.map((_, i) => i); if (mix) shuffle(queue); pos = 0; known = 0; flipped = false; }
      function frame(inner) {
        return `<button class="icon-btn deck-close" type="button" data-deck="close" aria-label="Close flashcards"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M5 5l10 10M15 5 5 15"/></svg></button>
<div class="deck-top"><span class="bullet">${U}</span><b>Unit ${U} formulas</b><span class="deck-count">${known} of ${cards.length} known</span></div>
<div class="deck-bar"><span style="transform:scaleX(${cards.length ? known / cards.length : 0})"></span></div>${inner}`;
      }
      function render(anim) {
        if (!cards.length) { el.innerHTML = frame('<div class="deck-stage"><div class="face deck-done"><h3>No formula cards in this unit</h3></div></div>'); return; }
        if (!queue.length) {
          el.innerHTML = frame(`<div class="deck-stage"><div class="face deck-done"><h3>All ${cards.length} formulas known</h3><p>Shuffle and go again, or carry on reading.</p><div class="btns"><button class="btn btn-know" type="button" data-deck="restart">Shuffle and restart</button><button class="btn btn-again" type="button" data-deck="close">Back to reading</button></div></div></div>`);
          $('[data-deck="restart"]', el).focus();
          return;
        }
        const c = cards[queue[pos]];
        el.innerHTML = frame(`<div class="deck-stage" id="deck-stage">
  <button class="flash${flipped ? ' flipped' : ''}${anim ? ' in' : ''}" type="button" data-deck="flip" aria-label="${esc(c.no)} ${esc(c.name)}. ${flipped ? 'Showing formula' : 'Press to show the formula'}">
    <span class="face face-front" aria-hidden="${flipped}"><span class="pill">${esc(c.no)}</span><h3>${esc(c.name)}</h3><span class="face-hint"><svg viewBox="0 0 20 20"><path d="M4 8a6 6 0 0 1 11-2M16 12a6 6 0 0 1-11 2"/><path d="M15 2v4h-4M5 18v-4h4"/></svg>Recall it, then tap to flip</span></span>
    <span class="face face-back" aria-hidden="${!flipped}"><span class="fb-name"><span class="pill">${esc(c.no)}</span>${esc(c.name)}</span><span class="fb-formula">${c.formula}</span><span class="fb-more" hidden>Swipe the formula sideways to see the rest →</span>${c.shortcut ? `<p class="fb-short"><b>Shortcut</b> ${c.shortcut}</p>` : ''}</span>
  </button>
</div>
<div class="deck-actions">
  <button class="icon-btn" type="button" data-deck="prev" aria-label="Previous card"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M12 4 6 10l6 6"/></svg></button>
  <button class="btn btn-again" type="button" data-deck="again">Again</button>
  <button class="btn btn-know" type="button" data-deck="know">Got it</button>
  <button class="icon-btn" type="button" data-deck="next" aria-label="Next card"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M8 4l6 6-6 6"/></svg></button>
</div>
<p class="deck-keys"><kbd>Space</kbd> flip <kbd>←</kbd><kbd>→</kbd> browse <kbd>G</kbd> got it <kbd>A</kbd> again · ${queue.length} left</p>`);
        bindSwipe();
        fitFormula();
      }
      function fitFormula() {
        const box = $('.fb-formula', el); if (!box) return;
        const base = innerWidth < 640 ? 22 : 28, floor = Math.round(base * 0.6);
        let size = base; box.style.fontSize = size + 'px';
        while (box.scrollWidth > box.clientWidth + 1 && size > floor) { size -= 1; box.style.fontSize = size + 'px'; }
        const over = box.scrollWidth > box.clientWidth + 1;
        box.classList.toggle('scrolls', over);
        const more = $('.fb-more', el); if (more) more.hidden = !over;
      }
      function leave(dir, then) {
        const f = $('.flash', el);
        if (!f || reduced) { then(); render(false); return; }
        f.classList.add(dir === 'left' ? 'out-left' : 'out-right');
        setTimeout(() => { then(); render(true); $('.flash', el)?.focus({ preventScroll: true }); }, 200);
      }
      function act(a) {
        if (a === 'flip') { flipped = !flipped; requestAnimationFrame(fitFormula); const f = $('.flash', el); if (f) { f.classList.remove('in'); f.classList.toggle('flipped', flipped); f.setAttribute('aria-label', `${f.getAttribute('aria-label').split('.')[0]}. ${flipped ? 'Showing formula' : 'Press to show the formula'}`); $('.face-front', f).setAttribute('aria-hidden', flipped); $('.face-back', f).setAttribute('aria-hidden', !flipped); } }
        else if (a === 'next') leave('left', () => { pos = (pos + 1) % queue.length; flipped = false; });
        else if (a === 'prev') leave('right', () => { pos = (pos - 1 + queue.length) % queue.length; flipped = false; });
        else if (a === 'know') leave('right', () => { queue.splice(pos, 1); known++; if (pos >= queue.length) pos = 0; flipped = false; });
        else if (a === 'again') leave('left', () => { const [c] = queue.splice(pos, 1); queue.push(c); if (pos >= queue.length) pos = 0; flipped = false; });
        else if (a === 'restart') { reset(true); render(true); $('.flash', el)?.focus(); }
        else if (a === 'close') close();
      }
      function bindSwipe() {
        const stage = $('#deck-stage', el); if (!stage) return;
        let x0 = null, y0 = 0;
        stage.addEventListener('pointerdown', (e) => { if (e.pointerType !== 'mouse' && !e.target.closest('.fb-formula.scrolls')) { x0 = e.clientX; y0 = e.clientY; } });
        stage.addEventListener('pointerup', (e) => {
          if (x0 == null) return; const dx = e.clientX - x0, dy = e.clientY - y0; x0 = null;
          if (Math.abs(dx) > 60 && Math.abs(dx) > Math.abs(dy) * 1.4) { e.preventDefault(); act(dx < 0 ? 'next' : 'prev'); stage.dataset.swiped = '1'; setTimeout(() => delete stage.dataset.swiped, 50); }
        });
      }
      el.addEventListener('click', (e) => {
        const b = e.target.closest('[data-deck]'); if (!b) { if (e.target === el) close(); return; }
        if (b.dataset.deck === 'flip' && $('#deck-stage', el)?.dataset.swiped) return;
        act(b.dataset.deck);
      });
      document.addEventListener('keydown', (e) => {
        if (el.hidden || $('#search').open) return;
        if (e.key === 'Escape') { e.preventDefault(); close(); }
        else if (e.key === ' ' || e.key === 'Enter') { if (e.target.closest('[data-deck]:not([data-deck="flip"])')) return; e.preventDefault(); act('flip'); }
        else if (e.key === 'ArrowRight') act('next');
        else if (e.key === 'ArrowLeft') act('prev');
        else if (e.key.toLowerCase() === 'g') act('know');
        else if (e.key.toLowerCase() === 'a') act('again');
        else if (e.key === 'Tab') { const f = $$('button', el).filter((b) => !b.disabled); const i = f.indexOf(document.activeElement); if (e.shiftKey && i <= 0) { e.preventDefault(); f.at(-1).focus(); } else if (!e.shiftKey && i === f.length - 1) { e.preventDefault(); f[0].focus(); } }
      });
      function open() {
        if (!el.hidden) return;
        lastFocus = document.activeElement;
        if (!queue.length || known >= cards.length) reset(false);
        el.hidden = false; render(true);
        document.documentElement.style.overflow = 'hidden';
        requestAnimationFrame(() => el.classList.add('show'));
        ($('.flash', el) || $('[data-deck]', el))?.focus({ preventScroll: true });
        if (location.hash !== '#deck') history.pushState(null, '', '#deck');
      }
      function close(fromRoute) {
        if (el.hidden) return;
        el.classList.remove('show');
        document.documentElement.style.overflow = '';
        setTimeout(() => (el.hidden = true), reduced ? 0 : 200);
        if (!fromRoute && location.hash === '#deck') history.replaceState(null, '', '#' + cur);
        lastFocus?.focus?.({ preventScroll: true });
      }
      return { open, close, isOpen: () => !el.hidden };
    })();

    /* --- terminus: unit cleared --- */
    function showTerminus() {
      const t = $('#terminus'); const st = data.stats;
      t.innerHTML = `<canvas aria-hidden="true"></canvas><div class="ticket" tabindex="-1">
  <div class="ticket-top"><h2><span class="bullet">${U}</span>Unit ${U} cleared</h2><p>${esc(data.title)}</p><span class="punch" aria-hidden="true">All<br>stations</span></div>
  <div class="ticket-tear" aria-hidden="true"></div>
  <div class="ticket-body">
    <p class="ticket-line">All ${st.stations} stations on Line ${U} are behind you: ${st.formulas} formulas, ${st.numericals} solved numericals and ${st.pyqs} past-paper answers.</p>
    <div class="btns"><a class="btn btn-primary" href="${HOME}">All lines${ICON_NEXT}</a><button class="btn btn-quiet" type="button" data-t="deck">Test the formulas</button><button class="btn btn-quiet" type="button" data-t="close">Stay here</button></div>
  </div></div>`;
      t.hidden = false;
      requestAnimationFrame(() => { t.classList.add('show'); $('.ticket', t).focus(); });
      if (!reduced) confetti($('canvas', t));
      const close = () => { t.classList.remove('show'); setTimeout(() => { t.hidden = true; t.innerHTML = ''; }, 300); };
      t.onclick = (e) => { const b = e.target.closest('[data-t]'); if (b?.dataset.t === 'deck') { close(); Deck.open(); } else if (b?.dataset.t === 'close' || e.target === t) close(); };
      t.onkeydown = (e) => { if (e.key === 'Escape') close(); };
    }
    function confetti(cv) {
      const ctx = cv.getContext('2d'); const dpr = Math.min(2, devicePixelRatio || 1);
      cv.width = innerWidth * dpr; cv.height = innerHeight * dpr; ctx.scale(dpr, dpr);
      const cols = Object.values(LINE);
      const ps = Array.from({ length: 90 }, (_, i) => ({
        x: innerWidth / 2 + (Math.random() - .5) * 120, y: innerHeight * .42,
        vx: (Math.random() - .5) * 13, vy: -Math.random() * 13 - 5, r: Math.random() * 6.28, vr: (Math.random() - .5) * .3,
        w: 4 + Math.random() * 5, h: 9 + Math.random() * 8, c: cols[i % cols.length],
      }));
      const t0 = performance.now();
      (function frame(now) {
        const k = (now - t0) / 1600; if (k > 1) { ctx.clearRect(0, 0, innerWidth, innerHeight); return; }
        ctx.clearRect(0, 0, innerWidth, innerHeight);
        for (const p of ps) {
          p.vy += .42; p.vx *= .985; p.x += p.vx; p.y += p.vy; p.r += p.vr;
          ctx.save(); ctx.globalAlpha = 1 - Math.max(0, k - .6) / .4; ctx.translate(p.x, p.y); ctx.rotate(p.r); ctx.fillStyle = p.c; ctx.fillRect(-p.w / 2, -p.h / 2, p.w, p.h * Math.abs(Math.cos(p.r * 1.7))); ctx.restore();
        }
        requestAnimationFrame(frame);
      })(t0);
    }

    /* --- copy link, deck, keyboard --- */
    document.addEventListener('click', async (e) => {
      const b = e.target.closest('[data-action]'); if (!b) return;
      if (b.dataset.action === 'copy') {
        const url = `${location.origin}${location.pathname}#${encodeURIComponent(cur)}`;
        try { await navigator.clipboard.writeText(url); }
        catch { const ta = document.createElement('textarea'); ta.value = url; document.body.append(ta); ta.select(); document.execCommand('copy'); ta.remove(); }
        toast(`Link to “${byId.get(cur).title}” copied`);
      } else if (b.dataset.action === 'deck') Deck.open();
    });
    document.addEventListener('keydown', (e) => {
      if (e.defaultPrevented || isTyping(e) || e.ctrlKey || e.metaKey || e.altKey) return;
      if (!$('#deck').hidden || !$('#terminus').hidden || $('#search').open) return;
      const s = byId.get(cur);
      if (e.key === 'ArrowRight' && nextOf(s)) { markDone(cur); location.hash = nextOf(s).id; }
      else if (e.key === 'ArrowLeft' && prevOf(s)) location.hash = prevOf(s).id;
      else if (e.key === 'Escape' && rail.classList.contains('open')) closeRail();
    });

    if ('scrollRestoration' in history) history.scrollRestoration = 'manual';
    for (const s of ALL) { const h = document.getElementById(s.id); if (h && /^H[12]$/.test(h.tagName)) { h.dataset.stationId = s.id; h.removeAttribute('id'); } }
    if (EXAM) main.insertAdjacentHTML('afterbegin', '<div class="exam-note" id="exam-note" role="status"></div>');
    buildRail();
    Peek.wrapRefs(main);
    route(true);
    // The browser's own jump to #id on load would skip past the station's opening; undo it.
    addEventListener('load', () => { if (!resolve(location.hash).anchor) window.scrollTo(0, 0); lastY = scrollY; });
    if (location.hash !== '#deck' && location.hash.replace('#', '') !== cur && !document.getElementById(decodeURIComponent(location.hash.slice(1)))) history.replaceState(null, '', '#' + cur);
  }

  /* ---------------- video player: docked, keeps playing while you read ---------------- */
  function initVideos() {
    let vp = null, playing = null;
    const fmt = (t) => `${Math.floor(t / 60)}:${String(t % 60).padStart(2, '0')}`;
    function build() {
      vp = document.createElement('aside');
      vp.className = 'vplayer'; vp.hidden = true; vp.setAttribute('aria-label', 'Video player');
      vp.innerHTML = `<div class="vp-head"><div class="vp-info"><b class="vp-title"></b><span class="vp-by"></span></div>
<button class="icon-btn vp-size" type="button" aria-label="Make the player bigger"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M12 3h5v5M8 17H3v-5M17 3l-6 6M3 17l6-6"/></svg></button>
<button class="icon-btn vp-min" type="button" aria-label="Hide the video, keep the sound"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M5 10h10"/></svg></button>
<a class="icon-btn vp-yt" target="_blank" rel="noopener" aria-label="Open on YouTube"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M11 4h5v5M16 4l-7 7M14 12v4H4V6h4"/></svg></a>
<button class="icon-btn vp-close" type="button" aria-label="Close video"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M5 5l10 10M15 5 5 15"/></svg></button></div>
<div class="vp-frame"></div>`;
      document.body.append(vp);
      $('.vp-close', vp).addEventListener('click', close);
      $('.vp-size', vp).addEventListener('click', () => { const big = vp.classList.toggle('big'); vp.classList.remove('min'); $('.vp-size', vp).setAttribute('aria-label', big ? 'Make the player smaller' : 'Make the player bigger'); });
      $('.vp-min', vp).addEventListener('click', () => { const m = vp.classList.toggle('min'); $('.vp-min', vp).setAttribute('aria-label', m ? 'Show the video' : 'Hide the video, keep the sound'); });
      vp.addEventListener('keydown', (e) => { if (e.key === 'Escape') { e.stopPropagation(); close(); } });
    }
    function mark() { $$('.vchip').forEach((c) => c.classList.toggle('playing', !!playing && c.dataset.yt === playing.id && c.dataset.t === playing.t)); }
    function open(chip) {
      if (!navigator.onLine) { toast('Videos need an internet connection. The notes still work offline.'); return; }
      if (!vp) build();
      const id = chip.dataset.yt, t = chip.dataset.t || '0';
      if (playing && playing.id === id && playing.t === t && !vp.hidden) { vp.classList.remove('min'); return; }
      playing = { id, t };
      $('.vp-title', vp).textContent = chip.dataset.title;
      $('.vp-by', vp).textContent = chip.dataset.by + (+t ? ` · from ${fmt(+t)}` : '');
      $('.vp-yt', vp).href = `https://www.youtube.com/watch?v=${id}${+t ? '&t=' + t + 's' : ''}`;
      $('.vp-frame', vp).innerHTML = `<iframe src="https://www.youtube-nocookie.com/embed/${id}?autoplay=1&rel=0&playsinline=1&modestbranding=1${+t ? '&start=' + t : ''}" title="${esc(chip.dataset.title)}" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe>`;
      vp.classList.remove('min');
      if (vp.hidden) { vp.hidden = false; document.body.classList.add('vp-open'); requestAnimationFrame(() => vp.classList.add('show')); }
      mark();
    }
    function close() {
      if (!vp || vp.hidden) return;
      vp.classList.remove('show'); document.body.classList.remove('vp-open');
      const last = playing; playing = null; mark();
      setTimeout(() => { if (!playing) { vp.hidden = true; $('.vp-frame', vp).innerHTML = ''; } }, reduced ? 0 : 200);
      const chip = last && $(`.vchip[data-yt="${last.id}"][data-t="${last.t}"]`); chip && chip.offsetParent && chip.focus({ preventScroll: true });
    }
    document.addEventListener('click', (e) => { const c = e.target.closest('.vchip'); if (c) { e.preventDefault(); open(c); } });
    const offline = () => $$('.vchip').forEach((c) => c.classList.toggle('offline', !navigator.onLine));
    addEventListener('online', offline); addEventListener('offline', offline); offline();
  }


  /* ---------------- quiz ---------------- */
  function initQuiz() {
    const card = $('#qz-card'), form = $('#qz-setup'), scoreEl = $('#qz-score'), keysEl = $('#qz-keys');
    const KEY = NS + 'quiz';
    const db = store.get(KEY, { turn: 0, st: {}, opts: null });
    const save = () => store.set(KEY, db);
    const sess = (() => { try { return JSON.parse(sessionStorage.getItem(NS + 'quiz:sess')) || {}; } catch { return {}; } })();
    sess.right ??= 0; sess.missed ??= 0;
    const saveSess = () => { try { sessionStorage.setItem(NS + 'quiz:sess', JSON.stringify(sess)); } catch {} };
    let items = [], byK = new Map(), cur = null, phase = 'ask', hintOpen = false;

    if (db.opts) {
      $$('input[name="unit"]', form).forEach((i) => { i.checked = db.opts.units.includes(+i.value); });
      $$('input[name="type"]', form).forEach((i) => { i.checked = db.opts.types.includes(i.value); });
    }
    const opts = () => ({ units: $$('input[name="unit"]:checked', form).map((i) => +i.value), types: $$('input[name="type"]:checked', form).map((i) => i.value) });
    const pool = () => { const o = opts(); return items.filter((x) => o.units.includes(x.u) && o.types.includes(x.type)); };

    function pick(exclude) {
      const p = pool().filter((x) => x.k !== exclude);
      if (!p.length) return null;
      const t = db.turn;
      const due = p.filter((x) => db.st[x.k] && db.st[x.k].m && db.st[x.k].due <= t).sort((a, b) => db.st[a.k].due - db.st[b.k].due);
      if (due.length) return due[0];
      const fresh = p.filter((x) => !db.st[x.k]);
      if (fresh.length) return fresh[Math.floor(Math.random() * fresh.length)];
      const min = Math.min(...p.map((x) => db.st[x.k].due));
      const soon = p.filter((x) => db.st[x.k].due <= min + 3);
      return soon[Math.floor(Math.random() * soon.length)];
    }
    function mark(ok) {
      const s = db.st[cur.k] || { n: 0, r: 0, m: 0, streak: 0, due: 0 };
      db.turn++;
      s.n++;
      if (ok) { s.r++; s.streak++; s.m = 0; s.due = db.turn + 20 * 2 ** Math.min(s.streak, 5); sess.right++; }
      else { s.m = 1; s.streak = 0; s.misses = (s.misses || 0) + 1; s.due = db.turn + 3 + Math.floor(Math.random() * 3); sess.missed++; }
      db.st[cur.k] = s; save(); saveSess(); score();
    }
    function score() {
      const p = pool();
      const seen = p.filter((x) => db.st[x.k]).length;
      const miss = {};
      for (const x of items) { const s = db.st[x.k]; if (s && s.m) miss[x.u] = (miss[x.u] || 0) + 1; }
      const worst = Object.entries(miss).sort((a, b) => b[1] - a[1])[0];
      scoreEl.innerHTML = '<span><b>' + sess.right + '</b> right · <b>' + sess.missed + '</b> missed this session</span><span>' + seen + ' of ' + p.length + ' seen</span>' +
        (worst ? '<span class="qz-worst" style="--line:' + LINE[worst[0]] + '">To revisit: <b>Unit ' + worst[0] + '</b> (' + worst[1] + ' missed)</span>' : '');
    }
    function formulasFor(u) {
      return items.filter((x) => x.type === 'f' && x.u === u).map((x) => '<li><span class="qz-fname"><span class="pill">' + esc(x.no) + '</span>' + esc(x.name) + '</span>' + x.a + '</li>').join('');
    }
    function keys() {
      keysEl.innerHTML = phase === 'ask'
        ? (cur && cur.type === 'q' ? '<kbd>H</kbd> formulas · ' : '') + '<kbd>K</kbd> I know it · <kbd>D</kbd> don\'t know'
        : phase === 'check' ? '<kbd>Y</kbd> I had it · <kbd>M</kbd> I missed something' : '<kbd>N</kbd> next question';
    }
    function render(anim) {
      if (!cur) { card.innerHTML = '<p class="qz-empty">Pick at least one unit and one kind of question above.</p>'; keysEl.innerHTML = ''; return; }
      const head = '<div class="qz-head" style="--line:' + LINE[cur.u] + '"><span class="bullet" style="--line:' + LINE[cur.u] + '">' + cur.u + '</span><span>Unit ' + cur.u + (cur.type === 'f' ? ' · Formula' : '') + '</span></div>';
      const q = cur.type === 'f'
        ? '<div class="q qz-fq"><span class="meta">Write the formula</span><span class="wording"><span class="pill">' + esc(cur.no) + '</span> ' + esc(cur.name) + '</span></div>'
        : cur.q;
      const hint = cur.type === 'q' && phase === 'ask'
        ? '<details class="qz-hint"' + (hintOpen ? ' open' : '') + '><summary>Need a hint? See Unit ' + cur.u + '\'s formulas</summary><ul class="qz-flist">' + formulasFor(cur.u) + '</ul></details>' : '';
      const shown = phase !== 'ask';
      const ans = shown ? '<div class="qz-ans"><p class="qz-ans-label">' + (cur.type === 'f' ? 'The formula' : 'The guide\'s answer') + (cur.from ? ' <span>· ' + esc(cur.from) + '</span>' : '') + '</p>' + cur.a + '</div>' : '';
      const review = phase === 'missed'
        ? '<div class="qz-review" style="--line:' + LINE[cur.u] + '"><p>Read this part again, then come back. It will ask you again in a few questions.</p><a class="btn btn-primary" href="' + esc(cur.go) + '">Go to Unit ' + cur.u + ' · ' + esc(cur.station) + ' ' + ICON_NEXT + '</a></div>' : '';
      const act = phase === 'ask'
        ? '<button class="btn btn-know" type="button" data-qz="know">I know it, check me</button><button class="btn btn-again" type="button" data-qz="dunno">I don\'t know</button>'
        : phase === 'check'
          ? '<p class="qz-ask">Did your answer match?</p><button class="btn btn-know" type="button" data-qz="yes">Yes, I had it</button><button class="btn btn-again" type="button" data-qz="no">No, I missed something</button>'
          : '<button class="btn btn-know" type="button" data-qz="next">Next question ' + ICON_NEXT + '</button>';
      card.innerHTML = '<div class="qz-inner' + (anim && !reduced ? ' in' : '') + '" style="--line:' + LINE[cur.u] + ';--line-ink:' + LINE[cur.u] + '">' + head + q + hint + ans + review + '<div class="qz-actions">' + act + '</div></div>';
      keys();
      try { sessionStorage.setItem(NS + 'quiz:cur', JSON.stringify({ k: cur.k, phase })); } catch {}
    }
    function next() {
      cur = pick(cur && cur.k); phase = 'ask'; hintOpen = false; render(true);
      const top = card.getBoundingClientRect().top;
      if (top < 0 || top > innerHeight * 0.6) card.scrollIntoView({ block: 'start', behavior: reduced ? 'auto' : 'smooth' });
    }
    function act(a) {
      if (!cur) return;
      if (a === 'hint' && phase === 'ask' && cur.type === 'q') { const d = $('.qz-hint', card); if (d) { d.open = !d.open; hintOpen = d.open; if (d.open) d.scrollIntoView({ block: 'nearest', behavior: reduced ? 'auto' : 'smooth' }); } return; }
      if (a === 'know' && phase === 'ask') { phase = 'check'; render(false); $('.qz-ans', card).scrollIntoView({ block: 'start', behavior: reduced ? 'auto' : 'smooth' }); return; }
      if (a === 'dunno' && phase === 'ask') { mark(false); phase = 'missed'; render(false); $('.qz-ans', card).scrollIntoView({ block: 'start', behavior: reduced ? 'auto' : 'smooth' }); return; }
      if (a === 'yes' && phase === 'check') { mark(true); toast('Nice. Next one'); next(); return; }
      if (a === 'no' && phase === 'check') { mark(false); phase = 'missed'; render(false); $('.qz-review', card).scrollIntoView({ block: 'center', behavior: reduced ? 'auto' : 'smooth' }); return; }
      if (a === 'next' && phase === 'missed') next();
    }
    card.addEventListener('click', (e) => { const b = e.target.closest('[data-qz]'); if (b) act(b.dataset.qz); });
    card.addEventListener('toggle', (e) => { if (e.target.classList.contains('qz-hint')) hintOpen = e.target.open; }, true);
    document.addEventListener('keydown', (e) => {
      if (isTyping(e) || e.metaKey || e.ctrlKey || e.altKey || $('dialog[open]')) return;
      const m = { h: 'hint', k: 'know', d: 'dunno', y: 'yes', m: 'no', n: 'next' }[e.key.toLowerCase()];
      if (m) { e.preventDefault(); act(m); }
    });
    form.addEventListener('change', () => {
      db.opts = opts(); save(); score();
      const p = pool();
      if (!cur || !p.includes(cur)) { cur = pick(); phase = 'ask'; hintOpen = false; render(true); }
      else if (!p.length) { cur = null; render(); }
    });
    $('#qz-reset').addEventListener('click', () => {
      if (!confirm('Forget which questions you got right or missed?')) return;
      db.turn = 0; db.st = {}; save(); sess.right = 0; sess.missed = 0; saveSess(); score(); toast('Quiz history cleared');
    });

    fetch(BASE + '/quiz/items.json?v=' + (document.querySelector('script[src*="app.js"]')?.src.split('v=')[1] || ''))
      .then((r) => r.json())
      .then((data) => {
        items = data; byK = new Map(items.map((x) => [x.k, x]));
        let back = null; try { back = JSON.parse(sessionStorage.getItem(NS + 'quiz:cur')); } catch {}
        if (back && byK.has(back.k) && pool().includes(byK.get(back.k))) { cur = byK.get(back.k); phase = back.phase; }
        else cur = pick();
        score(); render(true);
      })
      .catch(() => { card.innerHTML = '<p class="qz-empty">Could not load the questions. Open this page once while online and it will work offline after that.</p>'; });
  }

  /* ---------------- formula sheet ---------------- */
  function initFormulas() {
    $('#fs-print')?.addEventListener('click', () => print());
    const sc = $('#fs-short');
    if (sc) {
      sc.checked = store.get(NS + 'fs:short', true);
      const apply = () => { document.body.classList.toggle('fs-no-short', !sc.checked); store.set(NS + 'fs:short', sc.checked); };
      sc.addEventListener('change', apply); apply();
    }
    // Each formula's natural width (in ems) decides how it fits: on screen it takes the full row if it would not
    // fit half; on paper (two newspaper columns, ~9.5pt) it shrinks to fit its column, and a very long one spans both.
    const PRINT_PX = 12.7, PRINT_COL = 318, FULL = 2 * PRINT_COL + 11, MIN_FIT = 0.8;
    const mark = () => $$('.fs-card').forEach((c) => {
      const f = $('.fb-formula', c); if (!f) return;
      f.style.width = 'max-content'; f.style.overflow = 'visible';
      const em = f.getBoundingClientRect().width / parseFloat(getComputedStyle(f).fontSize);
      f.style.width = ''; f.style.overflow = '';
      c.classList.toggle('wide', f.scrollWidth > f.clientWidth + 2);
      const px = em * PRINT_PX;
      const span = PRINT_COL / px < MIN_FIT;
      c.classList.toggle('span', span);
      c.style.setProperty('--fit', Math.max(0.5, Math.min(1, (span ? FULL : PRINT_COL) / px)).toFixed(3));
    });
    mark();
    let t; addEventListener('resize', () => { clearTimeout(t); t = setTimeout(mark, 150); });
    document.fonts?.ready.then(mark);
  }

  /* ---------------- boot ---------------- */
  const page = document.body.className;
  if (/page-unit/.test(page)) initUnit();
  else if (/page-home/.test(page)) initHome();
  else if (/page-subjects/.test(page)) initSubjects();
  else if (/page-revise/.test(page)) initRevise();
  else if (/page-story/.test(page)) initStory();
  else if (/page-quiz/.test(page)) initQuiz();
  else if (/page-formulas/.test(page)) initFormulas();
  if ($('.vchip')) initVideos();

  if ('serviceWorker' in navigator && location.protocol === 'https:') {
    addEventListener('load', () => navigator.serviceWorker.register('/sw.js').catch(() => {}));
  }
})();
