import { records, symptoms, inspectionChecks } from './data.js';
import { binarySearch, linearSearch, compareSorts, Roster } from './algorithms.js';

const app = document.querySelector('#app');
const dossier = document.querySelector('#dossier');
const hasOwn = (object, key) => Object.prototype.hasOwnProperty.call(object, key);
const recordById = new Map(records.map((record, index) => [record.record_id, { ...record, index }]));
const archive = [...recordById.values()];
const sortedById = [...archive].sort((a, b) => a.record_id - b.record_id);
const roster = new Roster();
const undo = [];
const queue = [];
let lastScreened;

const scan = { anomaly: false, started: false, selected: null, findings: new Set(), decision: null };
let motion = !window.matchMedia('(prefers-reduced-motion: reduce)').matches;
let scanTimer;
let auraTimer;
let sortRun;
let benchmarkWorker;
let benchmarkStatus = '';
let benchmarkResults = [];
let terminalStatus = `CSV loaded into array / ${records.length.toLocaleString()} visitor records`;
let terminalPage = 'terminal';
let sortOrder = 'ascending';
const classifications = [
  ['VERIFIED', 'HUMAN_VERIFIED'], ['SUSPECT', 'SUSPECT'],
  ['ANOMALIES', 'ANOMALY_CONFIRMED'], ['UNSCREENED', 'UNSCREENED'],
];

const terminalPages = {
  terminal: 'Overview',
  records: 'Visitor records',
  roster: 'Safe unit roster',
  queue: 'Stairwell queue',
  search: 'Search comparison',
  sort: 'Sorting laboratory',
  benchmark: 'Speed benchmark',
  guide: 'Anomaly Symptoms',
};
const symptomImage = (name, flagged) => `assets/${name.toLowerCase().replace(/ /g, '-')}-${flagged ? 'flagged' : 'clear'}.webp`;
const motionControl = () => `<label class="motion"><input type="checkbox" data-motion ${motion ? 'checked' : ''}> Motion</label>`;
function scene() {
  if (!scan.anomaly) return 'assets/stairwell-visitor.webp';
  return scan.started ? 'assets/stairwell-anomaly.webp' : 'assets/stairwell-woman.webp';
}
const statusText = status => status.replace(/_/g, ' ');
const title = (name, description) => `<h1 tabindex="-1">${name}</h1><p class="subhead">${description}</p>`;
const button = (label, action, style = '') => `<button type="button" data-action="${action}" class="${style}">${label}</button>`;
const message = (initial = '', panel = false) =>
  `<p class="result ${panel ? 'result-panel' : ''}" id="notice" role="status">${initial}</p>`;
const idInput = value => `<label class="field">Record ID<input id="record-id" name="record-id" type="text" inputmode="numeric" autocomplete="off" value="${value}"></label>`;

function currentPage() {
  return location.hash.slice(1) || 'home';
}

function homePage() {
  const cameraStatus = scanTimer ? 'THERMAL SWEEP'
    : scan.decision ? scan.decision.replace(' · ', '\n')
    : scan.started ? `${scan.anomaly ? 'NO HEAT RETURN' : 'WARM SIGNATURE'}\nINSPECTION REQUIRED`
    : 'FIGURE DETECTED';
  const cameraColor = !scanTimer && scan.started ? (scan.anomaly ? 'alert' : 'warm') : '';
  const label = scan.decision ? 'Scan next visitor' : scan.started ? 'Review checklist' : 'Scan visitor';
  return `<section class="hero ${scanTimer ? 'scanning' : ''} ${motion ? 'motion-enabled' : ''}" ${currentPage() === 'inspection' ? 'inert aria-hidden="true"' : ''}>
    <div class="scene">
      <img src="${scene()}" alt="">
      <span class="camera-lamp" aria-hidden="true"></span>
      <div class="camera-overlay ${cameraColor}">
        <button type="button" class="reticle" data-action="start-scan" aria-label="${label} in camera view" ${scanTimer ? 'disabled' : ''}></button>
        <div class="camera-status" role="status">${cameraStatus}</div>
      </div>
    </div>
    <div class="scanlines" aria-hidden="true"></div>
    <div class="camera-label">CAM 03 / STAIRWELL B</div>
    <div class="hero-content">
      <h1 tabindex="-1">CONDO 416</h1>
      <p class="eyebrow">Quarantine &amp; anomaly screening</p>
      <div class="title-actions">
        <a class="button" href="#${terminalPage}">Enter the terminal</a>
        <button type="button" data-action="start-scan" ${scanTimer ? 'disabled' : ''}>${label}</button>
        <a class="button" href="#guide">Anomaly Symptoms</a>
        ${button('Credits', 'credits')}
        ${button('Exit', 'exit')}
      </div>
      ${motionControl()}
    </div>
  </section>`;
}

