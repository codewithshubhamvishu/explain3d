'use strict';
// The shared version. Loaded before app.js: progress and scores of a guest stay in the guest's own browser, and everything that belongs to the owner is hidden.
(() => {
  const K = 'e3d_guest', real = window.fetch.bind(window), get = () => { let g = {}; try { g = JSON.parse(localStorage.getItem(K)) || {}; } catch (e) { } return { watched: {}, topics: {}, ...g }; }, put = g => { try { localStorage.setItem(K, JSON.stringify(g)); } catch (e) { } };
  const pct = w => { const p = w && w.n ? 100 * (w.lines || []).length / w.n : 0; return p >= 90 ? 100 : Math.floor(p); }, json = (v, status = 200) => new Response(JSON.stringify(v), { status, headers: { 'Content-Type': 'application/json' } });
  function watched(b) {
    const g = get(); let w = g.watched[b.id] || {};
    if (typeof b.done === 'boolean') w = b.done ? { n: 1, lines: [0] } : {}; else if (pct(w) < 100) w = { n: b.n, lines: [...new Set([...(w.n === b.n ? w.lines || [] : []), ...b.lines])].filter(i => i >= 0 && i < b.n) };
    g.watched[b.id] = w; put(g); return { id: b.id, seen: pct(w) };
  }
  window.fetch = async (url, o) => {
    if (typeof url !== 'string' || !url.startsWith('/api/')) return real(url, o);
    const p = url.slice(5), b = JSON.parse(o && o.body || '{}'); if (p === 'watched') return json(watched(b)); if (p === 'say') return json({ error: 'No voice' }, 400);
    let r; try { r = await real(url, o); } catch (e) { return json({ error: 'The computer that shares these lessons is not online. Please try again later.' }, 503); }
    if (r.status === 401) { location.replace('/'); return new Promise(() => { }); }
    if (!(r.headers.get('Content-Type') || '').includes('json')) return json({ error: 'The computer that shares these lessons is not online. Please try again later.' }, 503);
    if (r.ok && p === 'course') { const c = await r.json(), g = get(); c.modules.forEach(m => m.seen = pct(g.watched[m.id])); c.progress = { topics: g.topics, watched: g.watched }; return json(c); }
    if (r.ok && p === 'assess' && Array.isArray(b.answers)) { const c = await r.json(), g = get(), t = g.topics[b.id] || { best: 0, n: 0 }; g.topics[b.id] = { best: Math.max(t.best, c.score), last: c.score, n: t.n + 1, t: Date.now() / 1000 }; put(g); return json(c); }
    return r;
  };
  const s = document.createElement('style'); s.textContent = '#logBtn,#setBtn,#crs~*,[data-o2],[data-one],[data-mk],#tm,#main .row:has(>#qz),#mi,label[for=sl],#sl,#wk,.lbr{display:none!important}'; document.head.append(s); document.title = 'Explain3D';
  // there is no project page for guests: after the player closes, the course list comes back
  window.guestReady = () => { let busy = false; const as = window.assessment; window.assessment = id => { busy = true; setTimeout(() => busy = false, 50); return as(id); }; const lo = window.labOpen; window.labOpen = (...a) => { busy = true; setTimeout(() => busy = false, 50); return lo(...a); }; window.show = () => { clearTimeout(poll); setTimeout(() => { if ($('#play').hidden && !busy) go(null, home); }); }; };
})();
