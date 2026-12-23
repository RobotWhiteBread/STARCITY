// Reads the precinct reports that the Lancaster County Election Commissioner posts as PDFs, in an ordinary web browser, on the county's own site.
// Open https://www.lancaster.ne.gov/329/Election-Results, open the browser's console, paste this file in, and run one of these:
//
//     await posted2025()            April 8 and May 6, 2025     -> posted_2025.csv
//     await posted2026('offices')   November 3, 2026            -> posted_2026_offices.csv
//     await posted2026('questions')                             -> posted_2026_questions.csv
//     await posted2022()            November 8, 2022            -> posted_2022.csv (an older layout, printed sideways)
//
// Each returns one row per precinct and a last row, SUM, to hold against the county's official totals. make_public_tables.py takes it from there.
var pdfjs = null, DOCS = {};
async function open_(id) {
  if (!pdfjs) {
    pdfjs = await import('https://cdnjs.cloudflare.com/ajax/libs/pdf.js/4.10.38/pdf.min.mjs');
    pdfjs.GlobalWorkerOptions.workerSrc = 'https://cdnjs.cloudflare.com/ajax/libs/pdf.js/4.10.38/pdf.worker.min.mjs';
  }
  if (!DOCS[id]) DOCS[id] = await pdfjs.getDocument({ data: await (await fetch('/DocumentCenter/View/' + id)).arrayBuffer() }).promise;
  return DOCS[id];
}
// '1 A-1' and '01A01' are the same precinct
const key = s => { const m = /^0*(\d{1,2})\s*([A-Za-z])\s*(?:-?\s*0*(\d{1,2}))?$/.exec(s.trim()); return m ? String(+m[1]).padStart(2, '0') + m[2].toUpperCase() + String(+(m[3] || 0)).padStart(2, '0') : s.toLowerCase().replace(/[^a-z0-9]/g, ''); };
const number = /^[\d,]+$/, value = s => +s.replace(/,/g, '');
const csv = (names, rows) => { const sum = names.map(() => 0); return ['key,' + names, ...rows.map(([k, v]) => (v.forEach((x, i) => { sum[i] += x || 0; }), k + ',' + v.map(x => x ?? ''))), 'SUM,' + sum].join('\n'); };

// "Precinct Summary Results Report", used from 2025 on: each precinct has its own pages, with a contest's name, then one choice and its votes to a line
async function summary(id) {
  const doc = await open_(id), R = {};
  let contest = null;
  for (let n = 1; n <= doc.numPages; n++) {
    const by = {};
    for (const q of (await (await doc.getPage(n)).getTextContent()).items) {
      if (!q.str.trim()) continue;
      const y = Math.round(q.transform[5] / 2.5), k = by[y] ? y : by[y - 1] ? y - 1 : by[y + 1] ? y + 1 : y;
      (by[k] = by[k] || []).push([q.transform[4], q.str.trim()]);
    }
    const lines = Object.keys(by).map(Number).sort((a, b) => b - a).map(k => by[k].sort((a, b) => a[0] - b[0]).map(q => q[1]));
    const top = lines.findIndex(l => l.join(' ').includes('Lancaster County, Nebraska'));
    const P = R[lines[top + 1].join(' ')] = R[lines[top + 1].join(' ')] || {};
    for (const l of lines.slice(top + 2)) {
      const t = l.join(' ');
      if (/^Precinct Summary|^Report generated/.test(t)) break;
      if (/^TOTAL$|^Vote For \d+$/.test(t)) continue;
      if (l.length > 1 && /^[\d,.]+%?$/.test(l[l.length - 1])) { if (number.test(l[l.length - 1])) (P[contest] = P[contest] || {})[l.slice(0, -1).join(' ')] = value(l[l.length - 1]); } else contest = t;
    }
  }
  // inside every contest, votes, overvotes and undervotes must add up to the contest total
  for (const [p, P] of Object.entries(R)) for (const [c, C] of Object.entries(P)) if ('Contest Totals' in C && C['Total Votes Cast'] + (C.Overvotes || 0) + (C.Undervotes || 0) !== C['Contest Totals']) throw Error(p + ' / ' + c + ' does not add up');
  return R;
}
const one = (c, k) => P => P[c] ? P[c][k] || 0 : null;                                                              // one choice
const rest = (c, ...ks) => P => P[c] ? P[c]['Total Votes Cast'] - ks.reduce((a, k) => a + (P[c][k] || 0), 0) : null;  // everyone else in the contest
const REG = one('Statistics', 'Registered Voters - Total'), CAST = one('Statistics', 'Ballots Cast - Total');