function finishScan() {
  clearTimeout(scanTimer);
  scanTimer = null;
  scan.started = true;
  if (currentPage() === 'inspection') render(true);
  else location.hash = 'inspection';
}

function beginScan() {
  if (scanTimer) return;
  const nextVisitor = Boolean(scan.decision);
  if (nextVisitor) {
    scan.anomaly = !scan.anomaly;
    scan.started = false;
    scan.decision = null;
    scan.selected = null;
    scan.findings.clear();
  }
  if (!scan.started && motion) {
    scanTimer = setTimeout(finishScan, 1980);
    if (currentPage() === 'inspection') location.hash = 'home';
    else render();
  } else finishScan();
}

function inspectionContent() {
  if (!scan.started) scan.started = true;
  const complete = scan.findings.size === inspectionChecks.length;
  const selected = inspectionChecks.find(([name]) => name === scan.selected);
  const reading = selected ? selected[scan.anomaly ? 2 : 1] : 'Choose a check to view the camera feed.';
  const verdict = scan.decision || (scan.anomaly ? 'ANOMALY DETECTED · LOCK THE DOOR' : 'HUMAN VERIFIED · ENTRY PERMITTED');
  const buttons = inspectionChecks.map(([name], index) => {
    const label = name === 'Aura Cam' ? 'Scan aura' : `Inspect ${name.toLowerCase()}`;
    const checked = scan.findings.has(name) ? (scan.anomaly ? 'Flagged' : 'Clear') : '';
    return `<button type="button" data-check="${index}" aria-pressed="${name === scan.selected}" ${auraTimer ? 'disabled' : ''}>
      ${checked ? `${name} · ${checked}` : label}</button>`;
  }).join('');
  const image = selected ? symptomImage(scan.selected, scan.anomaly)
    : `assets/portrait-${scan.anomaly ? 'anomaly' : 'visitor'}.webp`;
  const evidence = auraTimer ? `<p>Aura scanner acquiring a return…</p><progress aria-label="Aura scan in progress"></progress>`
    : `${selected ? `<h3>${scan.selected}</h3>` : ''}
       <img class="${selected ? 'close-up' : 'portrait'}" src="${image}" alt="${selected ? scan.selected + ' camera illustration' : 'Stairwell camera view of the visitor'}">
       <p class="${selected && scan.anomaly ? 'alert' : ''}">${reading}</p>`;
  return `<a class="button quiet inspection-close" href="#home" aria-label="Close inspection">×</a>
    <h2 id="inspection-title" tabindex="-1">Visitor inspection</h2>
    <p class="subhead">${scan.anomaly ? 'Visitor 02 · No heat return' : 'Visitor 01 · Warm return'}</p>
    <div class="inspection-grid">
      <div class="check-list" aria-label="Inspection checks">${buttons}</div>
      <div class="evidence" aria-live="polite">${evidence}</div>
    </div>
    <p class="subhead inspection-progress">${scan.findings.size}/${inspectionChecks.length} checks complete · ${scan.anomaly ? scan.findings.size : 0} symptoms flagged</p>
    ${complete ? `<p class="verdict ${scan.anomaly ? 'alert' : ''}" role="status">${verdict}</p>` : ''}
    ${complete && !scan.decision ? button(scan.anomaly ? 'Lock the door' : 'Let visitor in', 'decide', scan.anomaly ? 'danger' : 'primary') : ''}
    ${scan.decision ? button('Scan next visitor', 'start-scan', 'primary') : ''}`;
}

