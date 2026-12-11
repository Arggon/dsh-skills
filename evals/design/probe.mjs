#!/usr/bin/env node
// Usage: node probe.mjs --task T2|T3|T4|T6 --file <artifact.html>
// Loads file:// in headless Chromium and exercises the task interaction.
// Prints one JSON line {task, pass, applicable, probe_error, evidence, error}. Exit 0 pass, 1 fail, 2 infra.
import { execFileSync, execSync } from 'node:child_process';
import { existsSync, readdirSync } from 'node:fs';
import { createRequire } from 'node:module';
import { homedir } from 'node:os';
import { delimiter, join } from 'node:path';
import { pathToFileURL } from 'node:url';

const VIS_SRC = "window.__vis = (el) => { if (!el) return false; const s = getComputedStyle(el); if (s.display === 'none' || s.visibility === 'hidden' || +s.opacity < 0.05) return false; const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0; }; window.__directText = (el) => [...el.childNodes].filter((n) => n.nodeType === 3).map((n) => n.data).join('').trim();";

function loadChromium() {
  const dirs = [];
  try { dirs.push((process.platform === 'win32' ? execSync('npm root -g', { encoding: 'utf8', timeout: 8000, stdio: ['ignore', 'pipe', 'ignore'] }) : execFileSync('npm', ['root', '-g'], { encoding: 'utf8', timeout: 8000, stdio: ['ignore', 'pipe', 'ignore'] })).trim()); } catch {}
  const home = homedir(), npx = join(home, '.npm', '_npx');
  dirs.push(process.cwd(), join(home, '.bun', 'install', 'global', 'node_modules'), join(home, '.npm-global', 'lib', 'node_modules'), '/usr/local/lib/node_modules', '/usr/lib/node_modules', ...(process.env.NODE_PATH || '').split(delimiter).filter(Boolean), ...(existsSync(npx) ? readdirSync(npx).map((d) => join(npx, d, 'node_modules')) : []));
  for (const dir of dirs) for (const name of ['playwright-core', 'playwright']) {
    try { return createRequire(join(dir, 'noop.js'))(name).chromium; } catch {}
  }
  return null;
}

async function launch(chromium) {
  const home = homedir();
  const cache = process.env.PLAYWRIGHT_BROWSERS_PATH || join(home, '.cache', 'ms-playwright');
  const cached = existsSync(cache) ? readdirSync(cache).filter((d) => d.startsWith('chromium')).sort().reverse().flatMap((d) => ['chrome-linux64/chrome', 'chrome-linux/chrome', 'chrome-headless-shell-linux64/chrome-headless-shell'].map((p) => join(cache, d, p))) : [];
  const system = [process.env.CHROME_PATH, '/usr/bin/chromium', '/usr/bin/google-chrome', '/usr/bin/chromium-browser', ...cached].filter((p) => p && existsSync(p));
  const bargs = ['--no-sandbox', '--disable-dev-shm-usage'];
  for (const opts of [{ args: bargs }, ...system.map((executablePath) => ({ executablePath, args: bargs })), { channel: 'chrome', args: bargs }]) {
    try { return await chromium.launch(opts); } catch {}
  }
  return null;
}

const visibleHas = (page, needle) => page.evaluate((n) => [...document.querySelectorAll('body *')].some((el) => window.__vis(el) && window.__directText(el).includes(n)), needle);
const bodyText = (page) => page.evaluate(() => document.body.innerText);

