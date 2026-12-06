import { records, symptoms, inspectionChecks } from './data.js';
import { binarySearch, linearSearch, compareSorts, Roster } from './algorithms.js';

const app = document.querySelector('#app');
const dossier = document.querySelector('#dossier');
const recordById = new Map(records.map((record, index) => [record.record_id, { ...record, index }]));
const archive = [...recordById.values()];
const sortedById = [...archive].sort((a, b) => a.record_id - b.record_id);
const roster = new Roster();
const undo = [];
const queue = [];
let lastScreened;

const scan = { anomaly: false, started: false, selected: null, findings: new Set(), decision: null };
let sortRun;
let benchmarkWorker;
let benchmarkStatus = '';
let benchmarkResults = [];

const terminalPages = {
  terminal: 'Overview',
  records: 'Visitor records',
  roster: 'Safe unit roster',
  queue: 'Stairwell queue',
  search: 'Search comparison',
  sort: 'Sorting lab',
  benchmark: 'Speed benchmark',
};
const scene = () => `assets/stairwell-${scan.anomaly ? 'anomaly' : 'visitor'}.webp`;
const statusText = status => status.replaceAll('_', ' ');
const title = (name, description) => `<h1 tabindex="-1">${name}</h1><p class="subhead">${description}</p>`;
const button = (label, action, style = '') => `<button type="button" data-action="${action}" class="${style}">${label}</button>`;
const message = () => '<p class="result" id="notice" role="status"></p>';
const idInput = value => `<label class="field">Record ID<input id="record-id" type="number" step="1" value="${value}" required></label>`;

function currentPage() {
  return location.hash.slice(1) || 'home';
}

function homePage() {
  const cameraStatus = scan.decision ?? (scan.started ? 'Inspection required' : 'Figure detected');
  const label = scan.decision ? 'Scan next visitor' : scan.started ? 'Review checklist' : 'Scan visitor';
  return `<section class="hero">
    <img src="${scene()}" alt="">
    <div class="camera-label">CAM 03 / STAIRWELL B</div>
    <div class="hero-content">
      <p class="eyebrow">Quarantine &amp; anomaly screening</p>
      <h1 tabindex="-1">CONDO 416</h1>
      <p class="hero-copy">A visitor is waiting outside Unit 416. Check the camera readings before you open the door.</p>
      <div class="actions">${button(label, 'start-scan', 'primary')}<a class="button" href="#terminal">Enter the terminal</a></div>
      <p class="camera-status ${scan.anomaly ? 'alert' : ''}">${cameraStatus}</p>
    </div>
  </section>`;
}

function beginScan() {
  if (scan.decision) {
    scan.anomaly = !scan.anomaly;
    scan.decision = null;
    scan.selected = null;
    scan.findings.clear();
  }
  scan.started = true;
  location.hash = 'inspection';
}

function inspectionPage() {
  if (!scan.started) scan.started = true;
  const complete = scan.findings.size === inspectionChecks.length;
  const selected = inspectionChecks.find(([name]) => name === scan.selected);
  const reading = selected ? selected[scan.anomaly ? 2 : 1] : 'Choose a check to review the camera reading.';
  const verdict = scan.decision || (scan.anomaly ? 'Anomaly detected · Lock the door' : 'Human verified · Entry permitted');
  const buttons = inspectionChecks.map(([name], index) => {
    const label = name === 'Aura Cam' ? 'Scan aura' : `Inspect ${name.toLowerCase()}`;
    const checked = scan.findings.has(name) ? (scan.anomaly ? 'Flagged' : 'Clear') : '';
    return `<button type="button" data-check="${index}" aria-pressed="${name === scan.selected}">
      <span>${label}</span>${checked ? `<small>${checked}</small>` : ''}</button>`;
  }).join('');
  return `<section class="wrap">
    <p class="eyebrow">CAM 03 / STAIRWELL B</p>
    ${title('Visitor inspection', scan.anomaly ? 'Visitor 02 · No heat return' : 'Visitor 01 · Warm thermal return')}
    <div class="inspection-grid">
      <div class="panel check-list" aria-label="Inspection checks">${buttons}</div>
      <div class="panel evidence">
        <img src="${scene()}" alt="Stairwell camera view of the visitor">
        <div aria-live="polite"><h2>${scan.selected ?? 'Camera evidence'}</h2>
        <p class="${selected && scan.anomaly ? 'alert' : ''}">${reading}</p>
        <p class="subhead">${scan.findings.size}/${inspectionChecks.length} checks complete · ${scan.anomaly ? scan.findings.size : 0} flagged</p>
        ${complete ? `<p class="verdict ${scan.anomaly ? 'alert' : ''}">${verdict}</p>` : ''}</div>
        ${complete && !scan.decision ? button(scan.anomaly ? 'Lock the door' : 'Let visitor in', 'decide', scan.anomaly ? 'danger' : 'primary') : ''}
        ${scan.decision ? button('Scan next visitor', 'start-scan', 'primary') : ''}
      </div>
    </div>
    <div class="inspection-actions"><a class="button quiet" href="#home">Main menu</a></div>
  </section>`;
}