function guidePage() {
  return `${title('Anomaly Symptoms', 'Fictional field guide · Select an image to inspect the camera evidence.')}
    <div class="guide-grid">${symptoms.map(([name, symptom], index) =>
      `<button class="symptom-card" type="button" data-symptom="${index}" aria-label="Inspect ${name}: ${symptom}"><img src="${symptomImage(name, true)}" alt=""><span>${name}</span></button>`
    ).join('')}</div>`;
}

function recordTable(rows, { empty, showIndex = false, pickId = false } = {}) {
  const headers = [...(showIndex ? ['Index'] : []), 'ID', 'Visitor', 'Zone', 'Score', 'Classification', 'Observation'];
  return `<div class="table-wrap" tabindex="0" role="region" aria-label="Visitor records">
    <table class="record-table"><thead><tr>${headers.map(header => `<th scope="col">${header}</th>`).join('')}</tr></thead>
    <tbody>${!rows.length && empty ? `<tr><td class="empty" colspan="${headers.length}">${empty}</td></tr>` : ''}
    ${rows.map(record => `<tr data-status="${record.status}" data-record="${record.record_id}">
      ${showIndex ? `<td>${record.index}</td>` : ''}<td>${pickId ? `<button type="button" class="link-button" data-pick-id="${record.record_id}" aria-label="Use record ID ${record.record_id}">${record.record_id}</button>` : record.record_id}</td>
      <td><button type="button" class="link-button" data-dossier="${record.record_id}">${record.name}</button></td>
      <td>${record.unit_or_zone}</td><td>${record.suspicion_score}</td><td>${statusText(record.status)}</td><td>${record.notes}</td></tr>`).join('')}</tbody></table>
  </div>`;
}

function overviewPage() {
  const stats = [['RECORDS', records.length], ...classifications.map(([label, status]) =>
    [label, records.filter(record => record.status === status).length])];
  return `${title('Night watch', 'Unit 416 · Fictional screening archive')}
    <figure class="hallway"><img src="assets/corridor.webp" alt="Camera 03, hallway outside Unit 416"><span aria-hidden="true"></span></figure>
    <div class="stats">${stats.map(([label, count], index) => `<div class="panel" data-stat="${index}"><small>${label}</small><strong>${count.toLocaleString()}</strong></div>`).join('')}</div>
    <p class="subhead">UNIT ROSTER: ${roster.size}　 |　 QUEUE: ${queue.length}　 |　 UNDO: ${undo.length}</p>
    <p class="table-caption">Initial records · Select a visitor to open a dossier</p>${recordTable(archive.slice(0, 5))}`;
}

function recordsPage() {
  return `${title('Visitor records', 'CSV loaded into array · 1,000 rows. Index starts at 0.')}
    <div class="archive-actions">${button('Save dataset CSV', 'dataset-csv')}</div>
    <form class="actions" id="records-form"><label class="field">Search by name or ID<input type="search" id="name-filter" autocomplete="off" placeholder="e.g. Kurosawa or 1005"></label>
    <label class="field">Classification<select id="status-filter"><option value="">All classifications</option>
      ${classifications.map(([, status]) => `<option value="${status}">${statusText(status)}</option>`).join('')}</select></label>
    <button class="primary" type="submit">Search</button>
    ${button('Reset filter', 'reset-filter')}</form>
    <p class="result" id="match-count" role="status"></p><div class="results-area" id="record-results"></div>`;
}

