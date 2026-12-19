/*
 * Project Drishti · Any data. Any domain. One grammar.
 *
 * Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
 * All rights reserved.
 *
 * PROPRIETARY AND CONFIDENTIAL.
 *
 * See the LICENSE file in the root of this repository for the full terms.
 */
/* The SA-CVA Playground's page script. It keeps the book (the grid's rows, the netting sets, the what-if values), sends it to the module's
   engines through the module's API proxy (POST <api>sa-cva-sacva/output, output sacva-playground; POST <api>sa-cva-bacva/output, output
   bacva-playground; a book of the lake is read first by the outputs sacva-book and bacva-book) and draws the answer with Drishti Elements: <drishti-grid> for every table, <drishti-chart> for the bucket bars and the
   waterfalls. It computes no figure: every number shown is a cell of the engines' answer (the server computes risk). */
(function () {
  'use strict';
  const root = document.getElementById('cvap');
  if (!root) { return; }
  const E = (window.Drishti && window.Drishti.elements) || {};
  if (E.grid_view && E.grid_view.defineGridElement) { E.grid_view.defineGridElement(window.customElements, window); }
  if (E.chart_core && E.chart_core.defineChartElement) { E.chart_core.defineChartElement(window.customElements, window); }
  const API = root.dataset.api;
  const SA = 'sacva-playground', BA = 'bacva-playground', SA_BOOK = 'sacva-book', BA_BOOK = 'bacva-book';
  const BOOK_FIELDS = ['RISK_CLASS', 'SENS_TYPE', 'BUCKET', 'RISK_FACTOR', 'SENS_SOURCE', 'SENSITIVITY', 'REFERENCE_NAME', 'CREDIT_QUALITY'];
  const EXPOSURE_FIELDS = ['NETTING_SET_ID', 'COUNTERPARTY_ID', 'SECTOR', 'CREDIT_QUALITY', 'EAD', 'EFFECTIVE_MATURITY'];
  const WHAT_IF = { m_cva: 'm-cva', hedging_disallowance_r: 'hedging-disallowance-r', ir_gamma: 'ir-gamma', fx_gamma: 'fx-gamma' };
  const money = new Intl.NumberFormat('en-CA', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  const m2 = (v) => (v === null || v === undefined ? '' : money.format(v).replace('-', '−'));
  const $ = (sel) => root.querySelector(sel);

  /* bookFrom and expoFrom: where the next answer's book comes from (demo: the demo book; given: the rows held here, which the first answer
     of the demo book, or a netting set loaded from the lake, fills). day: the business date of a book loaded from the lake. */
  const state = { bookFrom: 'demo', expoFrom: 'demo', book: [], expo: [], whatIf: {}, ns: '', day: '', noHedge: false, rows: [], ba: [], bucket: null, cls: null,
    selected: null, busy: 0, timer: 0 };

  // ---- the calls ------------------------------------------------------------------------------------------------------------------------
  function call(method, path, body) {
    return fetch(API + path.replace(/^\//, ''), { method: method, credentials: 'same-origin', headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: body ? JSON.stringify(body) : undefined }).then((r) => r.json().catch(() => ({})).then((j) => {
      if (!r.ok) { throw new Error(j.detail || j.message || ('the server answered HTTP ' + r.status)); }
      return j;
    }));
  }
  function rowsOf(answer, name) {
    const t = (answer.tables || []).find((x) => x.name === name);
    if (!t) {
      const missing = (answer.missing || []).map((m) => (typeof m === 'string' ? m : (m.input || '') + (m.detail ? ': ' + m.detail : ''))).join('; ');
      throw new Error('the answer has no ' + name + ' table' + (missing ? ' (not there: ' + missing + ')' : ''));
    }
    const names = (t.columns || []).map((c) => c.name);               // the host answers each row as a list in the order of the columns
    return (t.rows || []).map((r) => (Array.isArray(r) ? Object.fromEntries(names.map((n, i) => [n, r[i]])) : r));
  }
  function askSa() {
    const p = Object.assign({}, state.whatIf);
    if (state.day) { p['as-of'] = state.day; }
    if (state.bookFrom === 'demo') { p['book-from'] = 'demo'; }
    else {
      p['book-from'] = 'given';
      p.book = state.book.filter((r) => !state.noHedge || r.SENS_SOURCE !== 'HEDGE').map((r) => record(r, BOOK_FIELDS));
    }
    return call('POST', '/sa-cva-sacva/output', { outputs: [SA], params: p }).then((a) => rowsOf(a, SA));
  }
  function askBa(saCapital) {
    const p = { 'sacva-total': saCapital };
    if (state.day) { p['as-of'] = state.day; }
    if (state.expoFrom === 'demo') { p['book-from'] = 'demo'; }
    else { p['book-from'] = 'given'; p.exposures = state.expo.map((r) => record(r, EXPOSURE_FIELDS)); }
    return call('POST', '/sa-cva-bacva/output', { outputs: [BA], params: p }).then((a) => rowsOf(a, BA));
  }
  /** One netting set of the lake (its sensitivities and its exposure) becomes the book: the engines read it, the grid shows it. */
  function loadLake(ns, day) {
    const p = { 'netting-set': ns };
    if (day) { p['as-of'] = day; }
    say('Reading netting set ' + ns + ' from the lake…');
    error('');
    return call('POST', '/sa-cva-sacva/output', { outputs: [SA_BOOK], params: p }).then((a) => rowsOf(a, SA_BOOK)).then((book) => {
      return call('POST', '/sa-cva-bacva/output', { outputs: [BA_BOOK], params: p }).then((a) => rowsOf(a, BA_BOOK)).then((expo) => {
        Object.assign(state, { book: book.map((r) => pick(r, BOOK_FIELDS)), expo: expo.map((r) => pick(r, EXPOSURE_FIELDS)), bookFrom: 'given', expoFrom: 'given',
          ns: ns, day: book.length ? book[0].business_date : day, noHedge: false });
        $('#cvap-nohedge').checked = false;
        recompute('netting set ' + ns + ' of ' + state.day + ' from the lake');
      });
    }).catch((e) => { error(e.message); say('Refused: the book shown is the last one computed.'); });
  }
  /** A row as a records parameter's entry: its fields named as the engine declares them (RISK_CLASS is risk-class), blanks left out. */
  function record(r, fields) {
    const o = {};
    fields.forEach((f) => { if (r[f] !== undefined && r[f] !== null && r[f] !== '') { o[f.toLowerCase().replace(/_/g, '-')] = r[f]; } });
    return o;
  }
  function pick(r, fields) {
    const o = {};
    fields.forEach((f) => { if (r[f] !== undefined && r[f] !== null && r[f] !== '') { o[f] = r[f]; } });
    return o;
  }

  function recompute(why) {
    const n = ++state.busy;
    say('Computing on the server' + (why ? ': ' + why : '') + '…');
    error('');
    askSa().then((rows) => {
      if (n !== state.busy) { return null; }
      state.rows = rows;
      if (state.bookFrom !== 'given') {                      // the demo or lake book, as the engine read it, is the book from now on
        state.book = rows.filter((r) => r.LEVEL === 'ROW').map((r) => pick(r, BOOK_FIELDS));
        state.bookFrom = 'given';
      }
      const t = total();
      return askBa(t.CAPITAL).then((ba) => {
        if (n !== state.busy) { return; }
        state.ba = ba;
        if (state.expoFrom !== 'given') { state.expo = ba.filter((r) => r.LEVEL === 'ROW').map((r) => pick(r, EXPOSURE_FIELDS)); state.expoFrom = 'given'; }
        draw();
        say('Computed on the server by sa-cva-sacva and sa-cva-bacva · ' + t.source + ' · parameters version ' + t.PARAMS_VERSION);
      });
    }).catch((e) => { if (n === state.busy) { error(e.message); say('Refused: the figures shown are the last ones computed.'); } });
  }
  function soon(why) { clearTimeout(state.timer); state.timer = setTimeout(() => recompute(why), 250); }

  // ---- drawing --------------------------------------------------------------------------------------------------------------------------
  const of = (level) => state.rows.filter((r) => r.LEVEL === level);
  const total = () => state.rows.find((r) => r.LEVEL === 'TOTAL') || {};
  const bkey = (r) => r.RISK_CLASS + ' ' + r.SENS_TYPE + ' ' + r.BUCKET;
  const ckey = (r) => r.RISK_CLASS + ' ' + r.SENS_TYPE;

  function grid(name, o) {
    const host = root.querySelector('[data-grid="' + name + '"]');
    let el = host.querySelector(':scope > drishti-grid');
    if (!el) { el = document.createElement('drishti-grid'); host.textContent = ''; host.appendChild(el); el.setAttribute('layout', 'terminal'); el.setAttribute('density', 'compact'); }
    el.options = Object.assign({ chrome: false, checkboxes: false, clientAggregation: false, rowSelection: 'single', fitRows: 12 }, o);
    if (!el.grid && el.mount) { el.mount(); }
    if (el._off) { el._off.forEach((f) => f()); }
    el._off = [];
    if (o.onEdit && el.grid) { el._off.push(el.grid.on('editTransaction', (tx) => o.onEdit(tx))); }
    if (o.onRow) {
      const h = (e) => { const d = e.detail || {}; if (d.data) { o.onRow(d.data, d); } };
      el.addEventListener('drishti:cell-clicked', h);
      el._off.push(() => el.removeEventListener('drishti:cell-clicked', h));
    }
    return el;
  }
  function chart(id, spec) {
    const host = document.getElementById(id);
    let el = host.querySelector(':scope > drishti-chart');
    if (!el) { el = document.createElement('drishti-chart'); el.setAttribute('density', 'terminal'); el.style.display = 'block'; host.textContent = ''; host.appendChild(el); el.options = { height: 220 }; }
    el.spec = spec;
    if (!el.chart && el.mount) { el.mount(); }
    return el;
  }
  const num = (field, header, format, o) => Object.assign({ field: field, header: header, type: 'number', format: format || 'amount2', additive: false, width: 110 }, o || {});
  const txt = (field, header, o) => Object.assign({ field: field, header: header, type: 'text', width: 90 }, o || {});

  function draw() {
    tiles();
    positions();
    buckets();
    classes();
    hedge();
    bacva();
    params();
    explain();
    const t = total();
    $('#cvap-note').textContent = t.NOTE || '';
  }

  function tile(name, v, s, tone) {
    const el = root.querySelector('[data-tile="' + name + '"]');
    el.querySelector('[data-v]').textContent = v;
    el.querySelector('[data-s]').textContent = s || '';
    el.dataset.tone = tone || '';
  }
  function tiles() {
    const t = total(), ba = state.ba.find((r) => r.LEVEL === 'TOTAL') || {};
    const mWhatIf = state.whatIf['m-cva'] !== undefined;
    tile('capital', m2(t.CAPITAL), t.PARA || '');
    tile('unhedged', m2(t.CAPITAL_UNHEDGED), 'the hedges save ' + m2(t.HEDGE_SAVES) + ' (' + (100 * (t.SHARE || 0)).toFixed(1) + '%)', 'good');
    tile('capped', t.BUCKETS_CAPPED + ' of ' + t.BUCKETS, 'Ch.8 para 54(3)', t.BUCKETS_CAPPED ? 'warn' : '');
    tile('mcva', String(t.M_CVA), mWhatIf ? 'what-if (the file: 1)' : 'Ch.8 para 41-42', mWhatIf ? 'warn' : '');
    tile('bacva', m2(ba.CAPITAL), ba.RATIO === null || ba.RATIO === undefined ? '' : 'SA-CVA is ' + ba.RATIO.toFixed(2) + ' × BA-CVA');
  }

  function positions() {
    const rows = of('ROW').map((r) => Object.assign({ id: String(r.ROW_NO - 1) }, r));
    const ccs = (row) => row.RISK_CLASS === 'CCS';
    grid('positions', {
      fitRows: 25,
      getRowId: (r) => r.id,
      columns: [num('ROW_NO', '#', 'amount0', { width: 50, type: 'number' }),
        txt('RISK_CLASS', 'Class', { editable: true, options: ['IR', 'FX', 'CCS'], width: 70 }),
        txt('SENS_TYPE', 'Type', { editable: true, options: ['DELTA', 'VEGA'], width: 80 }),
        txt('BUCKET', 'Bucket', { editable: true, width: 80 }),
        txt('RISK_FACTOR', 'Factor', { editable: true, width: 80 }),
        txt('REFERENCE_NAME', 'Name (CCS)', { editable: ccs, width: 100 }),
        txt('CREDIT_QUALITY', 'Quality (CCS)', { editable: ccs, options: ['IG', 'HY_NR'], width: 100 }),
        txt('SENS_SOURCE', 'Source', { editable: true, options: ['CVA', 'HEDGE'], width: 80 }),
        num('SENSITIVITY', 'Sensitivity', 'amount2', { editable: true, width: 130 }),
        num('RW', 'Risk weight', 'pct2', { width: 100 }),
        num('WS', 'WS', 'amount2', { width: 120 })],
      rows: rows,
      onRow: (row) => { state.selected = Number(row.id); },
      onEdit: (tx) => {
        (tx.edits || []).forEach((e) => {
          const r = state.book[Number(e.rowId)];
          if (r) { r[e.field || e.colId] = e.value; }
        });
        soon('an edited row');
      }
    });
  }

  function buckets() {
    const bs = of('BUCKET');
    if (!state.bucket || !bs.some((b) => bkey(b) === state.bucket)) { state.bucket = bs.length ? bkey(bs.find((b) => b.CAPPED) || bs[0]) : null; }
    chart('cvap-bucket-chart', { kind: 'bar', title: 'Buckets', data: { rows: bs.map((b) => ({ bucket: bkey(b), sum_ws: b.WS, k_b: b.K_B, s_b: b.S_B })) },
      x: { field: 'bucket', type: 'category' }, y: { format: 'amount2' }, legend: 'bottom',
      series: [{ field: 'sum_ws', name: 'Σ WS', tone: 'muted' }, { field: 'k_b', name: 'K_b', tone: 'link' }, { field: 's_b', name: 'S_b', tone: 'good' }] });
    grid('buckets', {
      getRowId: (r) => bkey(r),
      columns: [txt('RISK_CLASS', 'Class', { width: 60 }), txt('SENS_TYPE', 'Type', { width: 70 }), txt('BUCKET', 'Bucket', { width: 70 }),
        num('WS', 'Σ WS'), num('K_B_NO_R', 'K_b without R'), num('R_TERM', 'R term'), num('K_B', 'K_b'), num('S_B', 'S_b'),
        txt('CAP', 'Cap', { width: 90 })],
      rows: bs.map((b) => Object.assign({ CAP: b.CAPPED ? 'cap active' : '' }, b)),
      onRow: (row) => { state.bucket = bkey(row); state.cls = ckey(row); hedge(); classes(); explain(); }
    });
  }

  function classes() {
    const cs = of('CLASS');
    if (!state.cls || !cs.some((c) => ckey(c) === state.cls)) { state.cls = state.bucket ? state.bucket.split(' ').slice(0, 2).join(' ') : (cs[0] ? ckey(cs[0]) : null); }
    const c = cs.find((x) => ckey(x) === state.cls);
    if (c) {
      chart('cvap-class-chart', { kind: 'waterfall', title: state.cls, data: { rows: [
        { step: '√ΣK_b²', value: c.ROOT_OWN, total: true }, { step: c.GAMMA === null ? 'cross (one class, no γ)' : '+ γ cross (γ ' + c.GAMMA + ')', value: c.GAMMA_ADDS },
        { step: '× m_CVA ' + c.M_CVA, value: c.M_ADDS }, { step: 'class capital', value: c.CAPITAL, total: true }] },
        category: 'step', value: 'value', totals: { field: 'total' }, y: { format: 'amount2' } });
    }
    grid('classes', {
      getRowId: (r) => ckey(r),
      columns: [txt('RISK_CLASS', 'Class', { width: 60 }), txt('SENS_TYPE', 'Type', { width: 70 }), num('ROOT_OWN', '√ΣK_b²'), num('GAMMA_ADDS', '+ cross'),
        num('M_ADDS', '+ m_CVA'), num('CAPITAL', 'Class capital'), txt('CAPS', 'Capped', { width: 70 })],
      rows: cs.map((x) => Object.assign({ CAPS: x.BUCKETS_CAPPED + ' of ' + x.BUCKETS }, x)),
      onRow: (row) => { state.cls = ckey(row); classes(); }
    });
    const t = total();
    chart('cvap-total-chart', { kind: 'waterfall', title: 'SA-CVA', data: { rows: cs.map((x) => ({ step: ckey(x), value: x.CAPITAL, total: false }))
      .concat([{ step: 'SA-CVA', value: t.CAPITAL, total: true }]) }, category: 'step', value: 'value', totals: { field: 'total' }, y: { format: 'amount2' } });
  }

  function hedge() {
    const b = of('BUCKET').find((x) => bkey(x) === state.bucket), host = $('#cvap-hedge');
    host.textContent = '';
    if (!b) { return; }
    const t = total();
    const lines = [['Bucket', state.bucket], ['Σ WS of the CVA', m2(b.WS_CVA)], ['Σ WS of the hedges', m2(b.WS_HDG)], ['Σ WS (net)', m2(b.WS)],
      ['R term (R Σ (RW × hedge)²)', m2(b.R_TERM)], ['K_b without the R term', m2(b.K_B_NO_R)], ['K_b', m2(b.K_B)], ['S_b', m2(b.S_B) + (b.CAPPED ? ' (cap active)' : '')],
      ['The book with its hedges', m2(t.CAPITAL)], ['The book without them', m2(t.CAPITAL_UNHEDGED)], ['The paragraph', 'Ch.8 para 54(1): R = 0.01, the hedge is never free']];
    lines.forEach((kv) => {
      const k = document.createElement('span'), v = document.createElement('span');
      k.className = 'cvap-k'; v.className = 'cvap-v'; k.textContent = kv[0]; v.textContent = kv[1];
      host.appendChild(k); host.appendChild(v);
    });
  }

  function bacva() {
    const rows = state.ba.filter((r) => r.LEVEL === 'ROW').map((r) => Object.assign({ id: String(r.ROW_NO - 1) }, r));
    grid('bacva', {
      getRowId: (r) => r.id,
      columns: [txt('NETTING_SET_ID', 'Netting set'), txt('COUNTERPARTY_ID', 'Counterparty'), txt('SECTOR', 'Sector', { editable: true, width: 80 }),
        txt('CREDIT_QUALITY', 'Quality', { editable: true, options: ['IG', 'HY_NR'], width: 70 }),
        num('EAD', 'EAD', 'amount0', { editable: true, width: 120 }), num('EFFECTIVE_MATURITY', 'M', 'amount2', { editable: true, width: 70 }),
        num('DF', 'DF', 'df4', { width: 80 }), num('RW', 'RW', 'pct2', { width: 70 })],
      rows: rows,
      onEdit: (tx) => {
        (tx.edits || []).forEach((e) => { const r = state.expo[Number(e.rowId)]; if (r) { r[e.field || e.colId] = e.value; } });
        soon('an edited netting set');
      }
    });
    const t = state.ba.find((r) => r.LEVEL === 'TOTAL') || {};
    const cps = state.ba.filter((r) => r.LEVEL === 'COUNTERPARTY').map((r) => r.COUNTERPARTY_ID + ' SCVA ' + m2(r.SCVA)).join(' · ');
    $('#cvap-ba-formula').textContent = (cps ? cps + '. ' : '') + (t.FORMULA || '') + (t.PARA ? ' (' + t.PARA + ')' : '');
  }

  function params() {
    const ps = of('PARAM');
    grid('params', {
      fitRows: 14,
      getRowId: (r) => r.LABEL,
      columns: [txt('LABEL', 'Parameter', { width: 170 }), txt('FORMULA', 'Value', { width: 330 }),
        num('VALUE', 'What-if', 'amount', { width: 90, editable: (row) => !!row.EDITABLE }), txt('PARA', 'OSFI', { width: 170 }), txt('NOTE', 'Note', { width: 360 })],
      rows: ps,
      onEdit: (tx) => {
        (tx.edits || []).forEach((e) => {
          const name = WHAT_IF[e.rowId];
          if (name && e.value !== null && e.value !== '' && e.value !== undefined) { state.whatIf[name] = Number(e.value); }
        });
        soon('a what-if parameter');
      }
    });
  }

  function explain() {
    const sel = $('#cvap-pick'), bs = of('BUCKET');
    sel.textContent = '';
    bs.forEach((b) => { const o = document.createElement('option'); o.value = bkey(b); o.textContent = bkey(b) + (b.CAPPED ? ' (capped)' : ''); sel.appendChild(o); });
    sel.value = state.bucket || '';
    const b = bs.find((x) => bkey(x) === state.bucket);
    const ladder = $('#cvap-ladder');
    ladder.textContent = '';
    if (!b) { return; }
    const steps = of('STEP');
    const mine = steps.filter((s) => s.BUCKET === b.BUCKET && s.RISK_CLASS === b.RISK_CLASS && s.SENS_TYPE === b.SENS_TYPE)
      .concat(steps.filter((s) => s.ROW_NO === 4 && s.RISK_CLASS === b.RISK_CLASS && s.SENS_TYPE === b.SENS_TYPE))
      .concat(steps.filter((s) => s.ROW_NO === 5));
    mine.forEach((s) => {
      const li = document.createElement('li');
      li.className = 'cvap-step';
      const h = document.createElement('h3'); h.className = 'cvap-step-h'; h.textContent = s.ROW_NO + '. ' + s.LABEL;
      const chip = document.createElement('span'); chip.className = 'cvap-chip'; chip.textContent = s.PARA; h.appendChild(chip);
      const f = document.createElement('code'); f.className = 'cvap-formula'; f.textContent = s.FORMULA;
      li.appendChild(h); li.appendChild(f);
      if (s.NOTE) { const n = document.createElement('p'); n.className = 'cvap-step-note'; n.dataset.tone = /cap active|not free/.test(s.NOTE) ? 'warn' : ''; n.textContent = s.NOTE; li.appendChild(n); }
      ladder.appendChild(li);
    });
    grid('factors', {
      getRowId: (r) => r.ROW_ID,
      columns: [txt('RISK_FACTOR', 'Factor', { width: 150 }), num('SENSITIVITY', 's CVA'), num('S_HDG', 's hedge'), num('RW', 'RW', 'pct2', { width: 70 }),
        num('WS_CVA', 'WS CVA'), num('WS_HDG', 'WS hedge'), num('WS', 'WS')],
      rows: of('FACTOR').filter((f) => f.BUCKET === b.BUCKET && f.RISK_CLASS === b.RISK_CLASS && f.SENS_TYPE === b.SENS_TYPE)
    });
    grid('pairs', {
      getRowId: (r) => r.ROW_ID,
      columns: [txt('LABEL', 'Pair', { width: 220 }), num('RHO', 'ρ', 'amount', { width: 80 }), num('TERM', 'ρ WS_k WS_l')],
      rows: of('PAIR').filter((p) => p.BUCKET === b.BUCKET && p.RISK_CLASS === b.RISK_CLASS && p.SENS_TYPE === b.SENS_TYPE)
    });
  }

  // ---- words on the page ----------------------------------------------------------------------------------------------------------------
  function say(text) { $('#cvap-status').textContent = text; }
  function error(text) { const e = $('#cvap-error'); e.textContent = text; e.hidden = !text; }

  // ---- the controls ---------------------------------------------------------------------------------------------------------------------
  root.querySelectorAll('.cvap-tab').forEach((b) => b.addEventListener('click', () => {
    root.querySelectorAll('.cvap-tab').forEach((x) => x.setAttribute('aria-selected', String(x === b)));
    root.querySelectorAll('[data-panel]').forEach((p) => { p.hidden = p.dataset.panel !== b.dataset.tab; });
    if (b.dataset.tab === 'explain') { explain(); }
  }));
  $('#cvap-pick').addEventListener('change', (e) => { state.bucket = e.target.value; state.cls = state.bucket.split(' ').slice(0, 2).join(' '); explain(); hedge(); classes(); });
  $('#cvap-nohedge').addEventListener('change', (e) => { state.noHedge = e.target.checked; recompute(state.noHedge ? 'without the hedge rows' : 'with the hedge rows'); });
  root.addEventListener('click', (e) => {
    const b = e.target.closest('[data-act]');
    if (!b) { return; }
    const act = b.dataset.act;
    if (act === 'add') {
      if (state.book.length >= 50) { error('The Playground holds at most 50 rows.'); return; }
      state.book.push({ RISK_CLASS: 'IR', SENS_TYPE: 'DELTA', BUCKET: 'USD', RISK_FACTOR: '5Y', SENS_SOURCE: 'CVA', SENSITIVITY: 0 });
      recompute('a row added');
    } else if (act === 'remove') {
      if (state.selected === null || !state.book[state.selected]) { error('Click a row of the grid first, then Remove row.'); return; }
      state.book.splice(state.selected, 1); state.selected = null; recompute('a row removed');
    } else if (act === 'demo') {
      Object.assign(state, { bookFrom: 'demo', expoFrom: 'demo', book: [], expo: [], whatIf: {}, noHedge: false, ns: '', day: '' });
      $('#cvap-nohedge').checked = false; recompute('the demo book');
    } else if (act === 'lake') {
      const ns = $('#cvap-ns').value.trim();
      if (!ns) { error('Name the netting set to load (as NS-003).'); return; }
      loadLake(ns, $('#cvap-day').value);
    } else if (act === 'reset-params') {
      state.whatIf = {}; recompute('the parameter file');
    } else if (act === 'recompute') {
      recompute('');
    }
  });

  recompute('the demo book');
}());
