'use strict';
// The player: two voices, draw a rectangle, say "Wait", live chat, summary. Every answer is written in one fixed format by code.
const mem = { get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }, set(k, v) { try { localStorage.setItem(k, v); } catch (e) { } } };
// one switch for all lessons and all courses. It stands in the top bar of the app and of the player, both show the same value
const autoNext = { on: () => mem.get('e3d_next') !== '0', html: '<label class="autos anx" title="Holds for all lessons of all courses"><input type="checkbox" data-next> Play next lesson by itself</label>', change: null,
  bind() { $$('[data-next]').forEach(b => { b.checked = autoNext.on(); b.onchange = () => { mem.set('e3d_next', b.checked ? '1' : '0'); $$('[data-next]').forEach(x => x.checked = b.checked); if (autoNext.change) autoNext.change(); }; }); } };
const WAKE = /\b(wait|ruko|rukiye|ruk jao)\b|वेट|रुक(ो|िए|िये| जाओ)?/i, GOON = /^(ok(ay)?[ ,.]*)?(please )?(continue|resume|play|go on|carry on|start the video|got it|i understand|aage( chalo| badho)?|chalo|samajh gaya|आगे( चलो| बढ़ो)?|चलो|जारी रखो|समझ गया|कंटिन्यू)( the video| please)?[ .!]*$/i, STOP = /\b(stop|enough|bas)\b|बस|स्टॉप/i;

function answerHTML(a) {
  if (!a.known) return '<div class="fmt no"><p>I Do not Know.</p></div>' + (a.note ? `<p class="small mut" style="margin:8px 0 0">${esc(a.note)}</p>` : '');
  const t = esc(a.topic);
  return `<div class="fmt"><h3>1) What is ${t}?</h3><p>${esc(a.what)}</p><h3>2) Why is ${t} important?</h3><p>${esc(a.why)}</p><h3>3) How does ${t} work?</h3><ol>${a.how.map(x => `<li>${esc(x)}</li>`).join('')}</ol><h3>Example</h3><p class="ex">${esc(a.example)}</p>${a.example.length > 160 ? '<button type="button" class="btn s" onclick="const b=this;navigator.clipboard.writeText(b.previousElementSibling.textContent).then(()=>b.textContent=\'Copied\')">Copy</button>' : ''}</div>`;
}
function summaryHTML(s) {
  const h = [['what', 'What'], ['why', 'Why'], ['how', 'How'], ['example', 'Real examples']];
  return h.map(([k, n]) => (s && s[k] || []).length ? `<section class="sm ${k}"><h3>${n}:</h3><ul>${s[k].map(x => `<li>${esc(x)}</li>`).join('')}</ul></section>` : '').join('') || '<p>No summary yet.</p>';
}

function casesHTML(L) {
  return L && L.length ? `<section class="sm cases"><h3>Real problems and solutions:</h3>${L.map((c, i) => `<details ${i ? '' : 'open'}><summary>${i + 1}. ${esc(c.title)}</summary><p><b>What went wrong:</b> ${esc(c.why)}</p><p><b>Solution:</b> ${esc(c.fix)}</p><p><b>Result:</b> ${esc(c.result)}</p></details>`).join('')}</section>` : '';
}