function updateRecords() {
  const query = document.querySelector('#name-filter').value.trim().toLowerCase();
  const status = document.querySelector('#status-filter').value;
  const matches = archive.filter(record => {
    return (!status || status === record.status)
      && (record.name.toLowerCase().includes(query) || String(record.record_id) === query);
  });
  document.querySelector('#match-count').textContent = `${matches.length.toLocaleString()} ${matches.length === 1 ? 'match' : 'matches'}`;
  document.querySelector('#record-results').innerHTML = recordTable(matches, { empty: 'No records match this search.', showIndex: true });
}

function rosterPage() {
  return `${title('Safe unit roster', 'A singly linked list stores admitted visitors. Undo restores the most recent roster change.')}
    <form class="actions" id="roster-form">${idInput(1001)}
    <button class="primary" type="submit">Admit</button>${button('Remove', 'remove')}${button('Undo last action', 'undo')}</form>
    ${message()}<div class="results-area" id="roster-results"></div>`;
}

function updateRoster() {
  document.querySelector('#roster-results').innerHTML = `<p class="table-caption">HEAD → ${roster.size} NODE(S) → NULL　 |　 UNDO STACK: ${undo.length}</p>
    ${recordTable([...roster], { pickId: true })}`;
}

function queuePage() {
  return `${title('Stairwell screening line', 'FIFO QUEUE / The first visitor in is the first visitor screened.')}
    <form class="actions" id="queue-form">${idInput(1005)}
    <button class="primary" type="submit">Enqueue</button>${button('Screen next / Dequeue', 'dequeue')}</form>
    ${message()}<div class="results-area" id="queue-results"></div>`;
}

function updateQueue() {
  document.querySelector('#queue-results').innerHTML = `<p class="table-caption">Front: ${queue[0]?.name ?? 'Empty'} · Waiting: ${queue.length}</p>
    ${recordTable(queue, { pickId: true })}
    <div class="inspection-actions"><button type="button" data-action="last-screened" ${lastScreened ? '' : 'disabled'}>View last screened</button></div>`;
}

function searchPage() {
  return `${title('Search comparison', 'Compare linear search O(n) with binary search O(log n). Binary search uses an ID-sorted array.')}
    <form class="actions" id="search-form">${idInput(1999)}<button class="primary" type="submit">Compare algorithms</button></form>
    ${message('Enter a record ID to compare.', true)}<div class="results-area" id="search-results">${recordTable([])}</div>`;
}

function sortPage() {
  return `${title('Sorting laboratory', 'Compare selection sort O(n²) and merge sort O(n log n) on the same 1,000 suspicion scores.')}
    <div class="actions"><label class="field">Order<select id="sort-order">
      <option value="ascending">Lowest score first</option><option value="descending">Highest score first</option></select></label>
      ${button('Run both sorts', 'sort', 'primary')}</div>
    ${message('Ready to sort all records.', true)}<div class="results-area" id="sort-results">${recordTable([])}</div>`;
}

function updateSort() {
  if (!sortRun) return;
  const list = sortOrder === 'descending' ? [...sortRun.rows].reverse() : sortRun.rows;
  document.querySelector('#sort-results').innerHTML = recordTable(list);
  notify(`Selection: ${sortRun.selectionMs.toFixed(3)} ms · Merge: ${sortRun.mergeMs.toFixed(3)} ms\n${list.length.toLocaleString()} records sorted · ${sortRun.verified ? 'Score order verified' : 'Score order differs'}`);
}

function benchmarkPage() {
  return `${title('Speed benchmark', 'Measure both sorts on 1,000, 10,000, and 100,000 synthetic scores. The largest selection sort can take a while. You can use other pages during the run.')}
    <div class="actions"><button type="button" id="benchmark-run" data-action="benchmark" class="primary">Run benchmark</button>
    <button type="button" id="benchmark-cancel" data-action="cancel-benchmark">Cancel run</button>
    <button type="button" id="benchmark-export" data-action="benchmark-csv">Save results CSV</button></div>
    ${message()}<div class="results-area" id="benchmark-results"></div>`;
}