async function posted2026(which) {
  const R = await summary(34441), g = 'Governor/Lt. Governor', s = 'US Senator 6 YR', h = 'Congress Dist. 1', C = {};
  if (which === 'offices') Object.assign(C, {
    registered: REG, ballots: CAST, gov_d: one(g, 'DEM Walz/Steffen'), gov_r: one(g, 'REP Pillen/Kelly'), gov_o: rest(g, 'DEM Walz/Steffen', 'REP Pillen/Kelly'),
    sen_osborn: one(s, 'BYP Dan Osborn'), sen_ricketts: one(s, 'REP Pete Ricketts'), sen_o: rest(s, 'BYP Dan Osborn', 'REP Pete Ricketts'),
    house_d: one(h, 'DEM Chris Backemeyer'), house_r: one(h, 'REP Mike Flood'), house_o: rest(h, 'DEM Chris Backemeyer', 'REP Mike Flood') });
  else {
    for (let i = 1; i <= 6; i++) { C[`q${i}_for`] = one(`Ballot Question ${i} Lincoln`, 'FOR'); C[`q${i}_against`] = one(`Ballot Question ${i} Lincoln`, 'AGAINST'); }
    for (const [n, c] of [['a1', 'Constitutional Amendment No. 1'], ['i440', 'Initiative Measure 440'], ['i441', 'Initiative Measure 441'], ['i442', 'Initiative Measure 442']]) { C[n + '_for'] = one(c, 'For'); C[n + '_against'] = one(c, 'Against'); }
  }
  return csv(Object.keys(C), Object.entries(R).map(([p, P]) => [key(p), Object.values(C).map(f => f(P))]));
}

async function posted2025() {
  const A = await summary(27742), M = await summary(28087), t = 'City of Lincoln Sales and Use Tax', h = 'Lincoln Municipal Code', c = 'City Council At Large';
  const C = { apr_registered: REG, apr_ballots: CAST, tax_for: one(t, 'FOR'), tax_against: one(t, 'AGAINST') };
  const D = { ord_for: one(h, 'FOR'), ord_against: one(h, 'AGAINST'), washington: one(c, 'Sandra J. Washington'), beckius: one(c, 'Tom Beckius'), shobe: one(c, 'Bennie Shobe'), parker: one(c, 'Stan Parker'), shoecraft: one(c, 'Jerry Shoecraft'), zeb: one(c, 'Maher Aurang Zeb'), council_votes: one(c, 'Total Votes Cast') };
  return csv([...Object.keys(C), ...Object.keys(D)], [...new Set([...Object.keys(M), ...Object.keys(A)])].map(p => [key(p), [...Object.values(C).map(f => f(A[p] || {})), ...Object.values(D).map(f => f(M[p] || {}))]]));
}

// November 2022: one wide table printed sideways. On the page, a precinct is a position across (x) and a column is a position up (y).
async function posted2022() {
  const doc = await open_(16333), R = {}, total = {};
  const read = async (pages, bands, at) => {
    for (const n of pages) {
      const it = (await (await doc.getPage(n)).getTextContent()).items.filter(q => q.str.trim()).map(q => ({ x: q.transform[4], y: q.transform[5], mid: q.transform[5] + q.width / 2, s: q.str.trim() }));
      for (const l of it.filter(q => q.y < 60 && q.x > 80 && q.x < 566 && /^(\d+ [A-Z](-\d+)?|[A-Z][a-z].*)$/.test(q.s))) {
        const v = bands.map(([a, b]) => { const m = it.filter(q => Math.abs(q.x - l.x) < 6 && q.y > 140 && q.mid >= a && q.mid < b && number.test(q.s)); return m.length === 1 ? value(m[0].s) : null; });
        if (v.some(x => x === null)) continue;
        const T = l.s === 'Totals' ? total : R[key(l.s)] = R[key(l.s)] || {};
        v.forEach((x, i) => { if (!(at + i in T)) T[at + i] = x; });
      }
    }
  };
  await read([1, 2, 3, 4, 5, 6, 7], [[172, 213], [213, 258]], 0);                          // registered voters, ballots cast
  await read([7, 8, 9, 10, 11, 12, 13], [[339, 381], [298, 339], [381, 425], [425, 468]], 2);  // governor: Blood, Pillen, Zimmerman, write-in
  await read([110, 111, 112, 113, 114, 115, 116], [[339, 381], [381, 423], [423, 465], [465, 508]], 6);  // initiatives 432 and 433
  const rows = Object.entries(R).map(([k, T]) => [k, Array.from({ length: 10 }, (_, i) => T[i])]);
  for (let i = 0; i < 10; i++) if (rows.reduce((a, r) => a + r[1][i], 0) !== total[i]) throw Error('column ' + i + ' misses the report\'s own total');
  return csv(['registered', 'ballots', 'gov_d', 'gov_r', 'gov_l', 'gov_w', 'i432_for', 'i432_against', 'i433_for', 'i433_against'], rows);
}