function player(q, start = 0) {
  const V = P.videos[q], TL = V.timeline, box = $('#play'), id = P.id, langs = V.langs || [V.lang], dual = !!V.audio, B = {};
  let cur = -1, alive = true, asking = false, seq = 0, voice = null, timer = null, lang = langs.includes(mem.get('e3d_lang')) ? mem.get('e3d_lang') : langs[0], chat = [], nextUp = null, nextT = null; const heard = new Set(), sent = new Set();
  const JR = !V.old && P.story && P.story.scenes.length && P.story.scenes[0].anim === 'journey', SC = JR ? P.story.scenes.map((s, i) => { const l = TL.filter(x => x.scene === i); return { title: s.title, t: l[0].t, end: l[l.length - 1].end }; }) : []; let step = 0, held = false, auto = mem.get('e3d_steps') !== '0';
  box.hidden = false; document.body.style.overflow = 'hidden';
  box.innerHTML = `<div class="top"><b>${esc(P.title)}</b><span class="mut" id="sc"></span>${langs.length > 1 ? `<div class="seg" role="group" aria-label="Narration language">${langs.map(l => `<button data-l="${l}">${LN[l]}</button>`).join('')}</div>` : ''}${P.course ? autoNext.html : ''}<button class="btn s" id="pls" hidden>Lessons</button><button class="btn s" id="wk" aria-pressed="false"></button><button class="btn s" id="xx">Close</button></div>
  <div class="stage"><div class="vid" id="vd"><video id="v" src="/media/${id}/${V.file}?v=${V.made}" playsinline preload="auto"></video><div id="ov"><i id="rb" hidden></i></div><button class="sumb" id="sb">Summary</button><div class="hint" id="hi" hidden></div><div class="upn" id="un" role="status" hidden></div><div class="capn" id="cp1"></div><div class="chips" id="ch"></div></div><aside class="side" id="sd" hidden></aside></div>
  ${JR ? `<div class="stp" id="stp"><button class="btn" id="sb0">Back</button><div class="dots2" role="group" aria-label="Steps of this lesson">${SC.map((x, i) => `<button data-s="${i}" title="${esc(x.title)}"><b>${i + 1}</b><span>${esc(x.title)}</span></button>`).join('')}</div><button class="btn nxt" id="sb1"></button></div>` : ''}<div class="ctl"><button class="btn lsn" id="lp" title="Previous lesson" aria-label="Previous lesson" hidden><svg width="16" height="16" viewBox="0 0 16 16" fill="currentColor" aria-hidden="true"><path d="M2 2h2.4v12H2zM14 2v12L5.4 8z"/></svg></button><button class="btn" id="pp">Play</button><button class="btn lsn" id="ln" hidden>Next lesson <svg width="16" height="16" viewBox="0 0 16 16" fill="currentColor" aria-hidden="true"><path d="M11.6 2H14v12h-2.4zM2 2v12l8.600-6z"/></svg></button><button class="btn" id="bk" title="Previous line">Back</button><button class="btn" id="nx" title="Next line">Next</button><input type="range" id="sk" min="0" max="${V.dur}" step="0.1" value="0" aria-label="Video position"><span class="tm" id="tm"></span><select id="sp" aria-label="Speed"><option value="0.75">0.75x</option><option value="1" selected>1x</option><option value="1.25">1.25x</option><option value="1.5">1.5x</option></select><button class="btn" id="fs">Full screen</button><button class="btn ask" id="ra">Select an area</button><button class="btn ask" id="ak">Ask</button></div>`;
  autoNext.bind();
  const v = $('#v'), side = $('#sd'), ov = $('#ov'), au = new Audio(); au.preload = 'auto';
  const at = t => { let i = 0; while (i < TL.length - 1 && t >= TL[i + 1].t - .001) i++; return i; };

  // ---- two languages: the first is the film's own sound, the second runs next to the picture and is kept in step
  const second = () => dual && lang !== langs[0];
  const sync = hard => { if (!second() || !alive) return; if (hard || Math.abs(au.currentTime - v.currentTime) > .18) try { au.currentTime = v.currentTime; } catch (e) { } au.playbackRate = v.playbackRate; if (!v.paused && au.paused) au.play().catch(() => { }); if (v.paused && !au.paused) au.pause(); };
  const setLang = l => { lang = l; mem.set('e3d_lang', l); $$('[data-l]', box).forEach(b => b.classList.toggle('on', b.dataset.l === l)); if (dual) { if (second()) { const u = `/media/${id}/${V.audio[l]}?v=${V.made}`; if (!au.src.endsWith(u)) au.src = u; v.muted = true; sync(true); } else { au.pause(); v.muted = false; } } };
  $$('[data-l]', box).forEach(b => b.onclick = () => setLang(b.dataset.l));

  const paint = () => {
    if (!alive) return; const i = at(v.currentTime); $('#sk').value = v.currentTime; $('#tm').textContent = dur(v.currentTime) + ' / ' + dur(V.dur); sync();
    if (i !== cur) { cur = i; const l = TL[i]; $('#cp1').textContent = l.text; $('#sc').textContent = P.story && P.story.scenes[l.scene] && !V.old ? P.story.scenes[l.scene].title : ''; $('#ch').innerHTML = l.terms.map(t => `<button data-w="${esc(t)}">Explain ${esc(t)}</button>`).join(''); $$('[data-w]', $('#ch')).forEach(b => b.onclick = () => { panel(); ask('Explain ' + b.dataset.w); }); }
  };
  // ---- progress: a line counts when more than half of it was really played
  const note = () => { if (v.paused || v.seeking || cur < 0) return; const l = TL[cur], e = l.end || (TL[cur + 1] ? TL[cur + 1].t : V.dur); if (v.currentTime > (l.t + e) / 2 && !heard.has(cur)) { heard.add(cur); if (heard.size - sent.size >= 2) flush(); } };
  const flush = async () => { const L = [...heard].filter(i => !sent.has(i)); if (!L.length || !P || !P.course) return; L.forEach(i => sent.add(i)); try { await api('watched', { id, n: TL.length, lines: L }); } catch (e) { L.forEach(i => sent.delete(i)); } };
  // ---- lessons that follow one journey: the film stops after every step until you go on
  const final = () => step >= SC.length - 1;
  // ---- practice: a few questions after every step, answered at once, never scored
  let PX = { practice: {}, cases: [] }; if (P.course) api('practice', { id }).then(r => { if (alive) PX = r; }).catch(() => { });
  const drill = i => {
    const L = PX.practice[i]; if (!L || !L.length) return; let ok = 0, n = 0; side.hidden = false; side.className = 'side drl';
    side.innerHTML = `<h2>Practice: ${esc(SC[i].title)}</h2><p class="mut" style="margin:0">${L.length} questions about this step. They do not change your score.</p>${L.map((x, k) => `<fieldset data-k="${k}"><legend>${k + 1}. ${esc(x.q)}</legend>${x.options.map((o, j) => `<button type="button" class="dop" data-j="${j}">${esc(o)}</button>`).join('')}<div class="fb" aria-live="polite"></div></fieldset>`).join('')}<div class="res"><p id="drr" class="mut" aria-live="polite">Pick an answer for each question.</p><div class="row"><button class="btn" id="dr0">Watch this step again</button><button class="btn" id="dr1">${i >= SC.length - 1 ? 'Finish' : 'Next step'}</button></div></div>`;
    side.scrollTop = 0; $('#dr0').onclick = () => toStep(i); $('#dr1').onclick = () => toStep(i + 1);
    $$('fieldset', side).forEach(f => { const x = L[+f.dataset.k]; $$('.dop', f).forEach(b => b.onclick = () => { const good = +b.dataset.j === x.answer; $$('.dop', f).forEach(c => { c.disabled = true; if (+c.dataset.j === x.answer) c.classList.add('g'); }); if (!good) b.classList.add('r'); $('.fb', f).innerHTML = `<b>${good ? 'Correct.' : 'Not correct.'}</b> ${esc(x.why)}`; ok += good; n++; $('#drr').textContent = n < L.length ? `${n} of ${L.length} answered` : `${ok} of ${L.length} correct. ${ok === L.length ? 'You can go on.' : 'Watch this step again, or go on.'}`; if (n === L.length) $(ok === L.length ? '#dr1' : '#dr0').classList.add('p'); }); });
  };
  const steps = () => { if (!JR) return; $$('[data-s]', box).forEach((b, i) => { b.className = i === step ? 'on' : i < step ? 'ok' : ''; b.setAttribute('aria-current', i === step ? 'step' : 'false'); }); $('#sb0').disabled = step === 0; $('#sb1').textContent = final() ? 'Finish' : 'Next: ' + SC[step + 1].title; $('#sb1').classList.toggle('go', held); };
  const toStep = i => { hush(); asking = false; side.hidden = true; $('#rb').hidden = true; if (i >= SC.length) { v.pause(); return finish(); } step = Math.max(0, i); held = false; v.currentTime = SC[step].t + .02; steps(); v.play().catch(() => { }); };
  const guard = () => { if (!JR) return; const t = v.currentTime, i = SC.findIndex(x => t < x.end - .001), n = i < 0 ? SC.length - 1 : i; if (n === step + 1 && auto && !v.paused && !v.seeking && t - SC[step].end < 1.2) { v.pause(); v.currentTime = SC[step].end - .06; held = true; steps(); return drill(step); } if (n !== step && !(held && n === step + 1)) { step = n; held = false; steps(); } };
  if (JR) { $('#bk').hidden = $('#nx').hidden = true; $$('[data-s]', box).forEach(b => b.onclick = () => toStep(+b.dataset.s)); $('#sb0').onclick = () => toStep(step - 1); $('#sb1').onclick = () => toStep(step + 1); const k = document.createElement('label'); k.className = 'autos'; k.innerHTML = '<input type="checkbox"> Stop after each step'; k.firstChild.checked = auto; k.firstChild.onchange = e => { auto = e.target.checked; mem.set('e3d_steps', auto ? '1' : '0'); }; $('.ctl', box).append(k); setTimeout(steps); }
  const hint = (t, ms) => { const h = $('#hi'); if (!h) return; h.textContent = t; h.hidden = !t; clearTimeout(h.t); if (ms) h.t = setTimeout(() => h.hidden = true, ms); };
  const hush = () => { seq++; clearInterval(timer); noNext(); if (voice) { voice.onended = voice.onerror = null; voice.pause(); voice = null; } const c = $('#cd'); if (c) c.textContent = ''; };
  const resume = () => { hush(); asking = false; side.hidden = true; $('#rb').hidden = true; ear.mode('hot'); const t = TL[Math.max(0, cur)].t; if (v.currentTime - t < 14) v.currentTime = t; v.play().catch(() => { }); };
  const stopVideo = () => { asking = true; v.pause(); au.pause(); };
  const close = swap => { flush(); alive = false; hush(); ear.off(); ro.disconnect(); v.pause(); au.pause(); au.removeAttribute('src'); v.ontimeupdate = v.onseeked = v.onloadedmetadata = v.onplay = v.onpause = v.onerror = v.onended = null; v.removeAttribute('src'); v.load(); removeEventListener('keydown', key); if (swap === true) return; box.hidden = true; box.innerHTML = ''; document.body.style.overflow = ''; if (document.fullscreenElement) document.exitFullscreen(); P && show(); };
  const jump = i => { hush(); asking = false; side.hidden = true; v.currentTime = TL[Math.max(0, Math.min(TL.length - 1, i))].t + .01; paint(); };
  const tog = () => nextUp ? playLesson(nextUp) : asking ? resume() : held ? toStep(step + 1) : v.paused ? v.play().catch(() => { }) : v.pause();
  v.ontimeupdate = v.onloadedmetadata = () => { guard(); paint(); note(); }; v.onseeked = () => { sync(true); paint(); }; v.onplay = () => { $('#pp').textContent = 'Pause'; sync(true); }; v.onpause = () => { $('#pp').textContent = 'Play'; au.pause(); }; v.onended = () => finish(); v.onerror = () => alive && toast('The video file did not open. Make it again.', true);
  $('#pp').onclick = tog; $('#bk').onclick = () => jump(v.currentTime - TL[cur].t > 2 ? cur : cur - 1); $('#nx').onclick = () => jump(cur + 1); $('#sk').oninput = e => { if (asking) { hush(); asking = false; side.hidden = true; } v.currentTime = +e.target.value; paint(); }; const rate = +mem.get('e3d_speed'); if ([...$('#sp').options].some(o => +o.value === rate)) { $('#sp').value = String(rate); v.defaultPlaybackRate = v.playbackRate = rate; } $('#sp').onchange = e => { v.defaultPlaybackRate = v.playbackRate = +e.target.value; mem.set('e3d_speed', e.target.value); sync(); }; $('#xx').onclick = () => close(); $('#fs').onclick = () => document.fullscreenElement ? document.exitFullscreen() : box.requestFullscreen().catch(() => { }); $('#ak').onclick = () => { stopVideo(); panel(); $('#qq').focus(); };
  const key = e => { if (/INPUT|TEXTAREA|SELECT/.test(e.target.tagName) && e.target.type !== 'range') { if (e.key === 'Escape') resume(); return; } if (e.target.tagName === 'BUTTON' && (e.key === ' ' || e.key === 'Enter')) return; const k = e.key.toLowerCase(); if (k === ' ') { e.preventDefault(); tog(); } else if (k === 'q') { e.preventDefault(); $('#ak').click(); } else if (k === 'w') { e.preventDefault(); wait(''); } else if (k === 'r') $('#ra').click(); else if (k === 's') $('#sb').click(); else if (k === 'arrowleft') { e.preventDefault(); jump(cur - 1); } else if (k === 'arrowright') { e.preventDefault(); jump(cur + 1); } else if (k === 'escape' && !document.fullscreenElement) asking ? resume() : close(); };
  addEventListener('keydown', key);

  // ---- playlist: the next lesson of the same course starts by itself
  const best = m => ['4k', 'hd', 'preview'].find(k => m.videos[k]);
  async function lessons() { try { const c = await api('course'), me = c.modules.find(m => m.id === id); return me ? c.modules.filter(m => (m.course || '') === (me.course || '')) : []; } catch (e) { return []; } }
  function noNext() { clearInterval(nextT); nextUp = null; autoNext.change = null; const u = $('#un'); if (u) { u.hidden = true; u.innerHTML = ''; } }
  async function playLesson(m) { noNext(); const k = best(m); if (!k) return toast('This lesson has no video yet.'); try { const n = await api('project', { id: m.id }); if (!alive) return; close(true); P = n; TAB = 'video'; show(); player(k); } catch (e) { toast(e.message, true); } }
  async function finish() {
    summary(true); const my = seq; await flush(); const L = await lessons(), i = L.findIndex(m => m.id === id), u = $('#un'); if (!alive || my !== seq || i < 0 || !u) return; const n = L[i + 1]; u.hidden = false;
    const extra = '<button class="btn" id="unc">Stay here</button>', off = () => { $('#unc').onclick = noNext; };
    if (!n) { u.innerHTML = `<span class="k">Course finished</span><b>You have seen the last lesson.</b><div class="row">${extra}</div>`; return off(); }
    if (!best(n)) { u.innerHTML = `<span class="k">Next lesson, ${i + 2} of ${L.length}</span><b>${esc(n.title)}</b><p>This video is still being made.</p><div class="row">${extra}</div>`; return off(); }
    let s = 8; nextUp = n; u.innerHTML = `<span class="k">Next lesson, ${i + 2} of ${L.length}</span><b>${esc(n.title)}</b><p id="uns"></p><div class="row"><button class="btn p" id="unp">Play now</button>${extra}</div>`;
    const say = () => { const x = $('#uns'); if (x) x.textContent = autoNext.on() ? `Starts in ${s} seconds` : 'Press Play now when you are ready'; }, run = () => { clearInterval(nextT); say(); if (autoNext.on()) nextT = setInterval(() => { if (!alive || my !== seq) return clearInterval(nextT); if (--s <= 0) return playLesson(n); say(); }, 1000); };
    autoNext.change = () => { s = 8; run(); }; $('#unp').onclick = () => playLesson(n); off(); run();
  }
  async function playlist() {
    if (side.querySelector('.pll')) return resume(); hush(); stopVideo(); const my = seq, L = await lessons(); if (!alive || my !== seq) return; side.hidden = false; side.className = 'side'; const i = L.findIndex(m => m.id === id);
    side.innerHTML = `<h2>Lessons</h2><p class="mut" style="margin:0">Lesson ${i + 1} of ${L.length}</p><ol class="pll">${L.map((m, k) => { const q2 = best(m); return `<li><button data-pi="${k}" class="${k === i ? 'on' : ''}" ${k === i ? 'aria-current="true"' : ''} ${q2 ? '' : 'disabled'}><span class="no">${k + 1}</span><span class="tx"><b>${esc(m.title)}</b><span>${k === i ? 'Now playing' : q2 ? dur(m.videos[q2].dur) + (m.seen >= 100 ? ', finished' : m.seen ? ', ' + m.seen + '% watched' : '') : 'Still being made'}</span></span></button></li>`; }).join('')}</ol><div class="res"><button class="btn p" id="rs">Continue the video</button></div>`;
    $('#rs').onclick = resume; $$('[data-pi]', side).forEach(b => b.onclick = () => +b.dataset.pi === i ? resume() : playLesson(L[+b.dataset.pi])); const on = $('.pll .on', side); if (on) on.scrollIntoView({ block: 'nearest' });
  }
  $('#pls').onclick = playlist; lessons().then(L => {
    if (!alive || L.length < 2) return; $('#pls').hidden = false; const i = L.findIndex(m => m.id === id);
    [['#lp', L[i - 1], 'Previous lesson'], ['#ln', L[i + 1], 'Next lesson']].forEach(([k, m, n]) => { const b = $(k); b.hidden = false; b.disabled = !m || !best(m); b.title = !m ? (k === '#ln' ? 'This is the last lesson' : 'This is the first lesson') : n + ': ' + m.title + (best(m) ? '' : ' (still being made)'); b.onclick = async () => { b.disabled = true; await flush(); await playLesson(m); }; });
  });

  // ---- summary, always at the top right of the picture
  function summary(end) { hush(); stopVideo(); ear.mode('hot'); side.hidden = false; side.className = 'side'; side.innerHTML = `<h2>Summary</h2>${summaryHTML(P.sum)}${casesHTML(PX.cases)}<div class="res"><div class="row"><button class="btn ${end && P.course ? '' : 'p'}" id="rs">${end ? 'Watch again' : 'Continue the video'}</button><button class="btn" id="aq">Ask a question</button>${P.course ? `<button class="btn ${end ? 'p' : ''}" id="as1">Take the assessment</button>` : ''}${window.labButton ? labButton(id) : ''}</div></div>`; side.scrollTop = 0; $('#rs').onclick = () => { if (end) { v.currentTime = 0; cur = 0; } resume(); }; $('#aq').onclick = () => { panel(); $('#qq').focus(); }; $$('[data-lab]', side).forEach(b => b.onclick = () => { const i = id; close(); labOpen(i); }); if ($('#as1')) $('#as1').onclick = () => { const i = id; close(); assessment(i); }; }
  $('#sb').onclick = () => side.hidden || !side.querySelector('.sm') ? summary(false) : resume();

  // ---- rectangle: drag on the picture at any time
  const frame = () => { const r = v.getBoundingClientRect(), vw = v.videoWidth || 16, vh = v.videoHeight || 9, k = Math.min(r.width / vw, r.height / vh); return { x: r.left + (r.width - vw * k) / 2, y: r.top + (r.height - vh * k) / 2, w: vw * k, h: vh * k }; };
  let drag = null, armed = false; const rb = $('#rb'), cl = (a, b, c) => Math.max(b, Math.min(c, a));
  $('#ra').onclick = () => { hush(); stopVideo(); side.hidden = true; armed = true; ov.classList.add('arm'); hint('Draw a rectangle around the part you do not understand', 6000); };
  ov.onpointerdown = e => { if (e.button) return; drag = { x: e.clientX, y: e.clientY, f: frame(), on: false }; ov.setPointerCapture(e.pointerId); };
  ov.onpointermove = e => { if (!drag) return; if (!drag.on && Math.hypot(e.clientX - drag.x, e.clientY - drag.y) > 10) { drag.on = true; hush(); stopVideo(); } if (!drag.on) return; const f = drag.f, x0 = cl(Math.min(drag.x, e.clientX), f.x, f.x + f.w), x1 = cl(Math.max(drag.x, e.clientX), f.x, f.x + f.w), y0 = cl(Math.min(drag.y, e.clientY), f.y, f.y + f.h), y1 = cl(Math.max(drag.y, e.clientY), f.y, f.y + f.h); drag.r = [(x0 - f.x) / f.w, (y0 - f.y) / f.h, (x1 - f.x) / f.w, (y1 - f.y) / f.h]; last = drag.r; place(); };
  let last = null; const place = () => { if (!last) return; const f = frame(), o = ov.getBoundingClientRect(); rb.hidden = false; rb.style.cssText = `left:${f.x + last[0] * f.w - o.left}px;top:${f.y + last[1] * f.h - o.top}px;width:${(last[2] - last[0]) * f.w}px;height:${(last[3] - last[1]) * f.h}px`; }, ro = new ResizeObserver(() => { if (!rb.hidden) place(); }); ro.observe(v);
  ov.onpointerup = () => { const d = drag; drag = null; ov.classList.remove('arm'); hint(''); if (!d) return; if (!d.on) { if (!armed) tog(); armed = false; return; } armed = false; if (d.r && (d.r[2] - d.r[0]) * (d.r[3] - d.r[1]) > .0015) area(d.r); else { rb.hidden = true; toast('The rectangle is too small. Draw it a little bigger.'); } };
  ov.onpointercancel = () => { drag = null; rb.hidden = true; };
  async function area(r) {
    stopVideo(); const l = TL[Math.max(0, cur)], names = [];
    try {
      const b = l.box && (B[l.box] = B[l.box] || await fetch(`/media/${id}/${l.box}`).then(x => x.ok ? x.json() : {})), n = Math.round((v.currentTime - l.t) * l.fps), ks = Object.keys(b || {}).filter(k => k !== 'hold').map(Number); let k = 'hold'; if (n < l.mf && ks.length) k = String(ks.reduce((a, c) => Math.abs(c - n) < Math.abs(a - n) ? c : a));
      for (const [t, x0, y0, x1, y1] of (b && (b[k] || b.hold)) || []) { const w = Math.min(x1, r[2]) - Math.max(x0, r[0]), h = Math.min(y1, r[3]) - Math.max(y0, r[1]); if (w > 0 && h > 0) { const own = (x1 - x0) * (y1 - y0), part = w * h / own, of = w * h / ((r[2] - r[0]) * (r[3] - r[1])); if ((part > .45 || of > .7) && !names.includes(t)) names.push([t, part]); } }
    } catch (e) { }
    let image = ''; try { const c = document.createElement('canvas'), w = (r[2] - r[0]) * v.videoWidth, h = (r[3] - r[1]) * v.videoHeight, k = Math.min(1, 900 / Math.max(w, h)); c.width = Math.max(8, w * k); c.height = Math.max(8, h * k); c.getContext('2d').drawImage(v, r[0] * v.videoWidth, r[1] * v.videoHeight, w, h, 0, 0, c.width, c.height); image = c.toDataURL('image/jpeg', .85); } catch (e) { }
    if (!alive) return; panel(); ask('', { names: [...new Set(names.sort((a, b) => b[1] - a[1]).map(x => x[0]))].slice(0, 12), image });
  }

  // ---- live chat
  function panel() {
    hush(); stopVideo(); side.hidden = false; side.className = 'side chat';
    side.innerHTML = `<div class="chh"><h2>Live chat</h2><span class="mut small">Paused at ${dur(v.currentTime)}</span></div><div class="log" id="lg" aria-live="polite"></div><div class="cmp"><p id="cd" class="small mut"></p><form id="fm"><textarea id="qq" rows="1" maxlength="400" placeholder="Ask anything about this video" aria-label="Your question"></textarea><button class="btn p">Send</button><button type="button" class="btn mic" id="mi">Speak</button></form><div class="row"><button class="btn" id="rs">Continue the video</button><label class="small" for="sl" style="margin:0">I speak</label><select id="sl" style="width:auto"><option value="en-IN">English</option><option value="hi-IN">Hindi</option></select></div></div>`;
    $('#lg').innerHTML = chat.join('') || '<p class="mut">Type a question, press Speak, or draw a rectangle on the picture.</p>'; end();
    $('#rs').onclick = resume; $('#fm').onsubmit = e => { e.preventDefault(); const t = $('#qq').value.trim(); if (t) { $('#qq').value = ''; ask(t); } }; $('#qq').onfocus = () => { clearInterval(timer); $('#cd').textContent = ''; }; $('#qq').onkeydown = e => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); $('#fm').requestSubmit(); } };
    $('#mi').onclick = () => ear.state === 'ask' ? ear.done() : wait(''); $('#sl').value = ear.lang; $('#sl').onchange = e => ear.setLang(e.target.value); $('#lg').onpointerdown = () => { clearInterval(timer); };
  }
  const end = () => { const g = $('#lg'); if (g) { const m = g.lastElementChild; g.scrollTop = m && m.classList.contains('ai') ? m.offsetTop - g.offsetTop - 8 : g.scrollHeight; } };
  const put = h => { chat.push(h); chat = chat.slice(-30); const g = $('#lg'); if (g) { g.innerHTML = chat.join(''); end(); } };
  async function ask(t, region) {
    if (side.hidden || !$('#lg')) panel(); hush(); stopVideo(); ear.mode('hot'); const my = ++seq, line = Math.max(0, cur); rb.hidden = !region;
    put(`<div class="me">${region ? `${region.image ? `<img src="${region.image}" alt="The part you selected">` : ''}<span>Explain this part</span>` : esc(t)}</div>`); put('<div class="ai think"><span class="dots">Thinking</span></div>');
    let a; try { a = await api('ask', { id, q: t, line, lang, region }); } catch (e) { if (!alive) return; chat.pop(); if (my === seq) put(`<div class="ai"><div class="note r" style="margin:0">${esc(e.message)}</div></div>`); return; }
    if (!alive) return; chat.pop(); put(`<div class="ai">${answerHTML(a)}${a.known ? `<span class="tag ${a.from === 'outside' ? 'example' : 'ok'}">${a.from === 'outside' ? 'Extra knowledge from the AI, not in the sources' : a.from === 'official' ? 'Checked in the official documents' : 'Based on the sources of this video'}</span>${(a.links || []).map(l => `<a class="olink" href="${esc(l.url)}" target="_blank" rel="noopener">${esc(l.vendor)}: ${esc(l.title)}</a>`).join('')}` : ''}</div>`); if (my !== seq) return;
    const talk = ear.on, after = () => { if (!alive || my !== seq) return; talk ? wait('', true) : count(8, my); };
    $('#cd').textContent = 'Preparing the voice'; let s = null; try { s = await api('say', { id, text: a.say, lang: a.say_lang }); } catch (e) { }
    if (!alive || my !== seq) return; if (!s) { $('#cd').textContent = 'No voice this time. Please read the answer.'; return; }
    voice = new Audio(s.url); voice.onended = after; voice.onerror = after; $('#cd').textContent = talk ? 'Speaking. Say "Wait" to stop me.' : 'Speaking the answer.'; voice.play().catch(() => { $('#cd').textContent = ''; });
  }
  function count(n, my) { const c = $('#cd'); clearInterval(timer); const f = () => { if (!alive || my !== seq) return clearInterval(timer); if (n <= 0) return resume(); if (c && c.isConnected) c.innerHTML = `The video continues in ${n} seconds. <button class="lnk" id="sty">Stay here</button>`; const s = $('#sty'); if (s) s.onclick = () => { clearInterval(timer); c.textContent = ''; }; n--; }; f(); timer = setInterval(f, 1000); }

  // ---- "Wait": one ear for the whole player. hot = only listens for the word, ask = takes the question until you are quiet
  function wait(rest, more) {
    if (side.hidden || !$('#lg')) panel(); else hush(); stopVideo(); if (!more) beep(); $('#cd').textContent = more ? 'Another question? Or say "Continue".' : 'I am listening. Take your time.';
    ear.ask(rest, t => { if (!alive) return; const c = $('#cd'); if (!t) { if (c) c.textContent = 'I am here. Say "Wait" to ask, or "Continue".'; ear.mode('hot'); return; } if (GOON.test(t)) return resume(); ask(t); }, t => { const c = $('#cd'); if (c && t) c.textContent = t; }, more ? 9000 : 14000);
  }
  function beep() { try { const c = new AudioContext(), o = c.createOscillator(), g = c.createGain(); o.frequency.value = 880; g.gain.setValueAtTime(.12, c.currentTime); g.gain.exponentialRampToValueAtTime(.001, c.currentTime + .22); o.connect(g).connect(c.destination); o.start(); o.stop(c.currentTime + .23); o.onended = () => c.close(); } catch (e) { } }
  const ear = Ear({
    wake: rest => { if (alive) wait(rest); }, goon: () => { if (alive && asking) resume(); }, asking: () => asking, stop: () => { if (voice) { hush(); $('#cd') && ($('#cd').textContent = 'Stopped. Say "Wait" to ask, or "Continue".'); } },
    show: (on, s) => { const b = $('#wk'), m = $('#mi'); if (b) { b.textContent = on ? (s === 'ask' ? 'Listening' : 'Say "Wait" to ask') : 'Turn on "Wait"'; b.setAttribute('aria-pressed', on); b.classList.toggle('live', on); } if (m) { m.classList.toggle('on', s === 'ask'); m.textContent = s === 'ask' ? 'Done' : 'Speak'; } }
  });
  $('#wk').onclick = () => { if (ear.on) { ear.off(); mem.set('e3d_wait', '0'); } else { ear.start(); mem.set('e3d_wait', '1'); hint('Say "Wait" at any time. The video stops and listens.', 5000); } };
  if (mem.get('e3d_wait') === '1' && ear.can) ear.start(); else hint('Tip: turn on "Wait" at the top, or draw a rectangle on the picture.', 6500);
  setLang(lang); paint(); if (start) v.currentTime = start; v.play().catch(() => { });
  window.__player = { v, au, ear, wait, area, ask, resume, get lang() { return lang; }, get asking() { return asking; }, setLang };
}