function updateBenchmark() {
  if (currentPage() !== 'benchmark') return;
  document.querySelector('#benchmark-run').disabled = Boolean(benchmarkWorker);
  document.querySelector('#benchmark-cancel').hidden = !benchmarkWorker;
  document.querySelector('#benchmark-export').disabled = benchmarkResults.length !== 3 || Boolean(benchmarkWorker);
  notify(benchmarkStatus);
  document.querySelector('#benchmark-results').innerHTML = `<div class="table-wrap"><table>
    <thead><tr><th scope="col">Records</th><th scope="col">Selection (ms)</th><th scope="col">Merge (ms)</th><th scope="col">Faster sort</th></tr></thead>
    <tbody>${benchmarkResults.map(row => `<tr><td>${row.size.toLocaleString()}</td>
      <td>${row.selectionMs.toFixed(3)}</td><td>${row.mergeMs.toFixed(3)}</td>
      <td>${row.mergeMs < row.selectionMs ? 'Merge sort' : row.selectionMs < row.mergeMs ? 'Selection sort' : 'Tie'}</td></tr>`).join('')}</tbody></table></div>`;
}

const pageContent = {
  terminal: overviewPage, records: recordsPage, roster: rosterPage, queue: queuePage,
  search: searchPage, sort: sortPage, benchmark: benchmarkPage, guide: guidePage,
};
const pageUpdates = {
  records: updateRecords, roster: updateRoster, queue: updateQueue, benchmark: updateBenchmark,
  sort: () => {
    document.querySelector('#sort-order').value = sortOrder;
    updateSort();
  },
};

function showDialog(dialog, initialFocus) {
  if (typeof dialog.showModal === 'function') {
    dialog.showModal();
  } else {
    dialog.setAttribute('open', '');
    dialog.setAttribute('role', 'dialog');
    dialog.setAttribute('aria-modal', 'true');
    dialog.classList.add('dialog-fallback');
    if (dialog === dossier) app.setAttribute('inert', '');
  }
  initialFocus.focus({ preventScroll: true });
}

function closeDossier() {
  if (!dossier.hasAttribute('open')) return;
  if (dossier.classList.contains('dialog-fallback')) {
    dossier.removeAttribute('open');
    app.removeAttribute('inert');
  } else {
    dossier.close();
  }
}

function updateInspection(focusSelector) {
  const inspection = document.querySelector('#inspection');
  const scrollTop = inspection.scrollTop;
  inspection.innerHTML = inspectionContent();
  inspection.scrollTop = scrollTop;
  const control = inspection.querySelector(focusSelector);
  if (control) control.focus({ preventScroll: true });
}

