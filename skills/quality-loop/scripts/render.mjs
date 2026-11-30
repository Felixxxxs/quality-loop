#!/usr/bin/env node
/**
 * render.mjs · optional renderer for the `html` adapter (quality loop).
 *
 * Usage:
 *   node render.mjs --target <file.html | folder> --out <render folder> [--viewports 390,1440] [--max-tiles 20] [--base <url>]
 *
 * Needs Node 18+ and Playwright installed by you (for example `npm i -D playwright` in a project and
 * `NODE_PATH=<project>/node_modules`, or `PLAYWRIGHT_PATH=<path to the playwright package>`). Optional:
 * `PLAYWRIGHT_CHROMIUM=<path to a chromium binary>`. Headless only.
 *
 * For every HTML page and viewport it writes <out>/<page-slug>/<viewport>/ with fold.png (the first screen),
 * tile-NN.png (one screen per tile), page.md (visible text in reading order, above-the-fold text, links and
 * buttons) and metrics.json (height, words, overflow, console errors, failed requests, fonts), plus
 * <out>/index.json and <out>/manifest.md. checks.py reads index.json for the `render` check; judges read the
 * folders. Nothing is uploaded, nothing is clicked except what --base pages themselves load.
 */
import { createRequire } from 'node:module';
import { mkdirSync, readdirSync, statSync, writeFileSync, existsSync } from 'node:fs';
import { resolve, relative, join, basename, extname, dirname } from 'node:path';
import { pathToFileURL } from 'node:url';

const require = createRequire(import.meta.url);

function loadPlaywright() {
  const candidates = [process.env.PLAYWRIGHT_PATH, 'playwright', 'playwright-core'].filter(Boolean);
  for (const c of candidates) {
    try { return require(c); } catch { /* next */ }
  }
  console.error('render.mjs: Playwright not found. Install it (npm i -D playwright) and set NODE_PATH or PLAYWRIGHT_PATH.');
  process.exit(2);
}

function parseArgs(argv) {
  const a = { viewports: [390, 1440], maxTiles: 20, base: null, target: null, out: null };
  for (let i = 0; i < argv.length; i++) {
    const k = argv[i];
    const v = argv[i + 1];
    if (k === '--target') { a.target = v; i++; }
    else if (k === '--out') { a.out = v; i++; }
    else if (k === '--viewports') { a.viewports = v.split(',').map(Number).filter(n => n > 0); i++; }
    else if (k === '--max-tiles') { a.maxTiles = Number(v); i++; }
    else if (k === '--base') { a.base = v; i++; }
    else if (k === '-h' || k === '--help') { console.log(import.meta.url); process.exit(0); }
  }
  if (!a.target || !a.out) { console.error('usage: render.mjs --target <file|folder> --out <folder> [--viewports 390,1440]'); process.exit(2); }
  return a;
}

function htmlFiles(target) {
  const st = statSync(target);
  if (st.isFile()) return [resolve(target)];
  const out = [];
  const walk = (dir) => {
    for (const name of readdirSync(dir)) {
      if (['node_modules', '.git', 'render'].includes(name)) continue;
      const p = join(dir, name);
      const s = statSync(p);
      if (s.isDirectory()) walk(p);
      else if (['.html', '.htm'].includes(extname(name).toLowerCase())) out.push(p);
    }
  };
  walk(resolve(target));
  return out.sort();
}