async function probeT2(page) {
  const before = await bodyText(page);
  const annualSet = async () => { const o = {}; for (const n of ['190', '490', '990']) o[n] = await visibleHas(page, n); return o; };
  const annualBefore = await annualSet();
  const cands = await page.evaluate(() => {
    const re = /billing|monthly|annual|toggle|switch/i;
    const lt = (el) => { let s = ' ' + (el.id || '') + ' ' + (typeof el.className === 'string' ? el.className : '') + ' ' + (el.getAttribute('aria-label') || '') + ' ' + (el.getAttribute('data-billing') || '') + ' ' + (el.textContent || ''); if (el.id) { const lab = document.querySelector('label[for="' + CSS.escape(el.id) + '"]'); if (lab) s += ' ' + lab.textContent; } if (el.labels && el.labels[0]) s += ' ' + el.labels[0].textContent; return s; };
    const els = [...document.querySelectorAll('button,input,select,[role="switch"],label')].filter((el) => window.__vis(el) && re.test(lt(el)));
    els.forEach((el, i) => el.setAttribute('data-probe-idx', String(i)));
    const describe = (el, i) => ({ idx: i, tag: el.tagName, id: el.id || '', text: (el.textContent || '').trim().slice(0, 60), annual: /annual/i.test(lt(el)), options: el.tagName === 'SELECT' ? [...el.options].map((o) => ({ value: o.value, text: o.textContent.trim() })) : [] });
    const sel = els.map((el, i) => describe(el, i)).filter((d) => d.tag === 'SELECT');
    const annualFirst = els.map((el, i) => describe(el, i)).filter((d) => d.annual && d.tag !== 'LABEL');
    const rest = els.map((el, i) => describe(el, i)).filter((d) => d.tag !== 'LABEL');
    const seen = new Set(), ordered = [];
    for (const d of [...sel, ...annualFirst, ...rest, ...els.map((el, i) => describe(el, i))]) { if (!seen.has(d.idx)) { seen.add(d.idx); ordered.push(d); } }
    return ordered;
  });
  if (!cands || !cands.length) return { pass: false, evidence: { before_annual: annualBefore, error: 'no billing toggle control found' } };
  const tried = [];
  let pass = false, hitAnnual = null;
  for (const cand of cands) {
    const loc = page.locator('[data-probe-idx="' + cand.idx + '"]');
    if (cand.tag === 'SELECT') {
      const opt = cand.options.find((o) => /annual|year/i.test(o.value + ' ' + o.text)) || cand.options[cand.options.length - 1];
      await loc.selectOption(opt.value).catch(async () => { await page.evaluate((v, idx) => { const s = document.querySelector('[data-probe-idx="' + idx + '"]'); if (s) { s.value = v; s.dispatchEvent(new Event('change', { bubbles: true })); s.dispatchEvent(new Event('input', { bubbles: true })); } }, opt.value, String(cand.idx)); });
    } else {
      await loc.click({ timeout: 5000, force: true }).catch(async () => { await page.evaluate((idx) => { const el = document.querySelector('[data-probe-idx="' + idx + '"]'); if (el) el.click(); }, String(cand.idx)); });
    }
    await page.waitForTimeout(600);
    const annualNow = await annualSet();
    const textNow = await bodyText(page);
    const changed = textNow !== before;
    tried.push({ idx: cand.idx, tag: cand.tag, id: cand.id, text: cand.text, changed, annual: annualNow });
    if (changed && Object.values(annualNow).every(Boolean)) { pass = true; hitAnnual = annualNow; break; }
    if (Object.values(annualNow).every(Boolean) && changed) { pass = true; hitAnnual = annualNow; break; }
  }
  return { pass, evidence: { controls: cands.map((c) => ({ tag: c.tag, id: c.id, text: c.text })), before_annual: annualBefore, hit_annual: hitAnnual, final_annual: await annualSet(), tried } };
}

async function probeT3(page) {
  const countRows = () => page.evaluate(() => [...document.querySelectorAll('table tbody tr, table tr')].filter((r) => r.querySelector('td') && window.__vis(r)).map((r) => r.textContent.replace(/\s+/g, ' ').trim().slice(0, 120)));
  const before = await countRows();
  const info = await page.evaluate(() => {
    const re = /status|filter/i;
    const lt = (el) => { let s = ' ' + (el.id || '') + ' ' + (el.className || '') + ' ' + (el.getAttribute('aria-label') || ''); if (el.id) { const lab = document.querySelector('label[for="' + CSS.escape(el.id) + '"]'); if (lab) s += ' ' + lab.textContent; } return s; };
    const sel = document.getElementById('status-filter') || [...document.querySelectorAll('select')].find((el) => re.test(lt(el))) || document.querySelector('select');
    const controls = [...document.querySelectorAll('button,input,select')].filter((el) => window.__vis(el) && re.test(lt(el) + ' ' + (el.textContent || '')));
    const pick = sel || controls[0];
    if (!pick) return null;
    document.querySelectorAll('[data-probe-target]').forEach((e) => e.removeAttribute('data-probe-target'));
    pick.setAttribute('data-probe-target', '1');
    return { tag: pick.tagName, id: pick.id || '', options: pick.tagName === 'SELECT' ? [...pick.options].map((o) => ({ value: o.value, text: o.textContent.trim() })) : [], buttons: controls.filter((c) => c.tagName === 'BUTTON').map((c) => (c.textContent || '').trim().slice(0, 40)) };
  });
  if (!info) return { pass: false, evidence: { initial_rows: before.length, initial_visible_rows: before, error: 'no filter control found' } };
  const loc = page.locator("[data-probe-target='1']");
  const tried = []; let pass = false;
  if (info.tag === 'SELECT') {
    for (const opt of info.options) {
      if ((!opt.value && /all/i.test(opt.text)) || !opt.value) continue;
      await loc.selectOption(opt.value).catch(async () => { await page.evaluate((v) => { const s = document.querySelector("[data-probe-target='1']"); if (s) { s.value = v; s.dispatchEvent(new Event('change', { bubbles: true })); } }, opt.value); });
      await page.waitForTimeout(500);
      const now = await countRows();
      tried.push({ option: opt.text || opt.value, visible_rows: now.length });
      if (now.length < before.length && now.length >= 1) { pass = true; break; }
    }
  } else if (info.tag === 'INPUT') {
    const statuses = [...new Set(before.map((r) => r.split(/\s+/).filter(Boolean).pop()))].filter(Boolean);
    for (const st of statuses.slice(0, 3)) {
      await loc.fill(st).catch(() => {});
      await page.waitForTimeout(500);
      const now = await countRows();
      tried.push({ input: st, visible_rows: now.length });
      if (now.length < before.length && now.length >= 1) { pass = true; break; }
    }
  } else if (info.buttons.length) {
    for (const label of info.buttons) {
      await page.getByRole('button', { name: label }).first().click({ timeout: 3000 }).catch(async () => { await page.evaluate((t) => { const b = [...document.querySelectorAll('button')].find((x) => (x.textContent || '').trim() === t); if (b) b.click(); }, label); });
      await page.waitForTimeout(500);
      const now = await countRows();
      tried.push({ button: label, visible_rows: now.length });
      if (now.length < before.length && now.length >= 1) { pass = true; break; }
    }
  }
  return { pass, evidence: { control: info, initial_rows: before.length, tried } };
}

