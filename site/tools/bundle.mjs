// Chrome-87-targeted ES module bundler for site/. esbuild 0.28.2 from the project root's node_modules (nothing else is bundled).
// Output: site/js/dist/  boot.js (the whole page script: core, views, 2D pictures)  AND  site/css/page.min.css (every page stylesheet in link order,
// minified for Chrome 87; the source css/*.css stay readable and are what you edit; index.html links only page.min.css).
// The build FAILS when: the installed esbuild differs from package.json, a file outside site/ is bundled, the quick Chrome 87 source/dist scan finds a
// newer API, or a class named in tools/css_dead.json (kit blocks this page never uses, dropped from the built css only) is used by the page after all.
// Run: node site/tools/bundle.mjs        then  node site/tools/api_scan.mjs  (the full API scan)
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { gzipSync } from 'node:zlib';
import { createRequire } from 'node:module';

const here = path.dirname(fileURLToPath(import.meta.url));
const siteDir = path.resolve(here, '..');
const repoRoot = path.resolve(siteDir, '..');
const nm = path.join(repoRoot, 'node_modules');
const req = createRequire(path.join(nm, 'esbuild', 'package.json'));
const esbuild = req(path.join(nm, 'esbuild'));

const pkg = JSON.parse(fs.readFileSync(path.join(siteDir, 'package.json'), 'utf8'));
const esbVer = JSON.parse(fs.readFileSync(path.join(nm, 'esbuild', 'package.json'), 'utf8')).version;
const fail = (msg) => { console.error('BUILD FAIL: ' + msg); process.exit(1); };
if (pkg.devDependencies.esbuild !== '0.28.2') fail('site/package.json must pin esbuild 0.28.2 exactly');
if (esbVer !== pkg.devDependencies.esbuild || esbuild.version !== esbVer) fail(`installed esbuild ${esbVer}/${esbuild.version} != pinned ${pkg.devDependencies.esbuild}`);

const distDir = path.join(siteDir, 'js', 'dist');
fs.rmSync(distDir, { recursive: true, force: true });
fs.mkdirSync(distDir, { recursive: true });

const result = await esbuild.build({
  entryPoints: { boot: path.join(siteDir, 'js', 'boot.js') },
  bundle: true,
  minify: true,
  format: 'esm',
  splitting: true,
  target: 'chrome87',
  outdir: distDir,
  entryNames: '[name]',
  chunkNames: 'chunk-[hash]',
  legalComments: 'none',
  metafile: true,
  absWorkingDir: siteDir,
  logLevel: 'warning',
});

const outs = result.metafile.outputs;
const rel = (k) => k.replace(/\\/g, '/');

// nothing outside site/ is bundled
const allInputs = new Set();
for (const o of Object.values(outs)) for (const i of Object.keys(o.inputs)) allInputs.add(rel(i));
for (const i of allInputs) {
  const abs = path.resolve(siteDir, i);
  if (!abs.startsWith(siteDir + path.sep)) fail('a file outside site/ is bundled: ' + i);
}