function slugFor(file, root) {
  const rel = relative(root, file).replace(/\\/g, '/');
  const s = rel.replace(/\.html?$/i, '').replace(/[^A-Za-z0-9/_-]+/g, '-').replace(/\//g, '__');
  return s || 'index';
}

const CTA_RE = /(demo|termin|gespräch|kontakt|contact|start|pilot|kaufen|buy|subscribe|abonnieren|anmelden|sign up|book|jetzt)/i;

async function capturePage(browser, file, url, outDir, viewport, maxTiles) {
  const height = viewport <= 500 ? 844 : 900;
  const context = await browser.newContext({ viewport: { width: viewport, height }, deviceScaleFactor: 1, reducedMotion: 'no-preference' });
  const page = await context.newPage();
  const consoleErrors = [];
  const failedRequests = [];
  const offsiteHosts = new Set();
  page.on('console', (m) => { if (m.type() === 'error') consoleErrors.push(m.text().slice(0, 200)); });
  page.on('pageerror', (e) => consoleErrors.push(String(e).slice(0, 200)));
  page.on('requestfailed', (r) => failedRequests.push(`${r.url().slice(0, 160)} ${r.failure()?.errorText || ''}`.trim()));
  page.on('request', (r) => { try { const u = new URL(r.url()); if (u.protocol.startsWith('http')) offsiteHosts.add(u.host); } catch { /* ignore */ } });
  await page.goto(url, { waitUntil: 'load', timeout: 30000 });
  await page.waitForTimeout(600);
  mkdirSync(outDir, { recursive: true });
  await page.screenshot({ path: join(outDir, 'fold.png'), fullPage: false });
  const metrics = await page.evaluate((vh) => {
    const doc = document.documentElement;
    const body = document.body;
    const text = body ? body.innerText || '' : '';
    const words = (text.match(/[\p{L}\p{N}'’-]+/gu) || []).length;
    const aboveFold = [];
    const walker = document.createTreeWalker(body || doc, NodeFilter.SHOW_TEXT);
    let node;
    while ((node = walker.nextNode())) {
      const t = node.textContent.replace(/\s+/g, ' ').trim();
      if (!t) continue;
      const el = node.parentElement;
      if (!el) continue;
      const cs = getComputedStyle(el);
      if (cs.display === 'none' || cs.visibility === 'hidden') continue;
      const r = el.getBoundingClientRect();
      if (r.top < vh && r.bottom > 0 && r.width > 0) aboveFold.push(t);
    }
    const links = Array.from(document.querySelectorAll('a[href], button, input[type=submit]')).map((el) => ({
      text: (el.innerText || el.value || el.getAttribute('aria-label') || '').replace(/\s+/g, ' ').trim().slice(0, 120),
      href: el.getAttribute('href') || null,
      top: Math.round(el.getBoundingClientRect().top),
    }));
    const fonts = [];
    const notLoaded = [];
    if (document.fonts) {
      document.fonts.forEach((f) => { fonts.push(`${f.family} ${f.weight} ${f.status}`); if (f.status !== 'loaded' && f.status !== 'unloaded') notLoaded.push(f.family); });
    }
    const bodyFont = body ? getComputedStyle(body).fontFamily : '';
    return {
      title: document.title || '',
      description: (document.querySelector('meta[name="description"]') || {}).content || '',
      lang: doc.getAttribute('lang') || '',
      h1: document.querySelectorAll('h1').length,
      innerWidth: window.innerWidth,
      scrollWidth: doc.scrollWidth,
      overflowX: doc.scrollWidth > window.innerWidth + 1,
      height: Math.max(doc.scrollHeight, body ? body.scrollHeight : 0),
      words,
      images: document.images.length,
      aboveFoldText: aboveFold.join('\n'),
      fullText: text,
      links,
      bodyFont,
      fonts,
      fontsNotLoaded: notLoaded,
    };
  }, height);
  const tiles = Math.min(maxTiles, Math.max(1, Math.ceil(metrics.height / height)));
  for (let i = 0; i < tiles; i++) {
    const y = i * height;
    const h = Math.max(1, Math.min(height, metrics.height - y));
    await page.screenshot({ path: join(outDir, `tile-${String(i + 1).padStart(2, '0')}.png`), fullPage: true, clip: { x: 0, y, width: viewport, height: h } });
  }
  const ctaAboveFold = metrics.links.some((l) => l.top >= 0 && l.top < height && CTA_RE.test(l.text));
  const m = {
    page: basename(file), viewport, viewportHeight: height, title: metrics.title, description: metrics.description, lang: metrics.lang, h1: metrics.h1,
    innerWidth: metrics.innerWidth, scrollWidth: metrics.scrollWidth, overflowX: metrics.overflowX, height: metrics.height, viewportsTall: +(metrics.height / height).toFixed(1),
    words: metrics.words, images: metrics.images, tiles, truncatedTiles: tiles * height < metrics.height, ctaAboveFold,
    consoleErrors, failedRequests, offsiteHosts: Array.from(offsiteHosts), bodyFont: metrics.bodyFont, fonts: metrics.fonts, fontsNotLoaded: metrics.fontsNotLoaded,
    internalLinks: metrics.links.filter((l) => l.href && !/^(https?:|mailto:|tel:|javascript:)/i.test(l.href)).map((l) => l.href),
  };
  writeFileSync(join(outDir, 'metrics.json'), JSON.stringify(m, null, 1));
  const md = [
    `# ${metrics.title || basename(file)} · ${viewport} px`, '',
    `description: ${metrics.description || '(none)'} · lang: ${metrics.lang || '(none)'} · h1: ${metrics.h1} · height ${metrics.height} px = ${m.viewportsTall} screens · ${metrics.words} words · overflow ${metrics.overflowX}`, '',
    '## Above the fold', '', metrics.aboveFoldText || '(no visible text)', '',
    '## Full page in reading order', '', metrics.fullText || '(no visible text)', '',
    '## Links and buttons', '', ...metrics.links.map((l) => `- ${l.text || '(no text)'} → ${l.href || '(button)'} (top ${l.top})`), '',
  ].join('\n');
  writeFileSync(join(outDir, 'page.md'), md);
  await context.close();
  return m;
}

async function main() {
  const args = parseArgs(process.argv.slice(2));
  const pw = loadPlaywright();
  const files = htmlFiles(args.target);
  if (!files.length) { console.error('render.mjs: no HTML files under', args.target); process.exit(1); }
  const root = statSync(args.target).isFile() ? dirname(resolve(args.target)) : resolve(args.target);
  mkdirSync(args.out, { recursive: true });
  const launch = { headless: true };
  if (process.env.PLAYWRIGHT_CHROMIUM) launch.executablePath = process.env.PLAYWRIGHT_CHROMIUM;
  const browser = await pw.chromium.launch(launch);
  const index = { generated: new Date().toISOString(), target: resolve(args.target), viewports: args.viewports, pages: [] };
  const failures = [];
  try {
    for (const file of files) {
      const slug = slugFor(file, root);
      const url = args.base ? new URL(relative(root, file).replace(/\\/g, '/'), args.base.endsWith('/') ? args.base : args.base + '/').toString() : pathToFileURL(file).toString();
      for (const vp of args.viewports) {
        const dir = join(args.out, slug, String(vp));
        try {
          const m = await capturePage(browser, file, url, dir, vp, args.maxTiles);
          index.pages.push({ page: relative(root, file).replace(/\\/g, '/'), slug, viewport: vp, dir: relative(args.out, dir).replace(/\\/g, '/'), overflowX: m.overflowX, words: m.words, tiles: m.tiles, consoleErrors: m.consoleErrors.length, failedRequests: m.failedRequests.length });
          console.log(`ok ${slug} @${vp}: ${m.words} words, ${m.tiles} tiles, overflow ${m.overflowX}, errors ${m.consoleErrors.length}`);
        } catch (e) {
          failures.push(`${slug} @${vp}: ${e.message}`);
          console.error(`failed ${slug} @${vp}: ${e.message}`);
        }
      }
    }
  } finally {
    await browser.close();
  }
  index.failures = failures;
  writeFileSync(join(args.out, 'index.json'), JSON.stringify(index, null, 1));
  const manifest = [`# Render manifest`, '', `target: ${index.target} · generated ${index.generated} · viewports ${args.viewports.join(', ')}`, '',
    '| page | viewport | words | tiles | overflow | console errors | failed requests |', '|---|---|---|---|---|---|---|',
    ...index.pages.map((p) => `| ${p.page} | ${p.viewport} | ${p.words} | ${p.tiles} | ${p.overflowX} | ${p.consoleErrors} | ${p.failedRequests} |`), '',
    failures.length ? `## Failed captures\n\n${failures.map((f) => `- ${f}`).join('\n')}` : 'failed captures: 0', ''].join('\n');
  writeFileSync(join(args.out, 'manifest.md'), manifest);
  console.log(`${args.out}: ${index.pages.length} capture(s), ${failures.length} failed`);
  process.exit(failures.length ? 1 : 0);
}

main().catch((e) => { console.error(e); process.exit(2); });
