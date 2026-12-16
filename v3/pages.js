/* The story under each project, and the essays, which open in the light of the doorway.

   A STORY has four parts: the problem, the one hard decision, my part, the result. Everything in here can be checked: in the
   repositories, on the live sites or in the write-ups. To add one, copy a block and put a real picture at /v3/img/real/<id>.webp.
   AN ESSAY is its exact text in essays/<slug>.html and one line in TEXT: title, line under it, date, minutes, where it was first published. */
const STORY = {
  cue: { alt: 'Cue opened out, showing music, a coding session, to-dos and a timer on sample data',
    problem: 'Coding agents stop and ask for permission, usually behind the window you are working in. Cue puts the question at the top of the screen, where one click answers it.',
    decision: 'What to do when nobody answers. If Cue is closed, its relay steps aside and the agent carries on as before. If Cue is open, nothing gets through without your click.',
    mine: 'I design and build Cue, from Tock to the Rust relay that talks to each agent. The code is on GitHub under MIT, with notices for the parts I did not write.',
    result: 'It works with eleven coding agents and speaks ten languages. It is free, has no telemetry, and keeps your keys in the Windows Credential Manager.' },
  ravel: { alt: 'The Ravel website, with open tabs grouped into four threads',
    problem: 'Closing a tab feels like losing it, so tabs pile up. Ravel groups them into threads and notices which ones have gone quiet.',
    decision: 'Ravel never closes a tab by itself. It tells you how hard the page would be to find again, keeps the way back, and leaves the choice to you.',
    mine: 'Ravel is my own product, an extension in TypeScript for Chrome, Edge and Brave. It makes no network requests, so your tabs never leave your device.',
    result: 'It is free to download. Every thread you close stays searchable, so you can pull it back when you need it.' },
  adyu: { alt: 'Adyu, with two finished signatures',
    problem: 'An email signature has to survive Gmail, Outlook and Apple Mail, with images switched off and dark mode switched on. Most people will not build that by hand.',
    decision: 'Real text instead of a picture. Every design is made of email-safe tables and stays under 10 KB, so it still shows when images are blocked.',
    mine: 'Adyu is my own product. The studio, the photo cutout that runs in your browser and the one-click Gmail install are all on the live site to try.',
    result: '431 designs, live now. It is free with a small Made with Adyu mark, or one payment removes the mark for good.' },
  provenant: { alt: 'The Provenant website, with a denied stamp across the name',
    problem: 'AI agents read emails and web pages, then act with real tools. A line hidden in a page can tell an agent to send your files away, and the agent may obey.',
    decision: 'We kept AI out of the decision. The text that fools an agent can fool an AI judge too, so plain code answers every time: allow, deny, or ask a person.',
    mine: 'Built with Team Parivartan for PARALLAX 2026. I keep the repository, and in our presentation the live demo and the evaluation were my part.',
    result: 'Contained all 231 attacks in our own test set and blocked none of 53 legitimate actions. One round was written to break our own guard. It found 41 gaps, and we fixed them all.' },
  aeris: { alt: 'The Aeris website, with the form that starts an investigation',
    problem: 'Satellite images are easy to get and hard to use. I wanted to pick a place and learn what changed there, when, and whether it matters.',
    decision: 'A difference between two images does not mean something happened. When Aeris cannot find two clean observations, it reports insufficient evidence instead of guessing.',
    mine: 'I designed and built the pipeline: finding the imagery, lining it up, detecting change, the map you work in, and the tests behind it.',
    result: 'Choose an area, two dates and a question such as deforestation or flooding. You get the affected area, a confidence score and a PDF report you can trace to its source.' },
  neuraspace: { alt: 'NeuraSpace, a field of stars with a search box',
    problem: 'Most interfaces sit still until you click something. I wanted one that behaves like a place, where the whole screen answers to what you do.',
    decision: 'Taking things out. Some effects looked good alone and poor together, others cost too much to run. I removed them and cut how many things move at once.',
    mine: 'I designed and developed it, from the React layer to the motion system and the way the field follows your pointer.',
    result: 'It is live at neuraspace.online. Fewer moving parts made the transitions smoother, and the screen still feels full.' },
  nirvah: { alt: 'The Nirvah website, with buttons for givers and NGOs',
    problem: 'People have food, clothing and supplies to give, and NGOs nearby could use them. Between the two I found a surprising amount of friction.',
    decision: 'Who gets to say it arrived. Only the NGO that claimed a donation can mark it delivered, and only the giver can acknowledge it. The server enforces both.',
    mine: 'I designed and built the whole stack: the React site, the Express and PostgreSQL backend, sign-in, roles and email verification.',
    result: 'A donation goes from listed to claimed, delivered and acknowledged, and the giver can follow it. It is live, and free for givers and NGOs.' },
  outreachos: { alt: 'The About page inside OutreachOS',
    problem: 'Reaching founders means finding them, writing something worth reading to each one, and remembering who replied. OutreachOS is mission control for one person doing all of it.',
    decision: 'It holds every send until I approve it. Daily caps and cooldowns set the pace, so nobody gets flooded.',
    mine: 'I built it as a self-hosted tool around Gmail: finding contacts, drafting, the review queue, sending, and sorting the replies.',
    result: 'It runs at outreach.de5.net and covers the whole loop, from a blank contact list to a tracked reply.' },
  console: { alt: 'The terminal portfolio that came before this site',
    problem: 'Most portfolios are websites. I wanted mine to be a system you explore, one that shows how I think.',
    decision: 'No frameworks and no templates. I wrote it in plain HTML, CSS and JavaScript because I wanted to understand every layer.',
    mine: 'All of it: the command line, the reader that opens writing inside the site, the themes, and a way to click through it for people who do not type.',
    result: 'It ran mithunsidhaarth.in until this version took over, and it still works at /v2/. It gave me the confidence to build from scratch.' }
};
const TEXT = {
  "grief-is-just-perfume": ["grief is just perfume", "I learned that love is just grief with somebody’s perfume on it.", "11 June 2026", 2, "https://mithunsidhaarth.substack.com/p/grief-is-just-perfume"],
  "on-lighthouses": ["on lighthouses.", "the ship that never came", "12 June 2026", 3, "https://mithunsidhaarth.substack.com/p/on-lighthouses"],
  "the-bus-never-came-again": ["the bus never came again", "the winner takes it all.", "12 June 2026", 4, "https://mithunsidhaarth.substack.com/p/the-bus-never-came-again"],
  "god-tobacco-and-ash": ["god, tobacco and ash", "where does sacred begin?", "12 June 2026", 2, "https://mithunsidhaarth.substack.com/p/god-tobacco-and-ash"],
  "did-i-love-her-once-before": ["did i love her once before ?", "in a past life", "14 June 2026", 3, "https://mithunsidhaarth.substack.com/p/did-i-love-her-once-before"],
  "what-if-god-is-forgetting-us": ["what if god is forgetting us?", "or did he even know me to begin with", "12 June 2026", 4, "https://mithunsidhaarth.substack.com/p/what-if-god-is-forgetting-us"],
  "push-me-to-the-sidewalk": ["push me to the sidewalk", "will you, god?", "12 June 2026", 1, "https://mithunsidhaarth.substack.com/p/push-me-to-the-sidewalk"],
  "fed-on-time": ["fed on time", "and loved, allegedly", "11 June 2026", 4, "https://mithunsidhaarth.substack.com/p/fed-on-time"],
  "just-one-more-day": ["just one more day...", "the extra plate at the dinner table...", "12 June 2026", 6, "https://mithunsidhaarth.substack.com/p/just-one-more-day"],
  "i-thought-i-had-more-time": ["i thought i had more time..", "i cannot remember when i started dying.", "21 June 2026", 3, "https://mithunsidhaarth.substack.com/p/i-thought-i-had-more-time"],
  "before-i-forgive-god-part-i": ["before i forgive god (part I)", "pilgrimage", "6 July 2026", 5, "https://mithunsidhaarth.substack.com/p/before-i-forgive-god-part-i"],
  "after-becoming-everyone": ["after becoming everyone", "there was nobody left to become but myself", "14 August 2026", 3, "https://mithunsidhaarth.substack.com/p/after-becoming-everyone"],
  "entry-15-7-2026": ["entry - 15/7/2026", "today, again", "16 July 2026", 2, "https://mithunsidhaarth.substack.com/p/entry-1572026"],
  "malware-detection": ["A Survey of Malware Detection Using Deep Learning", "My notes on a survey paper by Ahmed Bensaouda, Jugal Kalita and Mahmoud Bensaouda", "Updated 9 August 2026", 4, "https://methxd.hashnode.dev/a-survey-of-malware-detection-using-deep-learning-explained-with-reflections"]
};
const TEXTS = '/v3/essays/', READ = 'writings/';

