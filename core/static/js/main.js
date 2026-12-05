const $ = s => document.querySelector(s), $$ = s => document.querySelectorAll(s);
const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
const fmt = n => Math.round(n).toLocaleString('ru-RU');

/* header shadow */
const hd = $('#hd');
if (hd) addEventListener('scroll', () => hd.classList.toggle('scrolled', scrollY > 10), { passive: true });

/* burger */
const burger = $('#burger'), mnav = $('#mnav');
if (burger) {
  burger.addEventListener('click', () => {
    const open = burger.classList.toggle('open');
    mnav.classList.toggle('open', open);
    burger.setAttribute('aria-expanded', open);
  });
  mnav.querySelectorAll('a').forEach(a => a.addEventListener('click', () => {
    burger.classList.remove('open'); mnav.classList.remove('open');
    burger.setAttribute('aria-expanded', false);
  }));
}

/* modal */
const modal = $('#modal');
function openModal() { modal.classList.add('open'); document.body.style.overflow = 'hidden'; }
function closeModal() { modal.classList.remove('open'); document.body.style.overflow = ''; }
$$('[data-modal-open]').forEach(b => b.addEventListener('click', openModal));
$$('[data-modal-close]').forEach(b => b.addEventListener('click', closeModal));
if (modal) modal.addEventListener('click', e => { if (e.target === modal) closeModal(); });

/* callback forms */
function getCookie(n) { const m = document.cookie.match(new RegExp('(^| )' + n + '=([^;]+)')); return m ? decodeURIComponent(m[2]) : null; }
document.querySelectorAll('input[name="phone"]').forEach(input => {
  const format = d => {
    let out = '+375';
    if (d.length > 0) out += ' ' + d.slice(0, 2);
    if (d.length > 2) out += ' ' + d.slice(2, 5);
    if (d.length > 5) out += ' ' + d.slice(5, 7);
    if (d.length > 7) out += ' ' + d.slice(7, 9);
    return out;
  };
  input.addEventListener('input', function () {
    let d = this.value.replace(/\D/g, '');
    if (d.startsWith('375')) d = d.slice(3);
    this.value = format(d.slice(0, 9));
  });
  input.addEventListener('focus', function () {
    if (!this.value) this.value = '+375 ';
  });
  input.addEventListener('keydown', function (e) {
    if (e.key === 'Backspace' && this.value.length <= 6) e.preventDefault();
  });
});
$$('form.callback-form').forEach(form => {
  form.addEventListener('submit', async e => {
    e.preventDefault();
    const ph = form.querySelector('[name=phone]');
    if (ph && ph.value.replace(/\D/g, '').length < 12) {
      ph.classList.add('err'); ph.focus();
      setTimeout(() => ph.classList.remove('err'), 600); return;
    }
    const btn = form.querySelector('button[type=submit]'); btn.disabled = true;
    const st = form.querySelector('.form-status');
    try {
      const r = await fetch('/callback/', {
        method: 'POST',
        headers: { 'X-CSRFToken': getCookie('csrftoken') },
        body: new FormData(form),
      });
      const j = await r.json();
      if (j.ok) {
        const ok = form.parentElement.querySelector('.form-ok');
        if (ok) { form.style.display = 'none'; ok.hidden = false; }
        else { if (st) { st.textContent = 'Спасибо! Заявка принята — скоро перезвоним.'; st.className = 'form-status ok'; } form.reset(); }
      } else if (st) { st.textContent = j.error || 'Проверьте номер телефона.'; st.className = 'form-status err'; }
    } catch {
      if (st) { st.textContent = 'Ошибка отправки. Позвоните нам напрямую.'; st.className = 'form-status err'; }
    }
    btn.disabled = false;
  });
});

/* reveal + counters */
function runCount(el) {
  if (el.dataset.done) return; el.dataset.done = 1;
  const end = +el.dataset.count;
  if (reduced) { el.textContent = end.toLocaleString('ru-RU'); return; }
  const t0 = performance.now(), dur = 1300;
  (function tick(t) {
    const p = Math.min((t - t0) / dur, 1), e = 1 - Math.pow(1 - p, 3);
    el.textContent = Math.round(end * e).toLocaleString('ru-RU');
    if (p < 1) requestAnimationFrame(tick);
  })(t0);
}
const io = new IntersectionObserver(es => es.forEach(e => {
  if (e.isIntersecting) {
    e.target.classList.add('on');
    e.target.querySelectorAll('[data-count]').forEach(runCount);
    io.unobserve(e.target);
  }
}), { threshold: .16 });
$$('.rv').forEach(el => io.observe(el));

