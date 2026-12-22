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
/* The Large exposures page's script. It asks the module's engine through the module's API proxy (POST <api>large-exposures/output) for the
   kind large-exposures (the quarter end), le-explain (one group), le-osfi930 (the return's layout), le-demo-book and le-playground (the
   Playground), and draws the answers with Drishti Elements: <drishti-chart> for the bars, <drishti-grid> for the tables. It computes no figure:
   every number shown is a cell of the engine's answer. */
(function () {
  'use strict';
  const root = document.getElementById('lex');
  if (!root) { return; }
  const E = (window.Drishti && window.Drishti.elements) || {};
  if (E.grid_view && E.grid_view.defineGridElement) { E.grid_view.defineGridElement(window.customElements, window); }
  if (E.chart_core && E.chart_core.defineChartElement) { E.chart_core.defineChartElement(window.customElements, window); }
  const API = root.dataset.api, HELP = root.dataset.help;
  const CAPITAL_FIELDS = ['CAPITAL_ID', 'TIER1', 'INSTITUTION_TYPE'];
  const CP_FIELDS = ['COUNTERPARTY_ID', 'NAME', 'LEI', 'PARENT_ID', 'VOTING_SHARE', 'CONTROL_INDICATOR', 'REVENUE_SHARE', 'DEPENDENCE_INDICATOR',
    'CONNECTION_NOTE', 'SIB_STATUS', 'EXEMPT_CODE', 'COUNTRY', 'INDUSTRY_SYSTEM', 'INDUSTRY_CODE'];
  const X_FIELDS = ['EXPOSURE_ID', 'COUNTERPARTY_ID', 'EXPOSURE_TYPE', 'BOOK', 'AMOUNT', 'CCF_CATEGORY', 'NETTING_SET_ID', 'EAD_SUPPLIED', 'CRM_TYPE',
    'CRM_AMOUNT', 'CRM_PROVIDER_ID', 'CRM_ELIGIBLE', 'CRM_ORIGINAL_YEARS', 'CRM_RESIDUAL_YEARS', 'RESIDUAL_YEARS', 'EXEMPT_CODE'];
  const WHAT_IF = { reporting_threshold: 'reporting-threshold', limit_general: 'limit-general' };
  const REASON = { PARENT: 'parent', CONTROL: 'control', DEPENDENCE: 'dependence', BOTH: 'control and dependence' };
  const whole = new Intl.NumberFormat('en-CA', { maximumFractionDigits: 0 });
  const tenth = new Intl.NumberFormat('en-CA', { minimumFractionDigits: 1, maximumFractionDigits: 1 });
  const m0 = (v) => (v === null || v === undefined ? '' : whole.format(v).replace('-', '−'));
  const mn = (v) => (v === null || v === undefined ? '' : tenth.format(v / 1e6).replace('-', '−'));          // millions, one decimal
  const pc = (v) => (v === null || v === undefined ? '' : tenth.format(v * 100) + ' %');
  const $ = (sel) => root.querySelector(sel);
  const state = { day: '', rows: [], list: 'largest', largest: 20, entity: '', steps: [], allMembers: false, osfi: [], sheet: 'CONNECTED',
    capital: {}, cps: [], xs: [], play: [], whatIf: {}, selected: null, busy: 0, timer: 0 };

  // ---- the calls ------------------------------------------------------------------------------------------------------------------------
  function ask(output, params) {
    return fetch(API + 'large-exposures/output', { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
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
  function say(text) { $('#lex-status').textContent = text; }
  function error(text) { const e = $('#lex-error'); e.textContent = text; e.hidden = !text; }
  const refused = (e) => { error(e.message); say('Refused: the figures shown are the last ones computed.'); };
  const dayParams = () => Object.assign({}, state.day ? { 'as-of': state.day } : {}, state.largest !== 20 ? { largest: state.largest } : {});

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
    if (!el) { el = document.createElement('drishti-chart'); el.setAttribute('density', 'terminal'); el.style.display = 'block'; host.textContent = ''; host.appendChild(el); }
    el.options = { height: height || 240 };
    el.spec = spec;
    if (!el.chart && el.mount) { el.mount(); }
    return el;
  }
  const num = (field, header, format, o) => Object.assign({ field: field, header: header, type: 'number', format: format || 'amount0', additive: false, width: 110 }, o || {});
  const txt = (field, header, o) => Object.assign({ field: field, header: header, type: 'text', width: 90 }, o || {});
  /** A paragraph as a link into the guide: "B-2 ¶7.2.2" opens the guide at b2-7. */
  function para(text) {
    const a = document.createElement('a');
    a.className = 'lex-chip';
    a.textContent = text || '';
    const m = /¶(\d+)/.exec(text || '');
    a.href = HELP + (m ? '#b2-' + m[1] : '');
    return a;
  }
  function ladder(host, steps) {
    host.textContent = '';
    steps.forEach((s, i) => {
      const li = document.createElement('li');
      li.className = 'lex-step';
      const h = document.createElement('h3');
      h.className = 'lex-step-h';
      h.textContent = (i + 1) + '. ' + s.LABEL + ' ';
      h.appendChild(para(s.PARA));
      li.appendChild(h);
      const c = document.createElement('code'); c.className = 'lex-formula'; c.textContent = s.FORMULA || ''; li.appendChild(c);
      if (s.NOTE) { const n = document.createElement('p'); n.className = 'lex-step-note'; n.textContent = s.NOTE; li.appendChild(n); }
      host.appendChild(li);
    });
  }
  /** One line of a list: its name, a label (Over the limit, Exempt) and its share; a click explains it. */
  function line(list, id, name, label, tone, value, sub) {
    const li = document.createElement('li');
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'lex-row' + (tone ? ' lex-row-' + tone : ''); b.dataset.entity = id;
    b.innerHTML = '<span class="lex-row-name"></span><span class="lex-row-flag"></span><span class="lex-row-v"></span>';
    b.querySelector('.lex-row-name').textContent = name;
    b.querySelector('.lex-row-flag').textContent = label || '';
    b.querySelector('.lex-row-v').textContent = value;
    if (sub) { const n = document.createElement('span'); n.className = 'lex-row-sub'; n.textContent = sub; b.appendChild(n); }   // a line of its own, under the name
    li.appendChild(b);
    list.appendChild(li);
  }

  // ---- Overview -------------------------------------------------------------------------------------------------------------------------
  function loadDay(day) {
    say('Reading the large exposures' + (day ? ' of ' + day : ' of the latest quarter end') + '…');
    error('');
    if (day !== undefined) { state.day = day; }
    return ask('large-exposures', dayParams()).then((rows) => {
      state.rows = rows;
      const t = rows.find((r) => r.LEVEL === 'TOTAL') || {};
      state.day = t.business_date || state.day;
      $('#lex-date').textContent = state.day || '';
      $('#lex-day').value = state.day || '';
      $('#lex-n').textContent = String(t.LARGEST_N || state.largest);
      $('#lex-tier1').textContent = whole.format((t.TIER1 || 0) / 1e6);
      $('#lex-large').textContent = t.LARGE_COUNT === undefined ? '' : String(t.LARGE_COUNT);
      $('#lex-breaches').textContent = t.BREACHES === undefined ? '' : String(t.BREACHES);
      $('#lex-breach-s').textContent = t.BREACHES ? 'over the limit' : 'none';
      drawList();
      files();
      say('Computed on the server by the large-exposures engine · ' + (t.source || '') + ' · parameters version ' + (t.PARAMS_VERSION || ''));
    }).catch(refused);
  }
  function chosen() {
    const ents = state.rows.filter((r) => r.LEVEL === 'ENTITY');
    return state.list === 'large' ? ents.filter((r) => r.LARGE || r.EXEMPT_LARGE) : ents.filter((r) => r.IN_LARGEST || r.LARGE || r.EXEMPT_LARGE);
  }
  function drawList() {
    const show = state.list !== 'osfi930';
    $('#lex-bars-panel').hidden = !show;
    $('#lex-osfi-panel').hidden = show;
    root.querySelectorAll('.lex-seg').forEach((b) => b.setAttribute('aria-checked', String(b.dataset.list === state.list)));
    if (!show) { loadOsfi(); return; }
    const ents = chosen();
    const t = state.rows.find((r) => r.LEVEL === 'TOTAL') || {};
    const limit = Math.max.apply(null, [0.25].concat(ents.map((e) => e.LIMIT || 0)));
    const label = (e) => e.ENTITY_NAME + (e.ENTITY_TYPE === 'GROUP' ? ' (' + e.MEMBERS + ')' : '');
    const big = ents.filter((e) => e.LARGE || e.EXEMPT_LARGE).length;
    const drawn = ents.slice(0, Math.max(5, big));                  // the bars: the large ones (at least five); the list below holds them all
    chart('lex-chart', { kind: 'bar', orient: 'horizontal', legend: 'none', labels: true,
      data: { rows: drawn.slice().reverse().map((e) => ({ name: label(e), share: e.NET ? e.SHARE_OF_TIER1 : e.EXEMPT_SHARE_OF_TIER1, breach: !!e.BREACH, exempt: !e.NET && !!e.EXEMPT_TOTAL })) },
      x: 'name', y: { field: 'share', format: 'pct' },
      colourWhen: [{ when: 'breach == true', tone: 'bad' }, { when: 'exempt == true', tone: 'muted' }],
      annotations: [{ type: 'line', axis: 'y', value: 0.10, label: '10 % report', tone: 'muted', showValue: false },
        { type: 'line', axis: 'y', value: limit, label: pc(limit) + ' limit', tone: 'bad', showValue: false }] },
    Math.max(200, 40 * drawn.length + 70));
    const list = $('#lex-list');
    list.textContent = '';
    ents.forEach((e) => {
      const exempt = !e.NET && e.EXEMPT_TOTAL;
      line(list, e.ENTITY_ID, label(e), e.BREACH ? 'Over ' + pc(e.LIMIT).replace('.0 %', ' %') + ' limit' : (exempt ? 'Exempt' : (e.LIMIT && e.LIMIT < 0.25 ? pc(e.LIMIT).replace('.0 %', ' %') + ' limit' : '')),
        e.BREACH ? 'bad' : (exempt ? 'muted' : ''), pc(exempt ? e.EXEMPT_SHARE_OF_TIER1 : e.SHARE_OF_TIER1));
    });
    if (!ents.length) { const li = document.createElement('li'); li.className = 'lex-note'; li.textContent = 'Nothing at or above 10 % of Tier 1 on ' + (t.business_date || 'this date') + '.'; list.appendChild(li); }
  }
  function loadOsfi() {
    say('Laying out the OSFI930 worksheets…');
    return ask('le-osfi930', dayParams()).then((rows) => { state.osfi = rows; drawOsfi(); say('The OSFI930 layout of ' + state.day + ', amounts in thousands'); }).catch(refused);
  }
  const OSFI = [['COMMON_RISK_NAME', 'Common risk name'], ['COUNTERPARTY_NAME', 'Counterparty'], ['SIB_INDICATOR', 'DSIB/GSIB'], ['CONNECTION_TYPE', 'Connection'],
    ['ON_BALANCE', 'On-balance'], ['OFF_BALANCE', 'Off-balance'], ['SFT', 'SFT'], ['DERIVATIVES', 'SA-CCR EAD'], ['TRADING', 'Trading'], ['STRUCTURES', 'Structures'],
    ['CCP_CLEARING', 'CCP'], ['TOTAL_BEFORE_CRM', 'Before CRM'], ['CRM_PROVIDER', 'As provider'], ['CRM_SFT', 'CRM SFT'], ['CRM_OTHER', 'CRM other'],
    ['AGGREGATE', 'Subject to limits'], ['AGGREGATE_PCT', '% Tier 1'], ['EXEMPT_TOTAL', 'Exempt'], ['EXEMPT_PCT', 'Exempt % Tier 1'], ['COMMENTS', 'Comments']];
  function drawOsfi() {
    const rows = state.osfi.filter((r) => r.SHEET === state.sheet);
    const cols = OSFI.filter((c) => c[0] !== (state.sheet === 'CONNECTED' ? 'COUNTERPARTY_NAME' : ''));   // the connected sheet names its common risk only
    grid('osfi', { fitRows: 16, getRowId: (r) => r.ROW_ID, rows: rows,
      columns: cols.map((c) => (['COMMON_RISK_NAME', 'COUNTERPARTY_NAME', 'CONNECTION_TYPE', 'COMMENTS'].includes(c[0]) ? txt(c[0], c[1], { width: c[0] === 'COMMENTS' ? 260 : 170 })
        : num(c[0], c[1], /PCT$/.test(c[0]) ? 'amount2' : (c[0] === 'SIB_INDICATOR' ? 'amount0' : 'amount0'), { width: 100 }))) });
  }
  function csv() {
    const rows = state.osfi.filter((r) => r.SHEET === state.sheet);
    const cell = (v) => { const s = v === null || v === undefined ? '' : String(v); return /[",\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s; };
    const text = [OSFI.map((c) => cell(c[1])).join(',')].concat(rows.map((r) => OSFI.map((c) => cell(r[c[0]])).join(','))).join('\n') + '\n';
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([text], { type: 'text/csv' }));
    a.download = 'osfi930-' + state.sheet.toLowerCase() + '-' + state.day + '.csv';
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  }

  // ---- Group: one counterparty or group -------------------------------------------------------------------------------------------------
  function explainEntity(id) {
    if (!id) { error('Name the group or counterparty to explain (as GRP-CP-001 or CP-007).'); return; }
    tab('group', true);
    say('Explaining ' + id + '…');
    error('');
    $('#lex-entity').value = id;
    ask('le-explain', Object.assign({ entity: id }, dayParams())).then((steps) => {
      state.steps = steps;
      state.entity = (steps[0] || {}).ENTITY_ID || id;
      state.allMembers = false;
      drawGroup();
      files();
      say((steps[0] || {}).ENTITY_NAME + ' of ' + (state.day || 'the latest quarter end') + ', computed on the server');
    }).catch(refused);
  }
  function drawGroup() {
    const steps = state.steps, e = state.rows.find((r) => r.LEVEL === 'ENTITY' && r.ENTITY_ID === state.entity) || {};
    const by = (label) => steps.find((s) => s.LABEL === label) || {};
    const exempt = !e.NET && e.EXEMPT_TOTAL;
    $('#lex-g-name').textContent = (e.ENTITY_NAME || (steps[0] || {}).ENTITY_NAME || '') + (e.ENTITY_TYPE === 'GROUP' ? ' (' + e.MEMBERS + ' entities)' : '');
    $('#lex-g-share').textContent = pc(exempt ? e.EXEMPT_SHARE_OF_TIER1 : (by('Share of Tier 1').VALUE !== undefined ? by('Share of Tier 1').VALUE : e.SHARE_OF_TIER1));
    const over = $('#lex-g-over');
    over.className = 'lex-over' + (e.BREACH ? ' lex-over-bad' : '');
    over.textContent = e.BREACH ? pc(e.OVER_SHARE) + ' over the ' + pc(e.LIMIT).replace('.0 %', ' %') + ' limit' : (exempt ? 'Exempt (B-2 ¶14: ' + e.EXEMPT_CODE + ')' : 'within its ' + pc(e.LIMIT).replace('.0 %', ' %') + ' limit');
    const flow = $('#lex-flow');
    flow.textContent = '';
    [['Gross exposure', 'Gross exposure', 'loans + derivatives (SA-CCR) + securities financing + off-balance × CCF'],
      ['Credit risk mitigation', 'Credit risk mitigation', 'eligible collateral, guarantees and netting (substitution)'],
      ['Exposure after mitigation', 'Exposure after mitigation', 'reported value']].forEach((f) => {
      const s = by(f[1]);
      if (s.VALUE === undefined) { return; }
      const li = document.createElement('li');
      li.className = 'lex-flow-step';
      li.innerHTML = '<span class="lex-k"></span><span class="lex-v"></span><span class="lex-s"></span><code class="lex-formula"></code>';
      li.querySelector('.lex-k').textContent = f[0];
      li.querySelector('.lex-v').textContent = (s.VALUE < 0 ? '− ' + mn(-s.VALUE) : mn(s.VALUE)) + ' m';
      li.querySelector('.lex-s').textContent = f[2];
      li.querySelector('.lex-formula').textContent = s.FORMULA || '';
      li.appendChild(para(s.PARA));
      flow.appendChild(li);
    });
    const members = state.rows.filter((r) => r.LEVEL === 'MEMBER' && r.ENTITY_ID === state.entity).sort((a, b) => (b.NET + b.EXEMPT_TOTAL) - (a.NET + a.EXEMPT_TOTAL));
    const shown = state.allMembers ? members : members.slice(0, 3);
    chart('lex-m-chart', { kind: 'bar', orient: 'horizontal', legend: 'none', labels: true,
      data: { rows: shown.slice().reverse().map((m) => ({ name: m.NAME + ' · ' + (REASON[m.LINK_REASON] || ''), net: Math.round(m.NET / 1e5) / 10 })) }, x: 'name', y: { field: 'net', format: 'amount0' } },
    Math.max(140, 30 * shown.length + 50));
    const list = $('#lex-m-list');
    list.textContent = '';
    shown.forEach((m) => line(list, m.COUNTERPARTY_ID, m.NAME + ' · ' + (REASON[m.LINK_REASON] || ''), '', '', mn(m.NET) + ' m', m.LINK_TEST || ''));
    const all = $('#lex-m-all');
    all.hidden = members.length <= 3;
    all.textContent = state.allMembers ? 'Show the largest 3' : 'Show all ' + members.length + ' members';
    const why = by('Why grouped');
    $('#lex-why').textContent = why.FORMULA ? why.FORMULA + ' ' : (e.ENTITY_TYPE === 'COUNTERPARTY' ? 'Not connected to another counterparty by control or economic interdependence (B-2 ¶63-71).' : '');
    if (why.PARA) { $('#lex-why').appendChild(para(why.PARA)); }
    ladder($('#lex-ladder'), steps);
  }

  // ---- the Playground -------------------------------------------------------------------------------------------------------------------
  function askPlay() {
    const p = Object.assign({ 'book-from': 'given', capital: [record(state.capital, CAPITAL_FIELDS)], counterparties: state.cps.map((r) => record(r, CP_FIELDS)),
      exposures: state.xs.map((r) => record(r, X_FIELDS)) }, state.whatIf);
    return ask('le-playground', p);
  }
  function recompute(why) {
    const n = ++state.busy;
    say('Computing on the server' + (why ? ': ' + why : '') + '…');
    error('');
    askPlay().then((rows) => {
      if (n !== state.busy) { return; }
      state.play = rows;
      drawPlay();
      const s = rows[0] || {};
      say('Computed on the server by the large-exposures engine · ' + (s.source || '') + ' · parameters version ' + (s.PARAMS_VERSION || ''));
    }).catch((e) => { if (n === state.busy) { refused(e); } });
  }
  function soon(why) { clearTimeout(state.timer); state.timer = setTimeout(() => recompute(why), 250); }
  const editsTo = (rows) => (tx) => { (tx.edits || []).forEach((e) => { const r = rows[Number(e.rowId)]; if (r) { r[e.field || e.colId] = e.value; } }); };
  function drawPlay() {
    const rows = state.play;
    grid('capital', { fitRows: 2, getRowId: () => 'capital', rows: [state.capital],
      columns: [txt('CAPITAL_ID', 'Capital', { editable: true }), num('TIER1', 'Tier 1', 'amount0', { editable: true, width: 150 }),
        txt('INSTITUTION_TYPE', 'The bank', { editable: true, options: ['DSIB', 'GSIB'] })],
      onEdit: (tx) => { (tx.edits || []).forEach((e) => { state.capital[e.field || e.colId] = e.value; }); soon('Tier 1'); } });
    grid('cps', { fitRows: 8, getRowId: (r) => r.id, rows: state.cps.map((r, i) => Object.assign({ id: String(i) }, r)),
      columns: [txt('COUNTERPARTY_ID', 'Id', { editable: true }), txt('NAME', 'Name', { editable: true, width: 160 }), txt('PARENT_ID', 'Parent', { editable: true }),
        num('VOTING_SHARE', 'Votes', 'amount2', { editable: true, width: 70 }), num('REVENUE_SHARE', 'Receipts', 'amount2', { editable: true, width: 80 }),
        txt('CONTROL_INDICATOR', 'Control', { editable: true, width: 70 }), txt('DEPENDENCE_INDICATOR', 'Dependence', { editable: true, width: 90 }),
        txt('SIB_STATUS', 'SIB', { editable: true, options: ['NONE', 'DSIB', 'GSIB'], width: 70 }), txt('EXEMPT_CODE', 'Exempt', { editable: true, width: 70 })],
      onRow: (row) => { state.selected = ['cps', Number(row.id)]; },
      onEdit: (tx) => { editsTo(state.cps)(tx); soon('an edited counterparty'); } });
    grid('xs', { fitRows: 12, getRowId: (r) => r.id, rows: state.xs.map((r, i) => Object.assign({ id: String(i) }, r)),
      columns: [txt('EXPOSURE_ID', 'Id', { editable: true }), txt('COUNTERPARTY_ID', 'Counterparty', { editable: true }),
        txt('EXPOSURE_TYPE', 'Type', { editable: true, options: ['ON_BALANCE', 'OFF_BALANCE', 'SFT', 'DERIVATIVE', 'TRADING', 'STRUCTURE', 'CCP_CLEARING'], width: 120 }),
        num('AMOUNT', 'Amount', 'amount0', { editable: true, width: 130 }), txt('CCF_CATEGORY', 'CCF category', { editable: true, width: 120 }),
        num('EAD_SUPPLIED', 'EAD supplied', 'amount0', { editable: true, width: 120 }),
        txt('CRM_TYPE', 'Mitigation', { editable: true, options: ['NONE', 'FINANCIAL_COLLATERAL', 'GUARANTEE', 'CREDIT_DERIVATIVE', 'NETTING'], width: 150 }),
        num('CRM_AMOUNT', 'Mitigation amount', 'amount0', { editable: true, width: 130 }), txt('CRM_PROVIDER_ID', 'Provider', { editable: true }),
        num('RESIDUAL_YEARS', 'Residual (y)', 'amount2', { editable: true, width: 90 }), num('CRM_ORIGINAL_YEARS', 'CRM original (y)', 'amount2', { editable: true, width: 110 }),
        num('CRM_RESIDUAL_YEARS', 'CRM residual (y)', 'amount2', { editable: true, width: 110 }), txt('EXEMPT_CODE', 'Exempt', { editable: true, width: 70 })],
      onRow: (row) => { state.selected = ['xs', Number(row.id)]; },
      onEdit: (tx) => { editsTo(state.xs)(tx); soon('an edited exposure'); } });
    grid('results', { fitRows: 10, getRowId: (r) => r.ROW_ID, rows: rows.filter((r) => r.LEVEL === 'ENTITY' || r.LEVEL === 'MEMBER'),
      columns: [txt('ENTITY_NAME', 'Group or counterparty', { width: 150 }), num('SHARE_OF_TIER1', '% Tier 1', 'pct2', { width: 80 }), num('LIMIT', 'Limit', 'pct0', { width: 60 }),
        txt('BREACH', 'Breach', { width: 64 }), txt('LEVEL', 'Level', { width: 76 }), txt('NAME', 'Member', { width: 150 }), txt('LINK_REASON', 'Why', { width: 100 }),
        num('GROSS', 'Gross', 'amount0', { width: 120 }), num('NET', 'After mitigation', 'amount0', { width: 130 }), num('EXEMPT_TOTAL', 'Exempt', 'amount0', { width: 120 }),
        num('OVER_AMOUNT', 'Over by', 'amount0', { width: 120 })],
      onRow: (row) => { if (row.ENTITY_ID) { state.whatIf.entity = row.ENTITY_ID; soon(row.ENTITY_ID + ' step by step'); } } });
    ladder($('#lex-play-ladder'), rows.filter((r) => r.LEVEL === 'STEP'));
    grid('params', { fitRows: 13, getRowId: (r) => r.LABEL, rows: rows.filter((r) => r.LEVEL === 'PARAM'),
      columns: [txt('LABEL', 'Parameter', { width: 200 }), txt('FORMULA', 'Value', { width: 320 }),
        num('VALUE', 'What-if', 'amount', { width: 90, editable: (row) => !!row.EDITABLE }), txt('PARA', 'B-2', { width: 150 }), txt('NOTE', 'Note', { width: 360 })],
      onEdit: (tx) => {
        (tx.edits || []).forEach((e) => { const name = WHAT_IF[e.rowId]; if (name && e.value !== null && e.value !== '' && e.value !== undefined) { state.whatIf[name] = Number(e.value); } });
        soon('a what-if parameter');
      } });
    $('#lex-play-note').textContent = (rows.find((r) => r.LEVEL === 'NOTE') || {}).NOTE || '';
  }
  /** Loads the demo book to edit (le-demo-book), then computes it. */
  function loadBook() {
    say('Reading the demo book…');
    error('');
    return ask('le-demo-book', {}).then((rows) => {
      state.capital = pick(rows.find((r) => r.LEVEL === 'CAPITAL') || {}, CAPITAL_FIELDS);
      state.cps = rows.filter((r) => r.LEVEL === 'COUNTERPARTY').map((r) => pick(r, CP_FIELDS));
      state.xs = rows.filter((r) => r.LEVEL === 'EXPOSURE').map((r) => pick(r, X_FIELDS));
      state.selected = null;
      recompute('the demo book');
    }).catch(refused);
  }

  // ---- Files ----------------------------------------------------------------------------------------------------------------------------
  function files() {
    const list = $('#lex-file-list'), d = (state.day || '').replace(/-/g, '');
    list.textContent = '';
    const add = (label, href) => { const li = document.createElement('li'), a = document.createElement('a'); a.href = href; a.textContent = label; li.appendChild(a); list.appendChild(li); };
    add('The large exposures of ' + state.day + ' (total)', root.dataset.view.replace('__ID__', 'LEX-' + d + '-TOTAL'));
    if (state.entity) { add(state.entity + ' of ' + state.day, root.dataset.view.replace('__ID__', 'LEX-' + d + '-E-' + state.entity)); }
    add('Tier 1 capital', root.dataset.capital.replace('__ID__', 'T1-BANK'));
    if (state.entity) { add('Counterparty ' + state.entity.replace(/^GRP-/, ''), root.dataset.counterparty.replace('__ID__', state.entity.replace(/^GRP-/, ''))); }
  }

  // ---- the controls ---------------------------------------------------------------------------------------------------------------------
  function tab(name, loading) {
    root.querySelectorAll('.lex-tab').forEach((x) => x.setAttribute('aria-selected', String(x.dataset.tab === name)));
    root.querySelectorAll('[data-panel]').forEach((p) => { p.hidden = p.dataset.panel !== name; });
    if (name === 'play' && !state.cps.length) { loadBook(); }
    if (name === 'group' && !loading && !state.steps.length) {
      const first = state.rows.find((r) => r.LEVEL === 'ENTITY' && r.RANK === 1);
      if (first) { explainEntity(first.ENTITY_ID); }
    }
    if (name === 'files') { files(); }
  }
  root.querySelectorAll('.lex-tab').forEach((b) => b.addEventListener('click', () => tab(b.dataset.tab)));
  root.querySelectorAll('.lex-seg').forEach((b) => b.addEventListener('click', () => { state.list = b.dataset.list; drawList(); }));
  $('#lex-day').addEventListener('change', (e) => loadDay(e.target.value));
  $('#lex-largest').addEventListener('change', (e) => { const n = Math.round(Number(e.target.value)); if (n >= 1 && n <= 500) { state.largest = n; loadDay(state.day); } else { error('The list holds 1 to 500.'); } });
  $('#lex-list').addEventListener('click', (e) => { const b = e.target.closest('[data-entity]'); if (b) { explainEntity(b.dataset.entity); } });
  root.addEventListener('click', (e) => {
    const b = e.target.closest('[data-act]');
    if (!b) { return; }
    const act = b.dataset.act;
    if (act === 'explain') { explainEntity($('#lex-entity').value.trim()); }
    else if (act === 'all-members') { state.allMembers = !state.allMembers; drawGroup(); }
    else if (act === 'sheet') { state.sheet = b.dataset.sheet; drawOsfi(); }
    else if (act === 'csv') { csv(); }
    else if (act === 'add-cp') {
      if (state.cps.length >= 50) { error('The Playground holds at most 50 counterparties.'); return; }
      state.cps.push({ COUNTERPARTY_ID: 'CP-NEW' + (state.cps.length + 1), NAME: 'New counterparty', SIB_STATUS: 'NONE' });
      recompute('a counterparty added');
    } else if (act === 'add-x') {
      if (state.xs.length >= 50) { error('The Playground holds at most 50 exposures.'); return; }
      state.xs.push({ EXPOSURE_ID: 'E-NEW' + (state.xs.length + 1), COUNTERPARTY_ID: (state.cps[0] || {}).COUNTERPARTY_ID, EXPOSURE_TYPE: 'ON_BALANCE', AMOUNT: 10000000 });
      recompute('an exposure added');
    } else if (act === 'remove') {
      if (!state.selected) { error('Click a counterparty or an exposure first, then Remove row.'); return; }
      const rows = state.selected[0] === 'cps' ? state.cps : state.xs;
      rows.splice(state.selected[1], 1); state.selected = null; recompute('a row removed');
    } else if (act === 'demo') { state.whatIf = {}; loadBook(); }
    else if (act === 'reset-params') { delete state.whatIf['reporting-threshold']; delete state.whatIf['limit-general']; recompute('the parameter file'); }
    else if (act === 'recompute') { recompute(''); }
  });

  loadDay('');
}());