async function errorTexts(page) {
  return page.evaluate(() => {
    const out = new Set();
    for (const el of document.querySelectorAll('body *')) {
      if (!window.__vis(el)) continue;
      const cls = (((typeof el.className === 'string' ? el.className : '') + ' ' + (el.id || '')).toLowerCase());
      const t = (el.textContent || '').replace(/\s+/g, ' ').trim();
      if (!t) continue;
      if (/error/.test(cls) || el.getAttribute('aria-invalid') === 'true') out.add((el.id || 'el') + ':' + t);
      else if (/(required|invalid|must accept|choose a|enter a|please)/i.test(window.__directText(el)) && el.children.length === 0) out.add('text:' + t);
    }
    return [...out];
  });
}

async function visibleLeafTexts(page) {
  return page.evaluate(() => [...document.querySelectorAll('body *')].filter((el) => window.__vis(el) && el.children.length === 0 && window.__directText(el)).map((el) => window.__directText(el)));
}

async function probeT4(page) {
  const errsBefore = await errorTexts(page);
  const submit = async () => {
    const btn = page.locator('form button[type="submit"], form input[type="submit"], button[type="submit"], input[type="submit"]').first();
    if (await btn.count().catch(() => 0)) { await btn.click({ timeout: 5000 }).catch(() => {}); return 'click-submit'; }
    await page.evaluate(() => { const f = document.querySelector('form'); if (f) { if (f.requestSubmit) f.requestSubmit(); else f.dispatchEvent(new Event('submit', { bubbles: true, cancelable: true })); } });
    return 'requestSubmit';
  };
  const how1 = await submit();
  await page.waitForTimeout(700);
  const errsAfterEmpty = await errorTexts(page);
  const newErrors = errsAfterEmpty.filter((e) => !errsBefore.includes(e));
  const emptyPass = newErrors.length > 0;
  const fillSteps = [];
  const fillById = async (id, value) => { const loc = page.locator('#' + id); if (await loc.count().catch(() => 0)) { await loc.first().fill(value).catch(() => {}); fillSteps.push(id + '=filled'); return true; } fillSteps.push(id + '=missing'); return false; };
  const hasNombre = await fillById('nombre', 'Test User');
  const hasEmail = await fillById('email', 'test@example.com');
  let hasPlan = false;
  const planLoc = page.locator('#plan');
  if (await planLoc.count().catch(() => 0)) { const vals = await page.evaluate(() => { const s = document.getElementById('plan'); return s ? [...s.options].map((o) => o.value).filter(Boolean) : []; }); if (vals[0]) { await planLoc.first().selectOption(vals[0]).catch(() => {}); hasPlan = true; fillSteps.push('plan=selected'); } }
  let hasTerms = false;
  const termsLoc = page.locator('#terms');
  if (await termsLoc.count().catch(() => 0)) { await termsLoc.first().check({ force: true }).catch(async () => { await page.evaluate(() => { const t = document.getElementById('terms'); if (t && !t.checked) t.click(); }); }); hasTerms = true; fillSteps.push('terms=checked'); }
  const feasible = hasNombre && hasEmail && hasPlan && hasTerms;
  let successVisible = null, successHow = '';
  if (feasible) {
    const textsBeforeValid = await visibleLeafTexts(page);
    await submit();
    await page.waitForTimeout(700);
    const byId = await page.evaluate(() => { const el = document.getElementById('success'); return el ? { visible: window.__vis(el), text: (el.textContent || '').trim().slice(0, 120) } : null; });
    if (byId) { successVisible = byId.visible && byId.text.length > 0; successHow = '#success visible=' + byId.visible; }
    else { const after = await visibleLeafTexts(page); const fresh = after.filter((t) => !textsBeforeValid.includes(t) && /success|éxito|exito|complete|thank/i.test(t)); successVisible = fresh.length > 0; successHow = 'fresh-success=' + fresh.length; }
  }
  const pass = feasible ? (emptyPass && successVisible === true) : emptyPass;
  return { pass, evidence: { submit_empty: how1, errors_before: errsBefore, new_errors_empty: newErrors, fill: fillSteps, fill_feasible: feasible, success_visible: successVisible, success_how: successHow } };
}