function guidePage() {
  return `<section class="wrap">
    ${title('Anomaly symptoms', 'Field guide for the fictional Condo 416 cameras and sensors.')}
    <div class="guide-grid">${symptoms.map(([name, symptom, detail]) =>
      `<article class="panel"><p class="eyebrow">${name}</p><h2>${symptom}</h2><p>${detail}</p></article>`
    ).join('')}</div>
    <a class="button quiet" href="#home">Main menu</a>
  </section>`;
}

function recordTable(rows, empty = 'No records to show.', showIndex = false) {
  if (!rows.length) return `<p class="empty">${empty}</p>`;
  const headers = [...(showIndex ? ['Index'] : []), 'Record ID', 'Name', 'Unit / zone', 'Score', 'Status'];
  return `<div class="table-wrap" tabindex="0" role="region" aria-label="Visitor records">
    <table><thead><tr>${headers.map(header => `<th scope="col">${header}</th>`).join('')}</tr></thead>
    <tbody>${rows.map(record => `<tr>
      ${showIndex ? `<td>${record.index}</td>` : ''}<td>${record.record_id}</td>
      <td><button type="button" class="link-button" data-dossier="${record.record_id}">${record.name}</button></td>
      <td>${record.unit_or_zone}</td><td>${record.suspicion_score}</td><td>${statusText(record.status)}</td></tr>`).join('')}</tbody></table>
  </div>`;
}

function overviewPage() {
  const stats = [['Records', records.length], ...['HUMAN_VERIFIED', 'SUSPECT', 'ANOMALY_CONFIRMED', 'UNSCREENED'].map(status =>
    [statusText(status), records.filter(record => record.status === status).length])];
  return `${title('Night watch', 'Unit 416 · Fictional screening archive')}
    <div class="stats">${stats.map(([label, count]) => `<div class="panel"><strong>${count.toLocaleString()}</strong>${label}</div>`).join('')}</div>
    <p class="subhead">Safe unit roster: ${roster.size} · Stairwell queue: ${queue.length} · Undo stack: ${undo.length}</p>
    <h2>Initial records</h2>${recordTable(archive.slice(0, 5), '', true)}`;
}

function recordsPage() {
  return `${title('Visitor records', 'Browse the 1,000 fictional records. The index stays tied to the original dataset when you filter.')}
    <div class="actions"><label class="field">Search by name<input type="search" id="name-filter" autocomplete="off" placeholder="e.g. Kurosawa"></label>
    ${button('Reset filter', 'reset-filter')}${button('Save dataset CSV', 'dataset-csv')}</div>
    <p class="result" id="match-count" role="status"></p><div id="record-results"></div>`;
}

function updateRecords() {
  const query = document.querySelector('#name-filter').value.trim().toLowerCase();
  const matches = archive.filter(record => record.name.toLowerCase().includes(query));
  document.querySelector('#match-count').textContent = `${matches.length.toLocaleString()} ${matches.length === 1 ? 'match' : 'matches'}`;
  document.querySelector('#record-results').innerHTML = recordTable(matches, 'No names match your search.', true);
}

function rosterPage() {
  return `${title('Safe unit roster', 'A singly linked list stores admitted visitors. Undo restores the most recent roster change.')}
    <form class="actions" id="roster-form">${idInput(1001)}
    <button class="primary" type="submit">Admit</button>${button('Remove', 'remove')}${button('Undo last action', 'undo')}</form>
    ${message()}<div id="roster-results"></div>`;
}