/* before / after */
const ba = $('#ba'), handle = $('#baHandle');
if (ba) {
  let pos = 50;
  const setPos = p => {
    pos = Math.max(4, Math.min(96, p));
    ba.style.setProperty('--pos', pos + '%');
    handle.setAttribute('aria-valuenow', Math.round(pos));
  };
  const drag = e => { const r = ba.getBoundingClientRect(); setPos((e.clientX - r.left) / r.width * 100); };
  ba.addEventListener('pointerdown', e => { ba.setPointerCapture(e.pointerId); drag(e); });
  ba.addEventListener('pointermove', e => { if (e.buttons) drag(e); });
  handle.addEventListener('keydown', e => {
    if (e.key === 'ArrowLeft') { setPos(pos - 4); e.preventDefault(); }
    if (e.key === 'ArrowRight') { setPos(pos + 4); e.preventDefault(); }
  });
  setPos(50);
}

/* ========== КАЛЬКУЛЯТОР: начало ========== */
const calcSec = $('#calc');
if (calcSec) {
  const data = JSON.parse(document.getElementById('calc-data').textContent);
  const len = $('#len'), lenOut = $('#lenOut'), res = $('#calcRes');
  const workBox = $('#works'), glazBox = $('#glaz'), optBox = $('#opts');
  const estHead = $('#estHead'), estWork = $('#estWork'), estBase = $('#estBase'), estOpts = $('#estOpts'), estTotal = $('#estTotal');

  let curWorks = [], curGlaz = [], curOpts = [];
  let workSelName = null, glazSelName = null;
  const optSel = new Set();
  const FORBIDDEN_WITH_FRENCH = ['наружная обшивка', 'вынос рамы наружу', 'укрепление под раму'];

  function render(t) {
    const rows = t === 'balcon' ? data.balcon : data.loggia;
    curWorks = rows.filter(r => r.type === 'work');
    curGlaz = rows.filter(r => r.type === 'glazing');
    curOpts = rows.filter(r => r.type === 'extra')
                  .map(r => ({name: r.name, base: r.base, per_m: r.per_m, kind: 'work'}))
                  .concat(data.extras.map(e => ({name: e.name, price: e.price, kind: 'extra'})));

    if (!curWorks.some(w => w.name === workSelName)) workSelName = curWorks.length ? curWorks[0].name : null;
    if (!curGlaz.some(g => g.name === glazSelName)) glazSelName = null;

    workBox.innerHTML = '';
    curWorks.forEach((w, i) => {
      const lab = document.createElement('label');
      lab.className = 'opt';
      lab.innerHTML = `<input type="checkbox" data-w="${i}" ${w.name === workSelName ? 'checked' : ''}><span>${w.name}</span>`;
      workBox.appendChild(lab);
    });

    glazBox.innerHTML = '';
    curGlaz.forEach((g, i) => {
      const lab = document.createElement('label');
      lab.className = 'opt';
      lab.innerHTML = `<input type="checkbox" data-g="${i}" ${g.name === glazSelName ? 'checked' : ''}><span>${g.name}</span>`;
      glazBox.appendChild(lab);
    });

    optBox.innerHTML = '';
    curOpts.forEach((o, i) => {
      const lab = document.createElement('label');
      lab.className = 'opt';
      lab.innerHTML = `<input type="checkbox" data-o="${i}" ${optSel.has(o.name) ? 'checked' : ''}><span>${o.name}</span>`;
      optBox.appendChild(lab);
    });
  }

  function calc() {
    const L = parseFloat(len.value);
    const t = document.querySelector('input[name=ctype]:checked').value;
    const wSel = workBox.querySelector('input:checked');
    const w = wSel ? curWorks[+wSel.dataset.w] : null;
    const gSel = glazBox.querySelector('input:checked');
    const g = gSel ? curGlaz[+gSel.dataset.g] : null;
    const workCost = w ? Math.round((w.base + w.per_m * (L - 3)) / 10) * 10 : 0;
    const glazCost = g ? Math.round((g.base + g.per_m * (L - 3)) / 10) * 10 : 0;
    let sum = workCost + glazCost;
    const lines = [];
    if (g) lines.push([g.name, glazCost]);
    optBox.querySelectorAll('input:checked').forEach(ch => {
      const o = curOpts[+ch.dataset.o];
      const cost = o.kind === 'work' ? Math.round((o.base + o.per_m * (L - 3)) / 10) * 10 : o.price;
      sum += cost;
      lines.push([o.name, cost]);
    });
    sum = Math.round(sum / 10) * 10;

    lenOut.textContent = L.toFixed(1).replace('.', ',') + ' м';
    res.textContent = '≈ ' + fmt(sum) + ' BYN';
    res.classList.remove('bump'); void res.offsetWidth; res.classList.add('bump');

    estHead.textContent = (t === 'balcon' ? 'Балкон' : 'Лоджия') + ' · ' + L.toFixed(1).replace('.', ',') + ' м';
    estWork.textContent = w ? w.name : 'Выберите вид отделки';
    estBase.textContent = fmt(workCost);
    estOpts.innerHTML = lines.map(([n, c]) =>
      `<div class="prow"><span>${n}</span><span class="v">+${fmt(c)}</span></div>`).join('');
    estTotal.textContent = 'от ' + fmt(sum) + ' BYN';
  }

  len.addEventListener('input', calc);

  optBox.addEventListener('change', e => {
    const ch = e.target;
    if (ch.checked) {
      const name = curOpts[+ch.dataset.o].name.toLowerCase();
      if (FORBIDDEN_WITH_FRENCH.includes(name)) {
        glazBox.querySelectorAll('input:checked').forEach(c => {
          if (curGlaz[+c.dataset.g].name.toLowerCase().includes('французские')) c.checked = false;
        });
        const gs = glazBox.querySelector('input:checked');
        glazSelName = gs ? curGlaz[+gs.dataset.g].name : null;
      }
    }
    optSel.clear();
    optBox.querySelectorAll('input:checked').forEach(c => optSel.add(curOpts[+c.dataset.o].name));
    calc();
  });

  workBox.addEventListener('change', e => {
    const ch = e.target;
    if (ch.checked) workBox.querySelectorAll('input:checked').forEach(o => { if (o !== ch) o.checked = false; });
    const s = workBox.querySelector('input:checked');
    workSelName = s ? curWorks[+s.dataset.w].name : null;
    calc();
  });

  glazBox.addEventListener('change', e => {
    const ch = e.target;
    if (ch.checked) glazBox.querySelectorAll('input:checked').forEach(o => { if (o !== ch) o.checked = false; });
    const s = glazBox.querySelector('input:checked');
    glazSelName = s ? curGlaz[+s.dataset.g].name : null;
    if (glazSelName && glazSelName.toLowerCase().includes('французские')) {
      optBox.querySelectorAll('input:checked').forEach(c => {
        if (FORBIDDEN_WITH_FRENCH.includes(curOpts[+c.dataset.o].name.toLowerCase())) c.checked = false;
      });
      optSel.clear();
      optBox.querySelectorAll('input:checked').forEach(c => optSel.add(curOpts[+c.dataset.o].name));
    }
    calc();
  });

  $$('input[name=ctype]').forEach(i => i.addEventListener('change', () => { render(i.value); calc(); }));

  render('balcon');
  calc();

  $('#calcFix').addEventListener('click', () => {
    const ta = document.querySelector('#modal textarea[name=comment]');
    if (ta) ta.value = 'Расчёт с сайта: ' + estHead.textContent + ', ' + estWork.textContent + '; итого ≈ ' + estTotal.textContent.replace('от ', '');
  });
}
/* ========== КАЛЬКУЛЯТОР: конец ========== */

