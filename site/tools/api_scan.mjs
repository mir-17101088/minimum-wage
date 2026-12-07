// Chrome 87 scan of dist/*.js: runtime APIs newer than Chrome 87 (esbuild does not polyfill) + syntax that slipped through.
import { readFileSync, readdirSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';
// site/tools/api_scan.mjs: scans site/js/dist/*.js. esbuild comes from the pinned dev install (node_modules at the project root).
const here = path.dirname(fileURLToPath(import.meta.url));
const DIST = path.resolve(here, '..', 'js', 'dist');
const nm = path.resolve(here, '..', '..', 'node_modules');
const { transform } = createRequire(path.join(nm, 'esbuild', 'package.json'))(path.join(nm, 'esbuild'));

// [label, regex, first Chrome version]
const API = [
  ['Array/String/TypedArray .at()', /\.at\(\s*-?\d|\.at\(\w/g, 92],
  ['Object.hasOwn', /Object\.hasOwn\b/g, 93],
  ['structuredClone', /\bstructuredClone\b/g, 98],
  ['findLast / findLastIndex', /\.findLast(Index)?\(/g, 97],
  ['toSorted/toReversed/toSpliced', /\.(toSorted|toReversed|toSpliced)\(/g, 110],
  ['Array.prototype.with', /\.with\(\s*-?\w+\s*,/g, 110],
  ['Object.groupBy / Map.groupBy / Array.group', /\b(Object|Map)\.groupBy\b|\.group(ToMap)?\(/g, 117],
  ['Promise.withResolvers', /Promise\.withResolvers/g, 119],
  ['Array.fromAsync', /Array\.fromAsync/g, 121],
  ['Error cause option', /new\s+\w*Error\([^)]*\{\s*cause/g, 93],
  ['String.prototype.isWellFormed', /\.isWellFormed\(|\.toWellFormed\(/g, 111],
  ['crypto.randomUUID', /randomUUID/g, 92],
  ['AbortSignal.timeout/any', /AbortSignal\.(timeout|any)/g, 103],
  ['Atomics.waitAsync', /Atomics\.waitAsync/g, 87],
  ['Intl.Segmenter', /Intl\.Segmenter/g, 87],
  ['navigator.gpu (WebGPU)', /navigator\.gpu/g, 113],
  ['replaceAll (ok at 85, listed for completeness)', /\.replaceAll\(/g, 85],
  ['WeakRef / FinalizationRegistry (ok at 84)', /\bWeakRef\b|FinalizationRegistry/g, 84],
  ['ArrayBuffer resizable/transfer', /\.transfer\(|resizable|\.maxByteLength/g, 111],
  ['Element.checkVisibility', /checkVisibility/g, 105],
  ['Set methods (union/intersection...)', /\.(union|intersection|difference|symmetricDifference|isSubsetOf)\(/g, 122],
  ['Iterator helpers (.map on iterators)', /Iterator\.from|\.values\(\)\.(map|filter|take)\(/g, 122],
  ['CSS/DOM: scheduler.postTask / requestIdleCallback', /scheduler\.postTask/g, 94],
  ['structuredClone-like: Array.prototype.flat (ok at 69)', /\.flatMap\(|\.flat\(/g, 69],
];
const SYN = [
  ['class static block  static{', /static\s*\{/g, 94],
  ['private brand check  #x in obj', /#\w+\s+in\s/g, 91],
  ['top-level await', /^\s*await\s/gm, 89],
  ['RegExp d flag (hasIndices)', /\/[gimsuy]*d[gimsuy]*[,;)\s]/g, 90],
  ['RegExp v flag', /\/[gimsuy]*v[gimsuy]*[,;)\s]/g, 112],
  ['import attributes  with {', /\bimport\s*\([^)]*,\s*\{|\bwith\s*\{\s*type/g, 123],
  ['using / Symbol.dispose', /Symbol\.(dispose|asyncDispose)/g, 134],
];
const out = { files: {}, hits: [], syntaxHits: [], reparse: {} };
for (const f of readdirSync(DIST).filter((x) => x.endsWith('.js'))) {
  const src = readFileSync(path.join(DIST, f), 'utf8');
  out.files[f] = src.length;
  for (const [label, re, v] of API) {
    const m = [...src.matchAll(re)];
    if (m.length) out.hits.push({ file: f, api: label, chrome: v, count: m.length, sample: src.slice(Math.max(0, m[0].index - 50), m[0].index + 70).replace(/\s+/g, ' ') });
  }
  for (const [label, re, v] of SYN) {
    const m = [...src.matchAll(re)];
    if (m.length) out.syntaxHits.push({ file: f, syntax: label, chrome: v, count: m.length, sample: src.slice(Math.max(0, m[0].index - 40), m[0].index + 60).replace(/\s+/g, ' ') });
  }
  // syntax proof: re-transform the bundle with target chrome87. esbuild errors on syntax it cannot express for that target
  try { const r = await transform(src, { target: 'chrome87', format: 'esm', minify: false, logLevel: 'silent' }); out.reparse[f] = 'ok (' + r.warnings.length + ' warnings)'; }
  catch (e) { out.reparse[f] = 'ERROR ' + String(e.message).slice(0, 300); }
}
// ---- triage: which hits are real? -----------------------------
// .at(t, target) is Ray.at/Line3.at (two arguments), never Array.at; .union/.intersection are Box3/Box2/Sphere methods; WeakRef/FinalizationRegistry ship in
// Chrome 84; the d / v "flags" are division signs followed by a letter; the syntax proof is the re-transform with target chrome87 (reparse).
let real = 0;
const verdicts = [];
for (const f of readdirSync(DIST).filter((x) => x.endsWith('.js'))) {
  const src = readFileSync(path.join(DIST, f), 'utf8');
  for (const m of src.matchAll(/\.at\(\s*[^,()]*\)/g)) { real++; verdicts.push(`${f}: single-argument .at( at ${m.index}: ${src.slice(m.index - 30, m.index + 30)}`); }
  for (const m of src.matchAll(/new Set\([^)]*\)\.(union|intersection|difference|symmetricDifference|isSubsetOf)\(/g)) { real++; verdicts.push(`${f}: Set method at ${m.index}`); }
  for (const re of [/Object\.hasOwn\b/g, /\bstructuredClone\b/g, /\.findLast(Index)?\(/g, /\.(toSorted|toReversed|toSpliced)\(/g, /Promise\.withResolvers/g, /Object\.groupBy|Map\.groupBy/g, /\.isWellFormed\(/g, /AbortSignal\.(timeout|any)/g]) {
    for (const m of src.matchAll(re)) { real++; verdicts.push(`${f}: ${m[0]} at ${m.index}`); }
  }
}
for (const [f, v] of Object.entries(out.reparse)) if (v.startsWith('ERROR')) { real++; verdicts.push(`${f}: does not re-transform for chrome87: ${v}`); }
out.realHits = real;
out.verdict = real === 0 ? 'PASS: 0 real hits ' : 'FAIL: ' + verdicts.join(' | ');
console.log(JSON.stringify(out, null, 2));
if (real > 0) process.exit(1);