function updateRoster() {
  document.querySelector('#roster-results').innerHTML = `<p>Roster nodes: ${roster.size} · Undo stack: ${undo.length}</p>
    ${recordTable([...roster], 'Nobody has been admitted to the safe unit.')}`;
}

function queuePage() {
  return `${title('Stairwell queue', 'The first visitor in line is the first one screened.')}
    <form class="actions" id="queue-form">${idInput(1005)}
    <button class="primary" type="submit">Enqueue</button>${button('Screen next / Dequeue', 'dequeue')}</form>
    ${message()}<div id="queue-results"></div>`;
}

function updateQueue() {
  document.querySelector('#queue-results').innerHTML = `<p>Front: ${queue[0]?.name ?? 'Empty'} · Waiting: ${queue.length}</p>
    ${recordTable(queue, 'No visitors are waiting.')}
    ${lastScreened ? `<p class="inspection-actions">${button('View last screened', 'last-screened')}</p>` : ''}`;
}

function searchPage() {
  return `${title('Search comparison', 'Compare linear search O(n) with binary search O(log n). Binary search uses an ID-sorted array.')}
    <form class="actions" id="search-form">${idInput(1999)}<button class="primary" type="submit">Compare algorithms</button></form>
    ${message()}<div id="search-results"></div>`;
}

function sortPage() {
  return `${title('Sorting lab', 'Compare selection sort O(n²) and merge sort O(n log n) on the same 1,000 suspicion scores.')}
    <div class="actions"><label class="field">Order<select id="sort-order">
      <option value="ascending">Lowest score first</option><option value="descending">Highest score first</option></select></label>
      ${button('Run both sorts', 'sort', 'primary')}</div>
    ${message()}<div id="sort-results"></div>`;
}

function updateSort() {
  if (!sortRun) return;
  const descending = document.querySelector('#sort-order').value === 'descending';
  const list = descending ? [...sortRun.rows].reverse() : sortRun.rows;
  document.querySelector('#sort-results').innerHTML = recordTable(list, '', true);
  notify(`Selection: ${sortRun.selectionMs.toFixed(3)} ms · Merge: ${sortRun.mergeMs.toFixed(3)} ms\n${list.length.toLocaleString()} records sorted · ${sortRun.verified ? 'Score order verified' : 'Score order differs'}`);
}

function benchmarkPage() {
  return `${title('Speed benchmark', 'Measure both sorts on 1,000, 10,000, and 100,000 synthetic scores. The largest selection sort can take a while. You can use other pages during the run.')}
    <div class="actions"><button type="button" id="benchmark-run" data-action="benchmark" class="primary">Run benchmark</button>
    <button type="button" id="benchmark-cancel" data-action="cancel-benchmark">Cancel run</button>
    <button type="button" id="benchmark-export" data-action="benchmark-csv">Save results CSV</button></div>
    ${message()}<div id="benchmark-results"></div>`;
}

function updateBenchmark() {
  if (currentPage() !== 'benchmark') return;
  document.querySelector('#benchmark-run').disabled = Boolean(benchmarkWorker);
  document.querySelector('#benchmark-cancel').hidden = !benchmarkWorker;
  document.querySelector('#benchmark-export').disabled = benchmarkResults.length !== 3 || Boolean(benchmarkWorker);
  notify(benchmarkStatus);
  document.querySelector('#benchmark-results').innerHTML = `<div class="table-wrap"><table>
    <thead><tr><th scope="col">Records</th><th scope="col">Selection (ms)</th><th scope="col">Merge (ms)</th></tr></thead>
    <tbody>${benchmarkResults.map(row => `<tr><td>${row.size.toLocaleString()}</td>
      <td>${row.selectionMs.toFixed(3)}</td><td>${row.mergeMs.toFixed(3)}</td></tr>`).join('')}</tbody></table></div>`;
}

const pageContent = {
  terminal: overviewPage, records: recordsPage, roster: rosterPage, queue: queuePage,
  search: searchPage, sort: sortPage, benchmark: benchmarkPage,
};
const pageUpdates = { records: updateRecords, roster: updateRoster, queue: updateQueue, sort: updateSort, benchmark: updateBenchmark };