/** Speech input. First choice: the browser's own recognition (Chrome, Edge). Fall-back: record until silence and let the app write it down. */
function Ear(cb) {
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition; let r = null, on = false, state = 'hot', from = 0, seen = 0, res = null, live = null, quiet = null, first = null, txt = '', pre = '', bad = 0, rec = null, broken = !SR;
  const E = { can: !!SR, lang: mem.get('e3d_ear') || 'en-IN', get on() { return on; }, get state() { return state; } };
  const flag = () => cb.show(on, state);
  const finish = () => { clearTimeout(quiet); clearTimeout(first); if (state !== 'ask') return; const t = txt.replace(WAKE, ' ').replace(/\s+/g, ' ').trim(), f = res; state = 'hot'; from = seen; txt = pre = ''; res = live = null; flag(); f && f(t); };
  const heard = (t, final) => {
    if (state === 'hot') { const m = WAKE.exec(t); if (m) { const rest = t.slice(m.index + m[0].length).trim(); from = seen; cb.wake(rest); } else if (cb.asking() && final && GOON.test(t.trim())) { from = seen; cb.goon(); } else if (STOP.test(t) && t.split(/\s+/).length < 4) cb.stop(); }
    else { txt = (pre + ' ' + t).trim(); if (txt) { clearTimeout(first); live && live(txt.replace(WAKE, ' ').trim()); clearTimeout(quiet); quiet = setTimeout(finish, 1900); } }
  };
  function open() {
    if (r || broken) return; const x = r = new SR(); x.lang = E.lang; x.continuous = true; x.interimResults = true; from = seen = 0;
    x.onresult = e => { if (r !== x) return; bad = 0; seen = e.results.length; let t = '', f = true; for (let i = Math.min(from, e.results.length - 1); i < e.results.length; i++) { if (i < from) continue; t += ' ' + e.results[i][0].transcript; f = e.results[i].isFinal; } if (t.trim()) heard(t.trim(), f); };
    x.onerror = e => { if (r !== x) return; if (/not-allowed|audio-capture/.test(e.error)) { on = false; toast(e.error === 'audio-capture' ? 'No microphone was found.' : 'Allow the microphone: click the icon near the address bar.', true); finish(); flag(); } else if (/network|service|language/.test(e.error) && ++bad > 2) { broken = true; if (state === 'ask') record(); else { on = false; flag(); toast('The word "Wait" needs internet speech in Chrome or Edge. The Speak button still works.', true); } } };
    x.onend = () => { if (r !== x) return; r = null; if (state === 'ask' && txt) pre = txt; if (on || state === 'ask') setTimeout(open, bad ? 900 : 120); };
    try { x.start(); } catch (e) { r = null; }
  }
  async function record() {      // fall-back: 16 kHz WAV until about 1.7 seconds of silence
    let s; try { s = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true } }); } catch (e) { toast('Allow the microphone, or type your question.', true); return finish(); }
    const c = new AudioContext(), src = c.createMediaStreamSource(s), n = c.createScriptProcessor(4096, 1, 1), buf = []; let talk = 0, still = 0, t0 = Date.now(), done = false;
    const stop = async () => { if (done) return; done = true; rec = null; n.disconnect(); src.disconnect(); s.getTracks().forEach(t => t.stop()); const sr = c.sampleRate; c.close(); if (talk < 3 || state !== 'ask') return finish(); live && live('Understanding your question'); const k = sr / 16000, all = new Float32Array(buf.reduce((a, b) => a + b.length, 0)); let o = 0; buf.forEach(b => { all.set(b, o); o += b.length; }); const m = Math.floor(all.length / k), d = new DataView(new ArrayBuffer(44 + m * 2)), w = (p, t) => [...t].forEach((h, i) => d.setUint8(p + i, h.charCodeAt(0))); w(0, 'RIFF'); d.setUint32(4, 36 + m * 2, true); w(8, 'WAVEfmt '); d.setUint32(16, 16, true); d.setUint16(20, 1, true); d.setUint16(22, 1, true); d.setUint32(24, 16000, true); d.setUint32(28, 32000, true); d.setUint16(32, 2, true); d.setUint16(34, 16, true); w(36, 'data'); d.setUint32(40, m * 2, true); for (let i = 0; i < m; i++) d.setInt16(44 + i * 2, Math.max(-1, Math.min(1, all[Math.floor(i * k)])) * 32767, true);
      const f = new FileReader(); f.onload = async () => { try { txt = (await api('hear', { audio: f.result })).text; } catch (e) { toast(e.message, true); } finish(); }; f.readAsDataURL(new Blob([d], { type: 'audio/wav' })); };
    n.onaudioprocess = e => { const x = e.inputBuffer.getChannelData(0); buf.push(new Float32Array(x)); const l = Math.sqrt(x.reduce((a, b) => a + b * b, 0) / x.length), dt = x.length / c.sampleRate; if (l > .014) { talk++; still = 0; } else still += dt; if (talk > 2 && still > 1.7 || Date.now() - t0 > 30000 || !talk && Date.now() - t0 > 12000) stop(); };
    src.connect(n); n.connect(c.destination); rec = stop;
  }
  E.start = () => { if (broken) { toast('The word "Wait" needs Chrome or Edge. Press Speak in the chat, or type.', true); return; } on = true; state = 'hot'; open(); flag(); };
  E.off = () => { on = false; state = 'hot'; clearTimeout(quiet); clearTimeout(first); res = live = null; const x = r; r = null; if (x) { x.onresult = x.onend = x.onerror = null; try { x.abort(); } catch (e) { } } if (rec) rec(); flag(); };
  E.ask = (rest, f, l, ms) => { clearTimeout(quiet); clearTimeout(first); state = 'ask'; res = f; live = l; txt = ''; pre = rest || ''; from = seen; flag(); if (broken) record(); else { open(); if (pre) { txt = pre; live(pre); quiet = setTimeout(finish, 2300); } else first = setTimeout(finish, ms); } };
  E.mode = m => { if (m === 'hot' && state === 'ask') { state = 'hot'; clearTimeout(quiet); clearTimeout(first); res = live = null; txt = pre = ''; from = seen; } if (!on && r) { const x = r; r = null; x.onend = x.onresult = x.onerror = null; try { x.abort(); } catch (e) { } } flag(); };
  E.done = () => rec ? rec() : finish();
  E.setLang = l => { E.lang = l; mem.set('e3d_ear', l); if (r) { const x = r; r = null; x.onend = x.onresult = x.onerror = null; try { x.abort(); } catch (e) { } if (on || state === 'ask') setTimeout(open, 200); } };
  flag(); return E;
}
{ const h = $('header .sp'); if (h) { h.insertAdjacentHTML('afterend', autoNext.html); autoNext.bind(); } }