function render(focus = false) {
  const page = currentPage();
  if (page === 'inspection') {
    app.innerHTML = homePage() + '<dialog id="inspection" aria-labelledby="inspection-title"></dialog>';
    updateInspection('#inspection-title');
    const inspection = document.querySelector('#inspection');
    inspection.addEventListener('cancel', event => {
      event.preventDefault();
      location.hash = 'home';
    });
    showDialog(inspection, inspection.querySelector('#inspection-title'));
  } else if (hasOwn(pageContent, page)) {
    terminalPage = page;
    const tabs = Object.entries(terminalPages).map(([id, label]) =>
      `<a href="#${id}" ${id === page ? 'aria-current="page"' : ''}>${label}</a>`).join('');
    app.innerHTML = `<div class="terminal ${motion ? 'motion-enabled' : ''}">
      <header class="terminal-header"><a href="#home" class="terminal-brand">CONDO 416</a>
        <span>Quarantine &amp; Anomaly Screening</span>
        <div class="terminal-controls">${motionControl()}${button('Credits', 'credits')}</div>
      </header>
      <div class="navigation-sweep" aria-hidden="true"></div>
      <div class="terminal-body">
        <nav class="tabs" aria-label="Terminal pages">${tabs}<a href="#home" class="main-menu">Main menu</a></nav>
        <section class="terminal-content">${pageContent[page]()}</section>
      </div>
      <footer id="terminal-status"></footer>
    </div>`;
    document.querySelector('#terminal-status').textContent = terminalStatus;
    if (pageUpdates[page]) pageUpdates[page]();
  } else if (page === 'exit') {
    app.innerHTML = `<section class="exit-screen"><h1 tabindex="-1">Session ended</h1>
      <a class="button" href="#home">Return to title screen</a></section>`;
  } else {
    app.innerHTML = homePage();
  }
  if (focus && page !== 'inspection') app.querySelector('h1').focus({ preventScroll: true });
}

function notify(text) {
  document.querySelector('#notice').textContent = text;
  if (text) {
    terminalStatus = text.split('\n')[0];
    document.querySelector('#terminal-status').textContent = terminalStatus;
  }
}

function readRecordId() {
  const value = document.querySelector('#record-id').value.trim();
  if (!/^\d+$/.test(value) || !Number.isSafeInteger(Number(value))) {
    notify('Enter a whole-number record ID, for example 1005.');
    return null;
  }
  return Number(value);
}

function getRecord(id) {
  if (id === null) return null;
  const record = recordById.get(id);
  if (!record) notify(`Record ID ${id} was not found. Use an ID from 1001 to 2000.`);
  return record;
}

function showDossier(title, content) {
  document.querySelector('#dossier-title').textContent = title;
  document.querySelector('#dossier-content').innerHTML = content;
  showDialog(dossier, dossier.querySelector('button'));
}

function openDossier(record) {
  showDossier(record.name, `<dl>
    <dt>Record ID</dt><dd>${record.record_id}</dd><dt>Unit / zone</dt><dd>${record.unit_or_zone}</dd>
    <dt>Suspicion score</dt><dd>${record.suspicion_score}/100</dd><dt>Status</dt><dd>${statusText(record.status)}</dd>
    <dt>Notes</dt><dd>${record.notes}</dd></dl>`);
}