function render(focus = false) {
  const page = currentPage();
  if (page === 'inspection') app.innerHTML = inspectionPage();
  else if (page === 'guide') app.innerHTML = guidePage();
  else if (Object.hasOwn(pageContent, page)) {
    const tabs = Object.entries(terminalPages).map(([id, label]) =>
      `<a href="#${id}" ${id === page ? 'aria-current="page"' : ''}>${label}</a>`).join('');
    app.innerHTML = `<section class="wrap"><nav class="tabs" aria-label="Terminal pages">${tabs}</nav>${pageContent[page]()}</section>`;
    if (pageUpdates[page]) pageUpdates[page]();
  } else app.innerHTML = homePage();
  if (focus) app.querySelector('h1').focus({ preventScroll: true });
}

function notify(text) {
  document.querySelector('#notice').textContent = text;
}

function getRecord() {
  const id = document.querySelector('#record-id').valueAsNumber;
  const record = recordById.get(id);
  if (!record) notify('Enter a record ID from 1001 to 2000.');
  return record;
}

function openDossier(record) {
  document.querySelector('#dossier-title').textContent = record.name;
  document.querySelector('#dossier-content').innerHTML = `<dl>
    <dt>Record ID</dt><dd>${record.record_id}</dd><dt>Unit / zone</dt><dd>${record.unit_or_zone}</dd>
    <dt>Suspicion score</dt><dd>${record.suspicion_score}/100</dd><dt>Status</dt><dd>${statusText(record.status)}</dd>
    <dt>Notes</dt><dd>${record.notes}</dd></dl>`;
  dossier.showModal();
}

function saveCsv(filename, rows) {
  const csv = rows.map(row => row.map(value => `"${String(value).replaceAll('"', '""')}"`).join(',')).join('\r\n');
  const url = URL.createObjectURL(new Blob([csv], { type: 'text/csv;charset=utf-8' }));
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  link.click();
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
  'start-scan': () => {
    const alreadyInspecting = currentPage() === 'inspection';
    beginScan();
    if (alreadyInspecting) render(true);
  },
  decide: () => {
    if (scan.findings.size !== inspectionChecks.length || scan.decision) return;
    scan.decision = scan.anomaly ? 'Anomaly detected · Door locked' : 'Human verified · Visitor admitted';
    render();
    document.querySelector('[data-action="start-scan"]').focus();
  },
  'reset-filter': () => {
    const input = document.querySelector('#name-filter');
    input.value = '';
    input.focus();
    updateRecords();
  },
  'dataset-csv': () => {
    const headers = ['record_id', 'name', 'unit_or_zone', 'suspicion_score', 'status', 'notes'];
    saveCsv('condo_screening_records.csv', [headers, ...records.map(record => headers.map(header => record[header]))]);
  },
  remove: () => {
    const record = getRecord();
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
  } else if (target.dataset.check !== undefined) {
    const [name] = inspectionChecks[Number(target.dataset.check)];
    scan.findings.add(name);
    scan.selected = name;
    render();
    document.querySelector(`[data-check="${target.dataset.check}"]`).focus();
  } else if (Object.hasOwn(actions, target.dataset.action)) {
    actions[target.dataset.action]();
  }
});

app.addEventListener('submit', event => {
  event.preventDefault();
  const id = document.querySelector('#record-id').valueAsNumber;
  if (event.target.id === 'search-form') {
    const linear = linearSearch(archive, id);
    const binary = binarySearch(sortedById, id);
    const match = archive[linear.index];
    notify(`Linear search · Index ${linear.index} · ${linear.comparisons} comparisons\nBinary search · Index ${binary.index} · ${binary.comparisons} comparisons\n${match ? `Match found: ${match.name}` : 'No match found.'}`);
    document.querySelector('#search-results').innerHTML = match ? recordTable([match]) : '';
    return;
  }
  const record = getRecord();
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
  if (event.target.id === 'sort-order') updateSort();
});
window.addEventListener('hashchange', () => {
  if (dossier.open) dossier.close();
  window.scrollTo(0, 0);
  render(true);
});

render();