/* A is what app.js hands over. RD is the only thing both sides write: which essay is open, how far the camera is in, how far you have read. */
window.PAGES = (A) => {
  const { $, RD, RM, tween, wait, E, mix, clamp, body, root } = A;

  /* ---- the story ---- */
  const st = $('#story');
  function story(id, name) {
    const s = STORY[id]; st.hidden = !s; if (!s) return;
    const part = (c, h, t) => `<p class="${c}"><strong>${h}</strong> ${t}</p>`;
    st.innerHTML = `<h3><button type="button">How ${name} was made<i class="cur" aria-hidden="true"></i></button></h3><div class="tale">${part('why', 'The problem.', s.problem)}${part('hard', 'The hard decision.', s.decision)}${part('mine', 'My part.', s.mine)}<div class="rest"><img src="/v3/img/real/${id}.webp" alt="${s.alt}" loading="lazy" decoding="async">${part('fin', 'The result.', s.result)}</div></div>`;
    $('h3 button', st).onclick = () => $('#room').scrollTo({ top: st.offsetTop, behavior: RM ? 'auto' : 'smooth' });
  }

  /* ---- the reader ---- */
  const el = document.createElement('div'); el.id = 'reader'; el.hidden = true; el.setAttribute('role', 'dialog'); el.setAttribute('aria-modal', 'true'); el.setAttribute('aria-labelledby', 'rdt');
  el.innerHTML = '<div id="light" aria-hidden="true"></div><div id="rdscroll"><article><header><h1 id="rdt" tabindex="-1"></h1><p id="rds"></p><p id="rdd"></p></header><div id="rdb"></div><footer></footer></article></div><button id="rdx" type="button">Close<kbd>Esc</kbd></button><b id="rdc" aria-hidden="true"></b>';
  $('#room').after(el);
  const sc = $('#rdscroll'), art = $('article', el), lit = $('#light'), cu = $('#rdc'), got = {};
  const slugOf = (it) => it.slug || it.url.replace(/\/$/, '').split('/').pop(), list = A.items.map((it) => ({ ...it, slug: it.note ? 'malware-detection' : slugOf(it) })), at = (s) => list.findIndex((l) => l.slug === s);
  const text = (s) => got[s] ||= fetch(TEXTS + s + '.html').then((r) => { if (!r.ok) throw 0; return r.text(); }).catch(() => { delete got[s]; return null; });
  const keep = (s, v) => { try { v === undefined || localStorage.setItem('read:' + s, v); return +localStorage.getItem('read:' + s) || 0; } catch { return 0; } };

  /* where the camera ends up: close to the doorway, with him under it and the light opening to the right. On a phone the light comes up from the water. */
  const D = { l: .4445, r: .5555, t: .2412, b: .6697, feet: .945 };
  const bar = () => $('#bar').offsetHeight;
  function frame(W, H) {
    const p = W / H < .95, hh = H - bar();
    if (p) { const w = W * .46 / (D.r - D.l), h = w / 1.6, b = hh * .30; return { w, h, x: W / 2 - .5 * w, y: b - D.b * h, page: 0, door: b, top: Math.min(hh * .72, b + (D.feet - D.b) * h + 6) }; }
    const dw = clamp(W * .165, 120, 330), w = Math.max(dw / (D.r - D.l), W * 1.02), h = w / 1.6, b = Math.min(hh - (D.feet - D.b) * h, hh * .62), px = Math.max((D.r - D.l) * w + 6, W * .285); return { w, h, x: Math.min(0, px - D.r * w), y: b - D.b * h, page: px, door: b, top: 0 };
  }
  function dolly(S, W, H) { // called every frame while the camera is on its way in
    const f = frame(W, H), k = RD.k, w0 = S.size[0] * W, h0 = S.size[1] * H, cx = (D.l + D.r) / 2, cy = (D.t + D.b) / 2, w = Math.exp(mix(Math.log(w0), Math.log(f.w), k)), h = w * h0 / w0, g = w / w0, t = f.w === w0 ? k : (g - 1) / (f.w / w0 - 1 || 1);
    const x = mix(S.off[0] * W + cx * w0, f.x + cx * f.w, t), y = mix(S.off[1] * H + cy * h0, f.y + cy * f.h, t); S.off[0] = (x - cx * w) / W; S.off[1] = (y - cy * h) / H; S.size[0] = w / W; S.size[1] = h / H;
  }
  function size() { const f = frame(innerWidth, innerHeight); el.style.setProperty('--page', f.page + 'px'); el.style.setProperty('--door', f.door + 'px'); el.style.setProperty('--top', f.top + 'px'); }
  addEventListener('resize', () => { if (RD.on) { size(); read(); } });

  function read() { const m = sc.scrollHeight - sc.clientHeight, p = m > 4 ? clamp(sc.scrollTop / m) : 0; RD.p = p; cu.style.transform = `translateY(${(p * (sc.clientHeight - cu.offsetHeight - 24) + 12).toFixed(1)}px)`; return p; }
  let saveT, lastY = 0; sc.addEventListener('scroll', () => { const p = read(), y = sc.scrollTop; if (Math.abs(y - lastY) > 6) { el.classList.toggle('down', y > lastY && y > 120); lastY = y; } if (!RD.on || RD.busy) return; clearTimeout(saveT); const s = RD.on; saveT = setTimeout(() => keep(s, p > .97 ? 0 : p.toFixed(4)), 160); }, { passive: true });

  async function fill(s) {
    const n = at(s), it = list[n], m = TEXT[s] || [it.name, '', '', 0, it.url], nx = list[(n + 1) % list.length], pv = list[(n + list.length - 1) % list.length];
    const h = await text(s); $('#rdt').textContent = m[0]; $('#rds').textContent = m[1]; $('#rdd').textContent = m[3] ? `${m[2]}, about ${m[3]} ${m[3] === 1 ? 'minute' : 'minutes'}` : m[2]; art.classList.toggle('notes', s === 'malware-detection');
    $('#rdb').innerHTML = h ?? `<p>The text did not load. <a href="${it.url}">Open it on its own page</a>.</p>`;
    $('footer', el).innerHTML = `<a class="nx" href="#${READ + nx.slug}"><small>Next</small>${nx.name}</a><a class="pv" href="#${READ + pv.slug}"><small>Previous</small>${pv.name}</a><p><a href="${m[4]}">First published on ${m[4].includes('hashnode') ? 'Hashnode' : 'Substack'}</a><button type="button">Back to the doorway</button></p>`;
    $('footer button', el).onclick = out; const r = keep(s); sc.scrollTop = r ? r * (sc.scrollHeight - sc.clientHeight) : 0; read(); document.title = `${it.name}, Mithun Sidhaarth`; text(nx.slug);
  }
  const base = document.title, out = () => { location.hash = 'writings'; }; $('#rdx').onclick = out;
  const an = (e, k, ms, delay = 0, easing = 'cubic-bezier(.16,1,.3,1)') => e.animate(k, { duration: RM ? 1 : ms, delay: RM ? 0 : delay, easing, fill: 'both' });
  const rise = (delay) => { an(art, [{ opacity: 0, transform: 'translateY(90px)' }, { opacity: 1, transform: 'none' }], 1100, delay).finished.then((a) => a.cancel()).catch(() => {}); };

  async function open(s) {
    const n = at(s); if (n < 0) { location.hash = 'writings'; return; } if (RD.on === s || RD.busy) return; RD.busy = true; A.finishBoot();
    if (RD.on) { // page to page: the light stays, the words change
      await an(art, [{ opacity: 1, transform: 'none' }, { opacity: 0, transform: 'translateY(-36px)' }], 240, 0, 'cubic-bezier(.5,0,.9,.4)').finished; RD.n = n; RD.on = s; A.setSel(n); await fill(s); art.getAnimations().forEach((a) => a.cancel()); rise(0); A.crumbs(); $('#rdt').focus({ preventScroll: true }); RD.busy = false; return;
    }
    text(s); if (A.cur !== 3 || A.moving) { const t = performance.now(); if (A.cur !== 3) await A.go(3); while ((A.cur !== 3 || A.moving) && performance.now() - t < 9000) await wait(50); }
    RD.n = n; RD.on = s; A.setSel(n); body.classList.remove('wet'); body.classList.add('reading'); A.crumbs(); size();
    const cam = A.G ? tween(1700, (k) => { RD.k = k; }, E.io) : 0; if (A.G) await wait(1100); el.hidden = false; art.style.opacity = 0; await fill(s); art.style.opacity = '';
    const phone = lit.offsetTop > 0 || A.phone(); if (!RM) { if (!phone) an(lit, [{ clipPath: 'inset(0 100% 0 0)' }, { clipPath: 'inset(0 -80px 0 -80px)' }], 1000, 0, 'cubic-bezier(.7,0,.2,1)'); an(cu, [{ opacity: 0 }, { opacity: 1 }], 500, 700); an($('#rdx'), [{ opacity: 0 }, { opacity: 1 }], 500, 800); }
    rise(phone ? 0 : 420); $('#rdt').focus({ preventScroll: true }); await cam; RD.busy = false;
  }
  async function close() {
    if (!RD.on) return; while (RD.busy) await wait(40); RD.busy = true; const n = RD.n; document.title = base;
    if (!RM) { await an(art, [{ opacity: 1, transform: 'none' }, { opacity: 0, transform: 'translateY(50px)' }], 260, 0, 'cubic-bezier(.5,0,.9,.4)').finished; if (!A.phone()) an(lit, [{ clipPath: 'inset(0 -80px 0 -80px)' }, { clipPath: 'inset(0 100% 0 0)' }], 560, 0, 'cubic-bezier(.7,0,.2,1)'); an(cu, [{ opacity: 1 }, { opacity: 0 }], 200); }
    if (A.G) { const c = tween(1300, (k) => { RD.k = 1 - k; }, E.io); await wait(560); el.hidden = true; await c; } el.hidden = true; [art, lit, cu].forEach((e) => e.getAnimations().forEach((a) => a.cancel())); $('#rdb').textContent = ''; RD.k = 0; RD.on = null; RD.p = 0; RD.busy = false; body.classList.remove('reading'); A.crumbs();
    const l = document.querySelectorAll('#writings .list a')[n]; if (l && !A.phone()) try { l.focus({ preventScroll: true }); } catch {}
  }

  /* a plain click opens it here; a new-tab click still gets its own page */
  $('#writings').addEventListener('click', (e) => { const a = e.target.closest('.list a'); if (!a || e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; const i = list.findIndex((l) => l.url === a.href); if (i < 0) return; e.preventDefault(); location.hash = READ + list[i].slug; });
  addEventListener('keydown', (e) => { if (!RD.on || RD.busy || e.metaKey || e.ctrlKey || e.altKey || document.querySelector('dialog[open]')) return; const n = at(RD.on), go = e.key === 'ArrowRight' ? n + 1 : e.key === 'ArrowLeft' ? n - 1 : null; if (go !== null) { e.preventDefault(); location.hash = READ + list[(go + list.length) % list.length].slug; } else if (e.key === 'Escape') { e.preventDefault(); out(); } else if (['ArrowDown', 'ArrowUp', 'PageDown', 'PageUp', ' ', 'Home', 'End'].includes(e.key) && !el.contains(document.activeElement)) { $('#rdt').focus({ preventScroll: true }); } });
  return { story, open, close, dolly, is: (h) => h.startsWith(READ), slug: (h) => h.slice(READ.length), hash: (it) => '#' + READ + list.find((l) => l.url === it.url).slug };
};