function saveCsv(filename, rows) {
  const csv = rows.map(row => row.map(value => `"${String(value).replace(/"/g, '""')}"`).join(',')).join('\r\n');
  const url = URL.createObjectURL(new Blob([csv], { type: 'text/csv;charset=utf-8' }));
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

function finishBenchmark(status) {
  benchmarkWorker.terminate();
  benchmarkWorker = null;
  benchmarkStatus = status;
  updateBenchmark();
}

function startBenchmark() {
  if (benchmarkWorker) return;
  benchmarkResults = [];
  benchmarkStatus = 'Benchmark running…';
  try {
    benchmarkWorker = new Worker(new URL('./benchmark.js', import.meta.url), { type: 'module' });
  } catch {
    benchmarkStatus = 'The browser could not start the benchmark.';
    updateBenchmark();
    return;
  }
  benchmarkWorker.onmessage = ({ data }) => {
    if (data.done) finishBenchmark('Benchmark complete. All score orders verified.');
    else if (data.error) finishBenchmark(data.error);
    else {
      benchmarkResults.push(data);
      updateBenchmark();
    }
  };
  benchmarkWorker.onerror = () => finishBenchmark('The browser could not run the benchmark.');
  benchmarkWorker.postMessage('run');
  updateBenchmark();
}

const actions = {
  'start-scan': beginScan,
  exit: () => {
    history.replaceState(null, '', '#exit');
    location.reload();
  },
  credits: () => {
    showDossier('Programmer credits', `<p>Data Structures and Algorithms</p><ul>
      <li>Dataset generation and array loader</li>
      <li>Linked list, undo stack, and queue</li>
      <li>Linear and binary search, selection sort</li>
      <li>Merge sort and benchmark testing</li>
    </ul>`);
  },
  decide: () => {
    if (scan.findings.size !== inspectionChecks.length || scan.decision) return;
    scan.decision = scan.anomaly ? 'ANOMALY DETECTED · DOOR LOCKED' : 'HUMAN VERIFIED · VISITOR ADMITTED';
    updateInspection('[data-action="start-scan"]');
  },
  'reset-filter': () => {
    const input = document.querySelector('#name-filter');
    input.value = '';
    document.querySelector('#status-filter').value = '';
    input.focus();
    updateRecords();
  },
  'dataset-csv': () => {
    const headers = ['record_id', 'name', 'unit_or_zone', 'suspicion_score', 'status', 'notes'];
    saveCsv('condo_screening_records.csv', [headers, ...records.map(record => headers.map(header => record[header]))]);
  },
  remove: () => {
    const record = getRecord(readRecordId());
    if (!record) return;
    const removed = roster.remove(record.record_id);
    if (!removed) return notify('Visitor is not in the roster.');
    undo.push({ kind: 'remove', ...removed });
    updateRoster();
    notify(`Removed ${record.name}.`);
  },
  undo: () => {
    const previous = undo.pop();
    if (!previous) return notify('Undo stack is empty.');
    const { kind, record, position } = previous;
    if (kind === 'admit') roster.remove(record.record_id);
    else roster.insert(record, position);
    updateRoster();
    notify(`Restored the roster before the last change for ${record.name}.`);
  },
  dequeue: () => {
    const next = queue.shift();
    if (!next) return notify('Queue is empty.');
    lastScreened = next;
    updateQueue();
    notify(`Now screening ${next.name}.`);
    openDossier(next);
  },
  'last-screened': () => openDossier(lastScreened),
  sort: () => {
    const compared = compareSorts(archive.map(record => record.suspicion_score));
    const byScore = new Map();
    for (const record of archive) {
      if (!byScore.has(record.suspicion_score)) byScore.set(record.suspicion_score, []);
      byScore.get(record.suspicion_score).push(record);
    }
    const orderedScores = new Set(compared.merged);
    const rows = [...orderedScores].flatMap(score => byScore.get(score));
    sortRun = { ...compared, rows };
    updateSort();
  },
  benchmark: startBenchmark,
  'cancel-benchmark': () => {
    if (benchmarkWorker) finishBenchmark('Benchmark cancelled.');
  },
  'benchmark-csv': () => {
    if (benchmarkResults.length !== 3 || benchmarkWorker) return;
    saveCsv('Condo416-benchmark.csv', [
      ['records', 'selection_ms', 'merge_ms', 'verification'],
      ...benchmarkResults.map(row => [row.size, row.selectionMs.toFixed(3), row.mergeMs.toFixed(3), 'Verified']),
    ]);
  },
};

app.addEventListener('click', event => {
  const target = event.target.closest('button');
  if (!target) return;
  if (target.dataset.dossier) {
    openDossier(recordById.get(Number(target.dataset.dossier)));
  } else if (target.dataset.pickId) {
    document.querySelector('#record-id').value = target.dataset.pickId;
    notify(`Selected record ID ${target.dataset.pickId}.`);
  } else if (target.dataset.symptom !== undefined) {
    const [name, symptom, detail] = symptoms[Number(target.dataset.symptom)];
    showDossier(name, `<img class="guide-evidence" src="${symptomImage(name, true)}" alt="">
      <h3>${symptom}</h3><p>${detail}</p>`);
  } else if (target.dataset.check !== undefined) {
    const index = Number(target.dataset.check);
    const [name] = inspectionChecks[index];
    const finish = () => {
      auraTimer = null;
      scan.findings.add(name);
      scan.selected = name;
      if (currentPage() === 'inspection') {
        updateInspection(`[data-check="${index}"]`);
      }
    };
    if (name === 'Aura Cam' && !scan.findings.has(name) && motion) {
      auraTimer = setTimeout(finish, 520);
      updateInspection('#inspection-title');
    } else finish();
  } else if (hasOwn(actions, target.dataset.action)) {
    actions[target.dataset.action]();
  }
});

app.addEventListener('dblclick', event => {
  const row = event.target.closest('[data-record]');
  if (row && !event.target.closest('button')) openDossier(recordById.get(Number(row.dataset.record)));
});

app.addEventListener('submit', event => {
  event.preventDefault();
  if (event.target.id === 'records-form') return updateRecords();
  const id = readRecordId();
  if (event.target.id === 'search-form') {
    if (id === null) {
      document.querySelector('#search-results').innerHTML = recordTable([]);
      return;
    }
    const linearStart = performance.now();
    const linear = linearSearch(archive, id);
    const linearTime = (performance.now() - linearStart) * 1000;
    const binaryStart = performance.now();
    const binary = binarySearch(sortedById, id);
    const binaryTime = (performance.now() - binaryStart) * 1000;
    const match = archive[linear.index];
    notify(`Linear search · Index ${linear.index} · ${linear.comparisons} comparisons · ${linearTime.toFixed(2)} µs\nBinary search · Index ${binary.index} · ${binary.comparisons} comparisons · ${binaryTime.toFixed(2)} µs\n${match ? `Match found: ${match.name}` : 'No match found.'}`);
    document.querySelector('#search-results').innerHTML = recordTable(match ? [match] : []);
    return;
  }
  const record = getRecord(id);
  if (!record) return;
  if (event.target.id === 'roster-form') {
    if ([...roster].includes(record)) return notify('Roster already contains that visitor.');
    roster.insert(record);
    undo.push({ kind: 'admit', record });
    updateRoster();
    notify(`Admitted ${record.name}.`);
  } else if (event.target.id === 'queue-form') {
    if (queue.includes(record)) return notify('Visitor already in the queue.');
    queue.push(record);
    updateQueue();
    notify(`Queued ${record.name}.`);
  }
});
app.addEventListener('input', event => {
  if (event.target.id === 'name-filter') updateRecords();
});
app.addEventListener('change', event => {
  if (event.target.id === 'sort-order') {
    sortOrder = event.target.value;
    updateSort();
  }
  if (event.target.id === 'status-filter') updateRecords();
  if (event.target.matches('[data-motion]')) {
    motion = event.target.checked;
    document.querySelector('.terminal, .hero')?.classList.toggle('motion-enabled', motion);
    if (!motion && scanTimer) finishScan();
  }
});
dossier.querySelector('form').addEventListener('submit', event => {
  event.preventDefault();
  closeDossier();
});
document.addEventListener('keydown', event => {
  if (!document.querySelector('dialog[open]')) {
    if (event.key === 'F1') {
      event.preventDefault();
      actions.credits();
      return;
    }
    if (event.altKey && /^[1-8]$/.test(event.key)) {
      event.preventDefault();
      location.hash = Object.keys(terminalPages)[Number(event.key) - 1];
      return;
    }
  }
  if (event.key !== 'Escape') return;
  if (dossier.matches('.dialog-fallback[open]')) closeDossier();
  else if (document.querySelector('#inspection.dialog-fallback[open]')) location.hash = 'home';
});
window.addEventListener('hashchange', () => {
  closeDossier();
  if (scanTimer && !['home', 'inspection'].includes(currentPage())) {
    clearTimeout(scanTimer);
    scanTimer = null;
  }
  if (auraTimer && currentPage() !== 'inspection') {
    clearTimeout(auraTimer);
    auraTimer = null;
  }
  window.scrollTo(0, 0);
  render(true);
});

render();