/* ползунок длины на странице цен */
const priceLen = $('#priceLen');
if (priceLen) {
  const priceOut = $('#priceLenOut');
  const updPrices = () => {
    const L = parseFloat(priceLen.value);
    priceOut.textContent = L.toFixed(1).replace('.', ',') + ' м';
    document.querySelectorAll('.dyn').forEach(el => {
      const p = Math.round((+el.dataset.base + +el.dataset.perm * (L - 3)) / 10) * 10;
      el.textContent = 'от ' + fmt(p) + ' BYN';
    });
  };
  priceLen.addEventListener('input', updPrices);
  updPrices();
}

/* бейдж приклеиваем к последнему слову названия */
document.querySelectorAll('.price-badge').forEach(b => {
  const parent = b.parentElement;
  const node = b.previousSibling;
  if (!node || node.nodeType !== 3) return;
  const text = node.textContent;
  const m = text.match(/\S+\s*$/);
  if (!m) return;
  node.textContent = text.slice(0, text.length - m[0].length);
  const wrap = document.createElement('span');
  wrap.style.whiteSpace = 'nowrap';
  parent.insertBefore(wrap, b);
  wrap.appendChild(document.createTextNode(m[0]));
  wrap.appendChild(b);
});

/* accordion */
$$('.qa button').forEach(b => b.addEventListener('click', () => {
  const qa = b.parentElement, ans = qa.querySelector('.ans'), open = qa.classList.toggle('open');
  b.setAttribute('aria-expanded', open);
  ans.style.maxHeight = open ? ans.scrollHeight + 'px' : 0;
}));

