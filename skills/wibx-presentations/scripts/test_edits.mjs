#!/usr/bin/env node
/* Teste do modo edição do controller.js e da cópia só apresentação (lições E25 e E26).

   Uso (puppeteer-core instalado na pasta ATUAL, como no qa_headless.mjs):
     node <skill>/scripts/test_edits.mjs <deck.html>
   Cria numa pasta temporária: uma variante do deck com o primeiro h1 trocado (o "deck mudou") e a
   cópia de scripts/strip_editor.py. Confere:
   - a chave antiga -v1 é aplicada, migrada e mantida;
   - edição velha não cai num deck que mudou;
   - edição nova salva e volta;
   - a cópia sem edição navega sem erro.
   Sai com código 1 se algum caso falhar. */
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { createRequire } from 'node:module';
import { pathToFileURL, fileURLToPath } from 'node:url';

const require = createRequire(pathToFileURL(path.join(process.cwd(), '/')));
let puppeteer;
try { puppeteer = require('puppeteer-core'); } catch {
  console.error('puppeteer-core não encontrado na pasta atual. Rode: cd "$(mktemp -d)" && npm i puppeteer-core');
  process.exit(2);
}
const exe = [process.env.CHROME_PATH,
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/Applications/Chromium.app/Contents/MacOS/Chromium',
  '/Applications/Brave Browser.app/Contents/MacOS/Brave Browser',
  '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser'].filter(Boolean).find(p => fs.existsSync(p));
if (!exe) { console.error('Nenhum Chromium encontrado. Defina CHROME_PATH.'); process.exit(2); }

const A = path.resolve(process.argv[2] || '');
if (!process.argv[2] || !fs.existsSync(A)) { console.error('uso: test_edits.mjs <deck.html>'); process.exit(2); }
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'apthtml-edits-'));
const B = path.join(tmp, 'mudado.html');
const S = path.join(tmp, 'apresentacao.html');
const src = fs.readFileSync(A, 'utf8');
const changed = src.replace(/(<section class="slide[^>]*>[\s\S]*?<h1[^>]*>)[\s\S]*?(<\/h1>)/, '$1Texto trocado$2');
if (changed === src) { console.error('deck sem h1 num slide: não dá para montar a variante'); process.exit(2); }
fs.writeFileSync(B, changed);
execFileSync('python3', [path.join(path.dirname(fileURLToPath(import.meta.url)), 'strip_editor.py'), A, S], { stdio: 'ignore' });

const browser = await puppeteer.launch({ executablePath: exe, headless: 'new', userDataDir: path.join(tmp, 'perfil') });
const page = await browser.newPage();
const errs = []; page.on('pageerror', e => errs.push(e.message));
const wait = ms => new Promise(r => setTimeout(r, ms));
const open = async f => { await page.goto(pathToFileURL(f).href, { waitUntil: 'load' }); await wait(400); };
const h1 = () => page.$eval('.slide h1', e => e.textContent);
const keys = () => page.evaluate(() => Object.keys(localStorage));
let ok = true;
const check = (name, cond, extra = '') => { console.log(`${cond ? 'ok  ' : 'FAIL'} ${name}${extra ? ' · ' + extra : ''}`); ok &&= !!cond; };

await open(A);
const { slug, n, i } = await page.evaluate(() => ({
  slug: (document.title || 'deck').toLowerCase().normalize('NFD').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, ''),
  ...(() => {
    const els = [...document.getElementById('deckStage').querySelectorAll('h1,h2,h3,p,.h4,.tag,.kicker,.stat,.stat-l,.unit,.desc,.feat span,.chip .k,.chip .d,.tlabel,.l')];
    return { n: els.length, i: els.indexOf(document.querySelector('.slide h1')) };  // índice do h1 conferido
  })(),
}));
const V1 = `apthtml-edits-${slug}-v1`;
if (i < 0) { console.error('h1 fora da lista de editáveis'); process.exit(2); }
await page.evaluate((V1, n, i) => { localStorage.clear(); const a = Array(n).fill(null); a[i] = 'EDITADO V1'; localStorage.setItem(V1, JSON.stringify(a)); }, V1, n, i);
await open(A);
check('chave -v1 aplicada', (await h1()) === 'EDITADO V1', await h1());
let k = await keys();
check('chave -v1 mantida', k.includes(V1));
check('chave -v1 marcada como migrada', k.includes(`${V1}-migrated`));
await open(A);
check('edição persiste no mesmo deck', (await h1()) === 'EDITADO V1');
await open(B);
check('deck mudado não recebe edição antiga', (await h1()) === 'Texto trocado', await h1());
await page.keyboard.press('e');
await page.$eval('.slide h1', e => { e.focus(); e.textContent = 'EDITADO NOVO'; e.dispatchEvent(new Event('input', { bubbles: true })); });
await page.$eval('#editToggle', e => e.click());
await open(B);
check('edição nova salva e volta', (await h1()) === 'EDITADO NOVO', await h1());
errs.length = 0;
await open(S);
const btn = await page.$('#editToggle');
await page.keyboard.press('ArrowRight'); await wait(500);
const idx = await page.evaluate(() => [...document.querySelectorAll('.slide')].findIndex(s => s.classList.contains('active')));
check('cópia sem edição: sem botão', !btn);
check('cópia sem edição: navega', idx === 1, `slide ${idx}`);
check('cópia sem edição: sem erro de página', errs.length === 0, errs.join('; '));
await browser.close();
fs.rmSync(tmp, { recursive: true, force: true });
console.log(ok ? 'Teste de edição: OK' : 'Teste de edição: FALHOU');
process.exit(ok ? 0 : 1);
