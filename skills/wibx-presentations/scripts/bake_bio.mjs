#!/usr/bin/env node
/* Grava a pose parada de cada lâmina do estilo orgânico (bio.bake) como JPG, para o build embutir.
   O PDF sai de um Chrome sem WebGL e o reduced-motion não anima: sem estas imagens o organismo some.

   Uso (puppeteer-core instalado na pasta ATUAL, fora da skill, como no qa_headless.mjs):
     node <skill>/scripts/bake_bio.mjs <deck.html> <pasta_saida>
   Grava <pasta_saida>/<lâmina>.jpg. Starter: brands/_styles/organico/bio/. Projeto com PLATES próprias:
   aponte os BIO_* do parts.py do projeto para a pasta gravada e rode o build de novo.
   Navegador: CHROME_PATH ou o primeiro Chromium encontrado nos caminhos padrão. */
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';

const require = createRequire(pathToFileURL(path.join(process.cwd(), '/')));
let puppeteer;
try { puppeteer = require('puppeteer-core'); } catch {
  console.error('puppeteer-core não encontrado na pasta atual. Rode: cd "$(mktemp -d)" && npm i puppeteer-core');
  process.exit(2);
}
const exe = [process.env.CHROME_PATH,
  '/Applications/Brave Browser.app/Contents/MacOS/Brave Browser',
  '/Applications/Chromium.app/Contents/MacOS/Chromium',
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/usr/bin/chromium', '/usr/bin/google-chrome'].filter(Boolean).find(p => fs.existsSync(p));
if (!exe) { console.error('Nenhum Chromium encontrado. Defina CHROME_PATH.'); process.exit(2); }

const [deck, out] = process.argv.slice(2);
if (!deck || !out) { console.error('uso: bake_bio.mjs <deck.html> <pasta_saida>'); process.exit(2); }
fs.mkdirSync(out, { recursive: true });
const browser = await puppeteer.launch({ executablePath: exe, headless: 'new', args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
try {
  const page = await browser.newPage();
  await page.goto(pathToFileURL(path.resolve(deck)).href, { waitUntil: 'networkidle0' });
  const poses = await page.evaluate(() => (window.bio && bio.bake ? bio.bake() : {}));
  const names = Object.keys(poses);
  if (!names.length) { console.error('bio.bake() voltou vazio: o deck tem window.bio e WebGL?'); process.exit(1); }
  for (const name of names) {
    const buf = Buffer.from(poses[name].split(',')[1], 'base64');
    fs.writeFileSync(path.join(out, `${name}.jpg`), buf);
    console.log(`${name}.jpg ${Math.round(buf.length / 1024)} KB`);
  }
} finally { await browser.close(); }
