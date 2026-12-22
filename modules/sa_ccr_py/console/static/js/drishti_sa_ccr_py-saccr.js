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
/* The SA-CCR page's script. It asks the module's engine through the module's API proxy (POST <api>sa-ccr/output) for saccr-ead (the day),
   saccr-explain (one netting set), saccr-book and saccr-playground (the Playground), and draws the answers with Drishti Elements: <drishti-chart>
   for the bars, <drishti-grid> for the tables. It computes no figure: every number shown is a cell of the engine's answer. */
(function () {
  'use strict';
  const root = document.getElementById('saccr');
  if (!root) { return; }
  const E = (window.Drishti && window.Drishti.elements) || {};
  if (E.grid_view && E.grid_view.defineGridElement) { E.grid_view.defineGridElement(window.customElements, window); }
  if (E.chart_core && E.chart_core.defineChartElement) { E.chart_core.defineChartElement(window.customElements, window); }
  const API = root.dataset.api, HELP = root.dataset.help;
  const CLASS_NAMES = { IR: 'Interest rate', FX: 'FX', CREDIT: 'Credit', EQUITY: 'Equity', COMMODITY: 'Commodity' };
  const SET_FIELDS = ['NETTING_SET_ID', 'COUNTERPARTY_ID', 'MARGINED', 'CLEARED', 'THRESHOLD', 'MTA', 'NICA', 'VM_HELD', 'MPOR_DAYS', 'MARGIN_FREQUENCY_DAYS',
    'DISPUTES', 'ILLIQUID_COLLATERAL'];
  const TRADE_FIELDS = ['TRADE_ID', 'ASSET_CLASS', 'HEDGING_SET', 'SUBCLASS', 'REFERENCE', 'IS_INDEX', 'TRANSACTION_TYPE', 'DIRECTION', 'NOTIONAL',
    'START_YEARS', 'END_YEARS', 'MATURITY_YEARS', 'EXERCISE_YEARS', 'OPTION_TYPE', 'BOUGHT_SOLD', 'STRIKE', 'UNDERLYING_PRICE', 'SHIFT', 'ATTACHMENT',
    'DETACHMENT', 'MTM'];
  const WHAT_IF = { alpha: 'alpha', multiplier_floor: 'multiplier-floor', supervisory_duration_rate: 'supervisory-duration-rate' };
  const whole = new Intl.NumberFormat('en-CA', { maximumFractionDigits: 0 });
  const m0 = (v) => (v === null || v === undefined ? '' : whole.format(v).replace('-', '−'));
  const $ = (sel) => root.querySelector(sel);
  const state = { day: '', ead: [], ns: '', steps: [], terms: {}, book: [], play: [], whatIf: {}, selected: null, busy: 0, timer: 0 };

  // ---- the calls ------------------------------------------------------------------------------------------------------------------------
  function ask(output, params) {
    return fetch(API + 'sa-ccr/output', { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify({ outputs: [output], params: params || {} }) }).then((r) => r.json().catch(() => ({})).then((j) => {
      if (!r.ok) { throw new Error(j.detail || j.message || ('the server answered HTTP ' + r.status)); }
      const t = (j.tables || []).find((x) => x.name === output);
      if (!t) {                                               // an answer without the table says why: its status and what is missing
        const why = [].concat(j.missing || [], j.notes || []).map((m) => (typeof m === 'string' ? m : JSON.stringify(m))).join('; ');
        throw new Error('no ' + output + ' (' + String(j.status || 'no table').toLowerCase().replace(/_/g, ' ') + ')' + (why ? ': ' + why : ''));
      }
      const names = (t.columns || []).map((c) => (typeof c === 'string' ? c : c.name));
      return (t.rows || []).map((row) => (Array.isArray(row) ? Object.fromEntries(names.map((n, i) => [n, row[i]])) : row));
    }));
  }
  const fieldOf = (f) => f.toLowerCase().replace(/_/g, '-');
  function record(r, fields) {
    const o = {};
    fields.forEach((f) => { if (r[f] !== undefined && r[f] !== null && r[f] !== '') { o[fieldOf(f)] = r[f]; } });
    return o;
  }
  function pick(r, fields) {
    const o = {};
    fields.forEach((f) => { if (r[f] !== undefined && r[f] !== null && r[f] !== '') { o[f] = r[f]; } });
    return o;
  }
  function say(text) { $('#saccr-status').textContent = text; }
  function error(text) { const e = $('#saccr-error'); e.textContent = text; e.hidden = !text; }
  const refused = (e) => { error(e.message); say('Refused: the figures shown are the last ones computed.'); };

  // ---- drawing helpers ------------------------------------------------------------------------------------------------------------------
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
      const h = (e) => { const d = e.detail || {}; if (d.data) { o.onRow(d.data); } };
      el.addEventListener('drishti:cell-clicked', h);
      el._off.push(() => el.removeEventListener('drishti:cell-clicked', h));
    }
    return el;
  }
  function chart(id, spec, height) {
    const host = document.getElementById(id);
    let el = host.querySelector(':scope > drishti-chart');
    if (!el) { el = document.createElement('drishti-chart'); el.setAttribute('density', 'terminal'); el.style.display = 'block'; host.textContent = ''; host.appendChild(el); el.options = { height: height || 220 }; }
    el.spec = spec;
    if (!el.chart && el.mount) { el.mount(); }
    return el;
  }
  const num = (field, header, format, o) => Object.assign({ field: field, header: header, type: 'number', format: format || 'amount0', additive: false, width: 110 }, o || {});
  const txt = (field, header, o) => Object.assign({ field: field, header: header, type: 'text', width: 90 }, o || {});
  /** A paragraph as a link into the guide: "Ch.7 para 112-114" opens the guide at para-112. */
  function para(text) {
    const a = document.createElement('a');
    a.className = 'saccr-chip';
    a.textContent = text || '';
    const m = /para (\d+)/.exec(text || '');
    a.href = HELP + (m ? '#para-' + m[1] : '');
    return a;
  }
  function ladder(host, steps) {
    host.textContent = '';
    steps.forEach((s) => {
      const li = document.createElement('li');
      li.className = 'saccr-step';
      const h = document.createElement('h3');
      h.className = 'saccr-step-h';
      h.textContent = (host.children.length + 1) + '. ' + s.LABEL + ' ';
      h.appendChild(para(s.PARA));
      li.appendChild(h);
      String(s.FORMULA || '').split('; ').forEach((line) => {               // each formula on its own line
        const c = document.createElement('code'); c.className = 'saccr-formula'; c.textContent = line; li.appendChild(c);
      });
      if (s.NOTE) { const n = document.createElement('p'); n.className = 'saccr-step-note'; n.textContent = s.NOTE; li.appendChild(n); }
      host.appendChild(li);
    });
  }

  // ---- Capital --------------------------------------------------------------------------------------------------------------------------
  function loadDay(day) {
    say('Reading the exposure' + (day ? ' of ' + day : ' of the latest day') + '…');
    error('');
    return ask('saccr-ead', day ? { 'as-of': day } : {}).then((rows) => {
      state.ead = rows;
      const t = rows.find((r) => r.LEVEL === 'TOTAL') || {};
      state.day = t.business_date || day;
      $('#saccr-date').textContent = state.day || '';
      $('#saccr-day').value = state.day || '';
      $('#saccr-ead').textContent = m0(t.EAD);
      $('#saccr-rc').textContent = m0(t.RC);
      $('#saccr-pfe').textContent = m0(t.PFE);
      $('#saccr-sets').textContent = t.NETTING_SETS === undefined ? '' : String(t.NETTING_SETS);
      const classes = rows.filter((r) => r.LEVEL === 'ASSET_CLASS' && !r.NETTING_SET_ID);
      chart('saccr-addon-chart', { kind: 'bar', orient: 'horizontal', legend: 'none', labels: true,
        data: { rows: classes.map((c) => ({ cls: CLASS_NAMES[c.ASSET_CLASS] || c.ASSET_CLASS, addon: c.ADDON })) },
        x: 'cls', y: { field: 'addon', format: 'compact' } });
      const sets = rows.filter((r) => r.LEVEL === 'NETTING_SET').sort((a, b) => b.EAD - a.EAD).slice(0, 10);
      const list = $('#saccr-largest');
      list.textContent = '';
      sets.forEach((s) => {
        const li = document.createElement('li');
        const b = document.createElement('button');
        b.type = 'button'; b.className = 'saccr-row'; b.dataset.ns = s.NETTING_SET_ID;
        b.innerHTML = '<span class="saccr-row-name"></span><span class="saccr-row-flag"></span><span class="saccr-row-v"></span>';
        b.querySelector('.saccr-row-name').textContent = s.NETTING_SET_ID + ' · ' + (s.COUNTERPARTY_ID || '');
        b.querySelector('.saccr-row-flag').textContent = s.MARGINED ? 'margined' : 'unmargined';
        b.querySelector('.saccr-row-v').textContent = m0(s.EAD);
        li.appendChild(b);
        list.appendChild(li);
      });
      files();
      say('Computed on the server by the sa-ccr engine · ' + (t.source || '') + ' · parameters version ' + (t.PARAMS_VERSION || ''));
    }).catch(refused);
  }

  // ---- Explain: one netting set ---------------------------------------------------------------------------------------------------------
  function explainSet(ns) {
    if (!ns) { error('Name the netting set to explain (as NS-0007).'); return; }
    state.ns = ns;
    $('#saccr-ns').value = ns;
    tab('explain');
    say('Explaining netting set ' + ns + '…');
    error('');
    ask('saccr-explain', Object.assign({ 'netting-set': ns }, state.day ? { 'as-of': state.day } : {})).then((steps) => {
      state.steps = steps;
      const s = state.ead.find((r) => r.LEVEL === 'NETTING_SET' && r.NETTING_SET_ID === ns) || {};
      const terms = $('#saccr-terms');
      terms.textContent = '';
      [['Counterparty', (steps[0] || {}).COUNTERPARTY_ID || s.COUNTERPARTY_ID || ''], ['Margined', s.MARGINED ? 'yes' : (s.MARGINED === false ? 'no' : '')],
        ['CSA threshold', s.MARGINED ? m0(s.THRESHOLD) : '—'], ['MTA', s.MARGINED ? m0(s.MTA) : '—'], ['NICA', m0(s.NICA)],
        ['EAD', m0((steps[steps.length - 1] || {}).VALUE)]].forEach((kv) => {
        const dt = document.createElement('dt'), dd = document.createElement('dd');
        dt.textContent = kv[0]; dd.textContent = kv[1]; terms.appendChild(dt); terms.appendChild(dd);
      });
      const each = steps.filter((x) => /^Trade /.test(x.LABEL));       // the set's steps; each trade's own line is the Playground's
      ladder($('#saccr-ladder'), steps.filter((x) => !/^Trade /.test(x.LABEL)));
      if (each.length) {
        const li = document.createElement('li'); li.className = 'saccr-step-note';
        li.textContent = each.length + ' trades, each D = δ × d × MF (' + (each[0].PARA || '') + '): open the set in the Playground to see each one.';
        $('#saccr-ladder').insertBefore(li, $('#saccr-ladder').children[2] || null);
      }
      const ir = state.ead.filter((r) => r.LEVEL === 'HEDGING_SET' && r.NETTING_SET_ID === ns && r.ASSET_CLASS === 'IR');
      chart('saccr-ir-chart', { kind: 'bar', orient: 'horizontal', legend: 'none', labels: true,
        data: { rows: ir.map((h) => ({ hs: h.HEDGING_SET, addon: h.ADDON })) }, x: 'hs', y: { field: 'addon', format: 'compact' } }, 160);
      const irStep = steps.find((x) => x.LABEL === 'Add-on IR');
      const note = $('#saccr-ir-note');
      note.textContent = ir.length ? 'Supervisory factor 0.50% · bucket correlations 1.4 (1-2), 1.4 (2-3), 0.6 (1-3) · ' : 'No interest rate trades in this netting set.';
      if (ir.length) { note.appendChild(para(irStep ? irStep.PARA : 'Ch.7 para 147')); }
      say('Netting set ' + ns + ' of ' + (state.day || 'the latest day') + ', computed on the server');
    }).catch(refused);
  }

  // ---- the Playground -------------------------------------------------------------------------------------------------------------------
  function askPlay() {
    const p = Object.assign({ 'book-from': 'given', terms: [record(state.terms, SET_FIELDS)], book: state.book.map((r) => record(r, TRADE_FIELDS)) }, state.whatIf);
    if (state.day) { p['as-of'] = state.day; }
    return ask('saccr-playground', p);
  }
  function recompute(why) {
    const n = ++state.busy;
    say('Computing on the server' + (why ? ': ' + why : '') + '…');
    error('');
    askPlay().then((rows) => {
      if (n !== state.busy) { return; }
      state.play = rows;
      drawPlay();
      const s = rows.find((r) => r.LEVEL === 'SET') || {};
      say('Computed on the server by the sa-ccr engine · ' + (s.source || '') + ' · parameters version ' + (s.PARAMS_VERSION || ''));
    }).catch((e) => { if (n === state.busy) { refused(e); } });
  }
  function soon(why) { clearTimeout(state.timer); state.timer = setTimeout(() => recompute(why), 250); }
  function tile(name, v, s) { const el = root.querySelector('[data-tile="' + name + '"]'); el.querySelector('[data-v]').textContent = v; el.querySelector('[data-s]').textContent = s || ''; }
  function drawPlay() {
    const rows = state.play, s = rows.find((r) => r.LEVEL === 'SET') || {};
    tile('ead', m0(s.EAD), s.CAPPED ? 'capped at the unmargined EAD' : (s.MARGINED ? 'margined, MPOR ' + s.MPOR + ' days' : 'unmargined'));
    tile('rc', m0(s.RC), 'V ' + m0(s.V) + ' · C ' + m0(s.C));
    tile('pfe', m0(s.PFE), 'add-on ' + m0(s.ADDON));
    tile('mult', s.MULTIPLIER === undefined ? '' : Number(s.MULTIPLIER).toFixed(4), s.MULTIPLIER < 1 ? 'V − C below zero' : '');
    grid('terms', { fitRows: 2, getRowId: () => 'terms', rows: [state.terms],
      columns: SET_FIELDS.map((f) => (['THRESHOLD', 'MTA', 'NICA', 'VM_HELD', 'MPOR_DAYS', 'MARGIN_FREQUENCY_DAYS', 'DISPUTES'].includes(f)
        ? num(f, f.replace(/_/g, ' ').toLowerCase(), 'amount0', { editable: true }) : txt(f, f.replace(/_/g, ' ').toLowerCase(), { editable: true }))),
      onEdit: (tx) => { (tx.edits || []).forEach((e) => { state.terms[e.field || e.colId] = e.value; }); soon('the netting set terms'); } });
    const trades = rows.filter((r) => r.LEVEL === 'TRADE').map((r, i) => Object.assign({ id: String(i) }, state.book[i] || {}, r));
    grid('trades', { fitRows: 15, getRowId: (r) => r.id, rows: trades,
      columns: [txt('TRADE_ID', 'Trade', { editable: true }), txt('ASSET_CLASS', 'Class', { editable: true, options: Object.keys(CLASS_NAMES), width: 90 }),
        txt('HEDGING_SET', 'Hedging set', { editable: true }), txt('TRANSACTION_TYPE', 'Type', { editable: true, options: ['LINEAR', 'OPTION', 'CDO_TRANCHE', 'BASIS', 'VOLATILITY'] }),
        txt('DIRECTION', 'Direction', { editable: true, options: ['LONG', 'SHORT'] }), num('NOTIONAL', 'Notional', 'amount0', { editable: true, width: 120 }),
        num('MATURITY_YEARS', 'M (years)', 'amount2', { editable: true, width: 80 }), num('MTM', 'MTM', 'amount0', { editable: true }),
        num('SD', 'SD', 'amount4', { width: 80 }), num('DELTA', 'δ', 'amount4', { width: 80 }), num('MF', 'MF', 'amount4', { width: 80 }),
        num('EFFECTIVE_NOTIONAL', 'D = δ·d·MF', 'amount0', { width: 130 })],
      onRow: (row) => { state.selected = Number(row.id); },
      onEdit: (tx) => { (tx.edits || []).forEach((e) => { const r = state.book[Number(e.rowId)]; if (r) { r[e.field || e.colId] = e.value; } }); soon('an edited trade'); } });
    grid('addons', { getRowId: (r) => r.ROW_ID, rows: rows.filter((r) => r.LEVEL === 'HEDGING_SET' || r.LEVEL === 'ASSET_CLASS'),
      columns: [txt('ASSET_CLASS', 'Class'), txt('HEDGING_SET', 'Hedging set', { width: 120 }), num('SF', 'SF', 'pct2', { width: 70 }),
        num('EFFECTIVE_NOTIONAL', 'Effective notional', 'amount0', { width: 140 }), num('ADDON', 'Add-on', 'amount0', { width: 120 }), txt('PARA', 'OSFI', { width: 140 })] });
    ladder($('#saccr-play-ladder'), rows.filter((r) => r.LEVEL === 'STEP' && !/^Trade /.test(r.LABEL)));
    grid('params', { fitRows: 14, getRowId: (r) => r.LABEL, rows: rows.filter((r) => r.LEVEL === 'PARAM'),
      columns: [txt('LABEL', 'Parameter', { width: 190 }), txt('FORMULA', 'Value', { width: 320 }),
        num('VALUE', 'What-if', 'amount', { width: 90, editable: (row) => !!row.EDITABLE }), txt('PARA', 'OSFI', { width: 170 }), txt('NOTE', 'Note', { width: 360 })],
      onEdit: (tx) => {
        (tx.edits || []).forEach((e) => { const name = WHAT_IF[e.rowId]; if (name && e.value !== null && e.value !== '' && e.value !== undefined) { state.whatIf[name] = Number(e.value); } });
        soon('a what-if parameter');
      } });
    $('#saccr-play-note').textContent = s.NOTE || '';
  }
  /** Loads a book to edit (saccr-book: one netting set of the lake; saccr-demo-book when ns is blank), then computes it. */
  function loadBook(ns) {
    say(ns ? 'Reading netting set ' + ns + ' from the lake…' : 'Reading the demo book…');
    error('');
    const p = ns ? Object.assign({ 'netting-set': ns }, state.day ? { 'as-of': state.day } : {}) : {};
    return ask(ns ? 'saccr-book' : 'saccr-demo-book', p).then((rows) => {
      state.terms = pick(rows.find((r) => r.LEVEL === 'SET') || {}, SET_FIELDS);
      state.book = rows.filter((r) => r.LEVEL === 'TRADE').map((r) => pick(r, TRADE_FIELDS));
      state.selected = null;
      recompute(ns ? 'netting set ' + ns + ' from the lake' : 'the demo book');
    }).catch(refused);
  }
  function toPlay(ns) { tab('play', true); loadBook(ns); }

  // ---- Files ----------------------------------------------------------------------------------------------------------------------------
  function files() {
    const list = $('#saccr-file-list'), d = (state.day || '').replace(/-/g, '');
    list.textContent = '';
    const add = (label, href) => { const li = document.createElement('li'), a = document.createElement('a'); a.href = href; a.textContent = label; li.appendChild(a); list.appendChild(li); };
    add('The EAD of ' + state.day + ' (total)', root.dataset.view.replace('__ID__', 'SACCR-' + d + '-TOTAL'));
    if (state.ns) { add('Netting set ' + state.ns + ' of ' + state.day, root.dataset.view.replace('__ID__', 'SACCR-' + d + '-NS-' + state.ns)); }
    if (state.ns) { add('The terms of netting set ' + state.ns, root.dataset.sets.replace('__ID__', state.ns)); }
  }

  // ---- the controls ---------------------------------------------------------------------------------------------------------------------
  function tab(name, loading) {
    root.querySelectorAll('.saccr-tab').forEach((x) => x.setAttribute('aria-selected', String(x.dataset.tab === name)));
    root.querySelectorAll('[data-panel]').forEach((p) => { p.hidden = p.dataset.panel !== name; });
    if (name === 'play' && !loading && !state.book.length) { loadBook(''); }
    if (name === 'files') { files(); }
  }
  root.querySelectorAll('.saccr-tab').forEach((b) => b.addEventListener('click', () => tab(b.dataset.tab)));
  $('#saccr-day').addEventListener('change', (e) => loadDay(e.target.value));
  $('#saccr-largest').addEventListener('click', (e) => { const b = e.target.closest('[data-ns]'); if (b) { explainSet(b.dataset.ns); } });
  root.addEventListener('click', (e) => {
    const b = e.target.closest('[data-act]');
    if (!b) { return; }
    const act = b.dataset.act;
    if (act === 'explain') { explainSet($('#saccr-ns').value.trim()); }
    else if (act === 'to-play') { if (!state.ns) { error('Pick a netting set first.'); } else { toPlay(state.ns); } }
    else if (act === 'add') {
      if (state.book.length >= 50) { error('The Playground holds at most 50 trades.'); return; }
      state.book.push({ TRADE_ID: 'NEW-' + (state.book.length + 1), ASSET_CLASS: 'FX', HEDGING_SET: 'EURUSD', TRANSACTION_TYPE: 'LINEAR', DIRECTION: 'LONG',
        NOTIONAL: 1000000, MATURITY_YEARS: 1, MTM: 0 });
      recompute('a trade added');
    } else if (act === 'remove') {
      if (state.selected === null || !state.book[state.selected]) { error('Click a trade first, then Remove row.'); return; }
      state.book.splice(state.selected, 1); state.selected = null; recompute('a trade removed');
    } else if (act === 'demo') { state.whatIf = {}; loadBook(''); }
    else if (act === 'reset-params') { state.whatIf = {}; recompute('the parameter file'); }
    else if (act === 'recompute') { recompute(''); }
  });

  loadDay('');
}());