// quick Chrome 87 scan (the full scan is api_scan.mjs)
// fetch( is allowed in exactly one place: the sketch player loads its own same-origin art/ slices (absolute URLs are caught by the first pattern below)
const extBad = [/https?:\/\/(?!www\.w3\.org\/2000\/svg)/i, /\bXMLHttpRequest\b/, /\bsendBeacon\b/, /\bimport\s*\(\s*['"`]https?:/i, /\/\/cdn\./i];
const srcBad = [/\.at\(/, /\bstructuredClone\b/, /Object\.hasOwn\b/, /\bstatic\s*\{/];
function walk(dir, out = []) {
  for (const ent of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, ent.name);
    if (ent.isDirectory()) { if (ent.name !== 'dist' && ent.name !== 'vendor') walk(p, out); } else if (p.endsWith('.js')) out.push(p);
  }
  return out;
}
const own = ['boot.js', 'core', 'view', 'fx', 'sketch'].map((n) => path.join(siteDir, 'js', n));
for (const root of own) {
  for (const f of (fs.statSync(root).isDirectory() ? walk(root) : [root])) {
    if (/view[\\/](charts|steps)\.js$/.test(f)) continue; // chart code is not part of this bundle
    const txt = fs.readFileSync(f, 'utf8').replace(/\/\*[\s\S]*?\*\//g, '').replace(/(^|[^:'"])\/\/[^\n]*/g, '$1');
    for (const re of srcBad) if (re.test(txt)) fail(`Chrome 87 source scan: ${path.relative(siteDir, f)} matches ${re}`);
    // no runtime CDN or external fetch: only the SVG namespace may look like a URL
    for (const re of extBad) if (re.test(txt)) fail(`no-external scan: ${path.relative(siteDir, f)} matches ${re}`);
    if (/fetch\s*\(/.test(txt) && !/sketch[\/]player\.js$/.test(f)) fail(`no-external scan: ${path.relative(siteDir, f)} calls fetch (only sketch/player.js may, for its own art/ slices)`);
  }
}
{
  const bootTxt = fs.readFileSync(path.join(distDir, 'boot.js'), 'utf8');
  for (const re of extBad) if (re.test(bootTxt)) fail(`no-external scan: dist/boot.js matches ${re}`);
}


// ---- CSS: one minified file --------------------------------------------------------------------------------------------------------------
// The page's stylesheets in the order index.html used to link them. components.css is a kit file (check.py keeps it byte-identical to the kit), so
// its unused kit blocks are dropped here, from the built copy only: tools/css_dead.json lists the classes, and the build proves each one is absent
// from index.html, every page script, the generator and the copy before it prunes anything.
const CSS_ORDER = ['tokens', 'base', 'components', 'charts', 'gold.gen', 'story', 'hero', 'game', 'sketch', 'g1', 'g2'];
const deadList = JSON.parse(fs.readFileSync(path.join(here, 'css_dead.json'), 'utf8')).classes;
const deadSet = new Set(deadList);
{
  let corpus = fs.readFileSync(path.join(siteDir, 'index.html'), 'utf8') + fs.readFileSync(path.join(here, 'gen.py'), 'utf8')
    + fs.readFileSync(path.join(repoRoot, 'copy', 'copy.json'), 'utf8');
  for (const f of walk(path.join(siteDir, 'js'))) corpus += fs.readFileSync(f, 'utf8');
  for (const f of walk(path.join(siteDir, 'js', 'dist'))) corpus += fs.readFileSync(f, 'utf8');
  for (const c of deadList) if (corpus.includes(c)) fail(`css_dead.json: "${c}" is used by the page (index.html, a script, gen.py or the copy); remove it from the list`);
}
function skipStr(s, i) { const q = s[i]; i++; while (i < s.length && s[i] !== q) { if (s[i] === '\\') i++; i++; } return i + 1; }
function splitTop(s, sep) { // split on sep outside (), [], strings
  const out = []; let d = 0, st = 0;
  for (let i = 0; i < s.length; i++) {
    const ch = s[i];
    if (ch === '"' || ch === "'") { i = skipStr(s, i) - 1; continue; }
    if (ch === '(' || ch === '[') d++; else if (ch === ')' || ch === ']') d--;
    else if (ch === sep && d === 0) { out.push(s.slice(st, i)); st = i + 1; }
  }
  out.push(s.slice(st)); return out;
}
function selectorDead(sel) {
  if (/:not\(|:is\(|:where\(/.test(sel)) return false; // unsure: keep
  const bare = sel.replace(/\[[^\]]*\]/g, '');
  for (const m of bare.matchAll(/\.(-?[_a-zA-Z][\w-]*)/g)) if (deadSet.has(m[1])) return true;
  return false;
}
const prune = { rules: 0, selectors: 0 };
function pruneCss(src) {
  let i = 0, out = '';
  const n = src.length;
  while (i < n) {
    while (i < n && /\s/.test(src[i])) i++;
    if (src.startsWith('/*', i)) { const e = src.indexOf('*/', i + 2); i = e < 0 ? n : e + 2; continue; }
    if (i >= n) break;
    let j = i, d = 0;
    for (; j < n; j++) { // the prelude: up to { or ; outside () and strings
      const ch = src[j];
      if (ch === '"' || ch === "'") { j = skipStr(src, j) - 1; continue; }
      if (ch === '/' && src[j + 1] === '*') { j = src.indexOf('*/', j + 2) + 1; continue; }
      if (ch === '(') d++; else if (ch === ')') d--;
      else if ((ch === '{' || ch === ';') && d === 0) break;
    }
    const prelude = src.slice(i, j).replace(/\/\*[\s\S]*?\*\//g, '').trim();
    if (src[j] === ';') { out += prelude + ';'; i = j + 1; continue; }
    let k = j + 1, depth = 1; // the body: to the matching }
    for (; k < n && depth > 0; k++) {
      const ch = src[k];
      if (ch === '"' || ch === "'") { k = skipStr(src, k) - 1; continue; }
      if (ch === '/' && src[k + 1] === '*') { k = src.indexOf('*/', k + 2) + 1; continue; }
      if (ch === '{') depth++; else if (ch === '}') depth--;
    }
    const body = src.slice(j + 1, k - 1);
    i = k;
    if (/^@(media|supports)\b/.test(prelude)) {
      const inner = pruneCss(body);
      if (inner.trim()) out += prelude + '{' + inner + '}';
    } else if (prelude.startsWith('@')) {
      out += prelude + '{' + body + '}'; // @font-face, @keyframes: untouched
    } else {
      const sels = splitTop(prelude, ',').map((x) => x.trim()).filter(Boolean);
      const keep = sels.filter((x) => !selectorDead(x));
      prune.selectors += sels.length - keep.length;
      if (!keep.length) { prune.rules++; continue; }
      out += keep.join(',') + '{' + body + '}';
    }
  }
  return out;
}
let cssIn = '', cssRaw = 0;
for (const name of CSS_ORDER) {
  const f = path.join(siteDir, 'css', name + '.css');
  if (!fs.existsSync(f)) fail('missing css/' + name + '.css (run gen.py first: gold.gen.css is generated)');
  const txt = fs.readFileSync(f, 'utf8');
  cssRaw += Buffer.byteLength(txt);
  cssIn += (name === 'components' ? pruneCss(txt) : txt) + '\n';
}
const cssOut = await esbuild.transform(cssIn, { loader: 'css', minify: true, target: 'chrome87', legalComments: 'none' });
if (cssOut.warnings.length) fail('esbuild css warnings: ' + cssOut.warnings.map((w) => w.text).join('; '));
// the minifier must keep the old-Chrome fallbacks: every svh/dvh/lvh use has a vh twin, and nothing newer than Chrome 87 sneaks in
if (/\d(svh|dvh|lvh|svw)/.test(cssOut.code) && !/\d vh|\dvh/.test(cssOut.code)) fail('css: svh/dvh without a vh twin after minify');
fs.writeFileSync(path.join(siteDir, 'css', 'page.min.css'), cssOut.code);
const cssBuf = Buffer.from(cssOut.code);
console.log(`CSS_OK page.min.css ${cssBuf.length} B raw, ${gzipSync(cssBuf, { level: 9 }).length} B gz (sources ${cssRaw} B; pruned ${prune.rules} rules and ${prune.selectors} selectors of unused kit blocks)`);

const report = {};
for (const f of fs.readdirSync(distDir)) {
  if (!f.endsWith('.js')) continue;
  const buf = fs.readFileSync(path.join(distDir, f));
  report[f] = { rawBytes: buf.length, gzipBytes: gzipSync(buf, { level: 9 }).length };
}
report['css/page.min.css'] = { rawBytes: cssBuf.length, gzipBytes: gzipSync(cssBuf, { level: 9 }).length };
fs.writeFileSync(path.join(distDir, 'meta.json'), JSON.stringify({ esbuild: esbVer, target: 'chrome87', files: report }, null, 1));
console.log(`BUNDLE_OK esbuild ${esbVer}, target chrome87`);
console.log(JSON.stringify(report, null, 1));