async function slideSnapshot(page) {
  return page.evaluate(() => {
    const sel = '.slide,[data-slide],[data-screen-label],[data-slide-index]';
    const slides = [...document.querySelectorAll(sel)].filter((s) => !s.parentElement?.closest(sel));
    const track = slides[0]?.parentElement || null;
    const info = slides.map((s, i) => { const st = getComputedStyle(s); return { i, visible: window.__vis(s), cls: String(s.className || ''), heading: ((s.querySelector('h1,h2,h3')?.textContent) || '').trim().slice(0, 60), text: (s.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 80) }; });
    const activeIdx = info.findIndex((s) => /(active|current|is-active|is-current|selected)/.test(s.cls));
    const visibleIdxs = info.filter((s) => s.visible).map((s) => s.i);
    return { count: slides.length, info, activeIdx, visibleIdxs, trackTransform: track ? getComputedStyle(track).transform : '', trackScrollLeft: track ? track.scrollLeft : null };
  });
}

async function probeT6(page) {
  await page.evaluate(() => { if (document.activeElement && document.activeElement.blur) document.activeElement.blur(); });
  const before = await slideSnapshot(page);
  await page.keyboard.press('ArrowRight');
  await page.waitForTimeout(900);
  const after = await slideSnapshot(page);
  const sig = (s) => JSON.stringify({ a: s.activeIdx, v: s.visibleIdxs, vis: s.info.filter((x) => x.visible).map((x) => x.text), t: s.trackTransform, sl: s.trackScrollLeft });
  const rightChanged = sig(before) !== sig(after);
  let leftBack = null;
  if (rightChanged) { await page.keyboard.press('ArrowLeft'); await page.waitForTimeout(900); const back = await slideSnapshot(page); leftBack = sig(back) === sig(before); }
  return { pass: rightChanged, evidence: { before: { count: before.count, activeIdx: before.activeIdx, visibleIdxs: before.visibleIdxs }, after_right: { activeIdx: after.activeIdx, visibleIdxs: after.visibleIdxs }, right_changed: rightChanged, left_back: leftBack } };
}

async function main() {
  const args = process.argv.slice(2);
  const flag = (n) => { const i = args.indexOf(n); return i >= 0 ? args[i + 1] : undefined; };
  const task = flag('--task');
  const file = flag('--file') || args.find((a) => a.endsWith('.html'));
  const out = (obj, code) => { console.log(JSON.stringify(obj)); process.exitCode = code; };
  if (!task || !['T1', 'T2', 'T3', 'T4', 'T5', 'T6'].includes(task) || !file) return out({ task: task || null, pass: null, applicable: null, probe_error: true, evidence: {}, error: 'usage: node probe.mjs --task T1..T6 --file <artifact.html>' }, 2);
  if (task === 'T1' || task === 'T5') return out({ task, pass: true, applicable: false, probe_error: false, evidence: { note: 'no probe for ' + task + '; audit/static only' }, error: null }, 0);
  if (!existsSync(file)) return out({ task, pass: null, applicable: true, probe_error: true, evidence: {}, error: 'file not found: ' + file }, 2);
  const chromium = loadChromium();
  if (!chromium) return out({ task, pass: null, applicable: true, probe_error: true, evidence: {}, error: 'playwright not found' }, 2);
  let browser = null;
  try {
    browser = await launch(chromium);
    if (!browser) return out({ task, pass: null, applicable: true, probe_error: true, evidence: {}, error: 'no launchable Chromium' }, 2);
    const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
    await page.goto(pathToFileURL(file).href, { waitUntil: 'load', timeout: 30000 });
    await page.waitForTimeout(400);
    await page.evaluate(VIS_SRC);
    const fn = task === 'T2' ? probeT2 : task === 'T3' ? probeT3 : task === 'T4' ? probeT4 : probeT6;
    const res = await fn(page);
    await page.close();
    return out({ task, pass: res.pass, applicable: true, probe_error: false, evidence: res.evidence, error: null }, res.pass ? 0 : 1);
  } catch (e) {
    return out({ task, pass: null, applicable: true, probe_error: true, evidence: {}, error: String(e && e.message ? e.message : e).slice(0, 300) }, 2);
  } finally {
    if (browser) await browser.close().catch(() => {});
  }
}

main();