/* lightbox (галерея) */
const lb = $('#lightbox');
if (lb) {
  lb.addEventListener('click', () => lb.classList.remove('open'));
  $$('[data-lightbox]').forEach(img => img.addEventListener('click', () => {
    lb.querySelector('img').src = img.currentSrc || img.src;
    lb.classList.add('open');
  }));
}

/* ===== Маска телефона: +375 фиксировано, остальное стирается ===== */
function phoneDigits(v) {
  let d = v.replace(/\D/g, '');
  if (d.startsWith('375')) d = d.slice(3);
  else if (d.startsWith('8')) d = d.slice(1);
  return d.slice(0, 9);
}
function fmtPhone(d) {
  let out = '+375';
  const p1 = d.slice(0, 2), p2 = d.slice(2, 5), p3 = d.slice(5, 7), p4 = d.slice(7, 9);
  if (p1) out += ' (' + p1 + (p1.length === 2 ? ')' : '');
  if (p2) out += ' ' + p2;
  if (p3) out += '-' + p3;
  if (p4) out += '-' + p4;
  return out;
}
$$('input[name=phone]').forEach(inp => {
  if (!inp.value) inp.value = '+375 ';
  inp.addEventListener('keydown', e => {
    if (e.key !== 'Backspace' || inp.selectionEnd !== inp.selectionStart) return;
    const pos = inp.selectionStart, val = inp.value;
    if (pos <= 4) { e.preventDefault(); inp.value = '+375'; return; }
    if (/\D/.test(val[pos - 1])) {
      const digitsBefore = val.slice(0, pos).replace(/\D/g, '').length;
      e.preventDefault();
      if (digitsBefore <= 3) { inp.value = '+375'; return; }
      const D = val.replace(/\D/g, ''), k = digitsBefore - 1;
      inp.value = fmtPhone((D.slice(0, k) + D.slice(k + 1)).slice(3));
      inp.setSelectionRange(inp.value.length, inp.value.length);
    }
  });
  inp.addEventListener('input', () => {
    inp.value = fmtPhone(phoneDigits(inp.value));
  });
});

/* дропдаун «Услуги» в шапке */
const drop = document.querySelector('.drop');
if (drop) {
    let t;
    const open = () => { clearTimeout(t); drop.classList.add('open'); };
    const close = () => { t = setTimeout(() => drop.classList.remove('open'), 180); };
    drop.addEventListener('mouseenter', open);
    drop.addEventListener('mouseleave', close);
    drop.addEventListener('focusin', open);
    drop.addEventListener('focusout', close);
}

/* раскрывающиеся разделы в мобильном меню */
document.querySelectorAll('.mnav-toggle').forEach(btn => {
    btn.addEventListener('click', () => {
        const drop = btn.nextElementSibling;
        const open = drop.classList.toggle('open');
        btn.classList.toggle('open', open);
        btn.setAttribute('aria-expanded', open);
    });
});