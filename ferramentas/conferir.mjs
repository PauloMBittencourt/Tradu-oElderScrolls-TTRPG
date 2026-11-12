// Renderiza o livro como o Homebrewery V3 e mede cada página num Chrome sem janela.
// Uso: node ferramentas/conferir.mjs [nº de página ...]
//   Gera dist/preview.html (abre no Chrome) e dist/paginas/pNN.png, e lista:
//   TRANSBORDO  texto fora da folha (3ª coluna invisível ou abaixo do rodapé) -> exit 1
//   MASCARA     linha de texto sobre a área de uma imageMask (conferir no PNG)
// Fiel ao site: marked-hbfm 1.0.3 + marked 15.0.12 (versões travadas no site), mesmo corte de
// página e mesma coluna artificial do brewRenderer.jsx, CSS do tema baixado do próprio site.
// Calibrado contra o site em 12/11/2026 (p07, Altmer): mesmas posições e nenhum transbordo nos dois.
import { hbfm } from 'marked-hbfm';
import puppeteer from 'puppeteer-core';
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const RAIZ = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const SITE = 'https://homebrewery.naturalcrit.com';
const CHROME = ['C:/Program Files/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'].find(fs.existsSync);
const PAGEBREAK = /^(?=\\page(?:break)?(?: *{[^\n{}]*})?$)/m; // brewRenderer.jsx

const arquivos = fs.readdirSync(path.join(RAIZ, 'livro')).filter((f) => /^\d\d-.*\.md$/.test(f)).sort();
let texto = '';
const tags = []; // cada linha do livro montado -> arquivo:linha
for (const f of arquivos) {
  const t = fs.readFileSync(path.join(RAIZ, 'livro', f), 'utf8').replace(/\r\n/g, '\n');
  t.split('\n').forEach((_, i) => tags.push(`${f}:${i + 1}`));
  tags.pop(); // a última "linha" vazia do arquivo emenda com a 1ª do próximo
  texto += t;
}
const origem = [tags[0]]; // página -> arquivo:linha onde ela começa
texto.split('\n').forEach((l, i) => { if (/^\\page(?:break)?(?: *{[^\n{}]*})?$/.test(l)) origem.push(tags[i + 1]); });

const paginas = texto.split(PAGEBREAK).map((p, i) => {
  if (p.startsWith('\\page')) p = p.includes('\n') ? p.slice(p.indexOf('\n') + 1) : '';
  p += '\n\n&nbsp;\n\\column\n&nbsp;'; // coluna artificial do brewRenderer
  return `<div class="page" id="p${i + 1}"><div class="columnWrapper">${hbfm.render(p, i)}</div></div>`;
});

// Fontes e máscaras do tema só carregam na mesma origem da página (CORS): espelha o CSS do tema
// e cada url() dele em dist/site/, com os mesmos caminhos do site. Apague dist/site para atualizar.
const CACHE = path.join(RAIZ, 'dist/site');
async function baixar(url) {
  const destino = path.join(CACHE, decodeURIComponent(new URL(url).pathname));
  if (fs.existsSync(destino)) return destino;
  const r = await fetch(url, { headers: { 'User-Agent': 'Mozilla/5.0' } });
  if (!r.ok) { console.warn(`aviso: ${r.status} ao baixar ${url}`); return null; }
  fs.mkdirSync(path.dirname(destino), { recursive: true });
  fs.writeFileSync(destino, Buffer.from(await r.arrayBuffer()));
  return destino;
}
// mesma ordem do iframe do site: reset do preview (margin:0, box-sizing:border-box), depois o tema
const TEMA = ['/brewRenderer/brewRenderer.css', '/themes/V3/Blank/style.css', '/themes/V3/5ePHB/style.css'];
for (const t of TEMA) {
  const arq = await baixar(SITE + t);
  const urls = [...fs.readFileSync(arq, 'utf8').matchAll(/url\(\s*['"]?([^'")]+)['"]?\s*\)/g)].map((m) => m[1]);
  await Promise.all([...new Set(urls)].filter((u) => !u.startsWith('data:'))
    .map((u) => new URL(u, SITE + t)).filter((u) => u.origin === SITE).map((u) => baixar(u.href)));
}

const css = fs.readFileSync(path.join(RAIZ, 'livro/estilo.css'), 'utf8');
const html = `<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="referrer" content="no-referrer">
${TEMA.map((t) => `<link rel="stylesheet" href="site${t}">`).join('\n')}
<style>${css}</style>
<style>.page{content-visibility:visible!important}html,body{height:auto;background:#666}.pages{padding:20px 0}</style>
</head><body><div class="brewRenderer"><div class="pages">${paginas.join('\n')}</div></div></body></html>`;
fs.mkdirSync(path.join(RAIZ, 'dist/paginas'), { recursive: true });
const previewPath = path.join(RAIZ, 'dist/preview.html');
// o site usa loading="lazy"; o leitor rola e as imagens carregam. Medir sem elas esconde transbordo.
fs.writeFileSync(previewPath, html.replaceAll('loading="lazy"', 'loading="eager"'));

// servidor local só para dist/ (mesma origem para página, fontes e máscaras)
const TIPOS = { '.html': 'text/html', '.css': 'text/css', '.woff2': 'font/woff2', '.woff': 'font/woff', '.ttf': 'font/ttf',
  '.png': 'image/png', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml', '.gif': 'image/gif' };
const servidor = http.createServer(async (req, res) => {
  const p = decodeURIComponent(new URL(req.url, 'http://x').pathname);
  let f = path.join(RAIZ, 'dist', p);
  if (!fs.existsSync(f)) f = (await baixar(SITE + p)) || f; // caminhos absolutos do tema (/assets/...)
  if (!f.startsWith(path.join(RAIZ, 'dist')) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404).end(); return; }
  res.writeHead(200, { 'Content-Type': TIPOS[path.extname(f).toLowerCase()] || 'application/octet-stream' });
  fs.createReadStream(f).pipe(res);
}).listen(0, '127.0.0.1');
await new Promise((ok) => servidor.once('listening', ok));

const browser = await puppeteer.launch({ executablePath: CHROME, headless: true });
const page = await browser.newPage();
await page.setViewport({ width: 1000, height: 1200 });
await page.goto(`http://127.0.0.1:${servidor.address().port}/preview.html`, { waitUntil: 'networkidle0', timeout: 120000 });
await page.evaluate(() => document.fonts.ready);
const semImagem = await page.evaluate(() => [...document.images].filter((i) => !i.complete || !i.naturalHeight).map((i) => i.src));
if (semImagem.length) console.warn(`aviso: ${semImagem.length} imagem(ns) não carregaram (a medida dessas páginas pode mudar):\n  ${semImagem.join('\n  ')}`);
const fontes = await page.evaluate(() => [...document.fonts].filter((f) => f.status === 'loaded').map((f) => f.family));
if (!fontes.some((f) => /BookInsanity/i.test(f))) console.warn('aviso: fonte BookInsanity não carregou; medidas não são confiáveis');

const relatorio = await page.evaluate(() => {
  const intersecta = (a, b) => a.left < b.right - 1 && a.right > b.left + 1 && a.top < b.bottom - 1 && a.bottom > b.top + 1;
  return [...document.querySelectorAll('.page')].map((pg) => {
    const R = pg.getBoundingClientRect();
    const fora = new Set(), sobre = new Set();
    const mascaras = [...pg.querySelectorAll('[class*="imageMask"] img')].map((im) => {
      const r = im.getBoundingClientRect();  // área da imagem recortada à folha
      return { left: Math.max(r.left, R.left), right: Math.min(r.right, R.right), top: Math.max(r.top, R.top), bottom: Math.min(r.bottom, R.bottom) };
    });
    const walker = document.createTreeWalker(pg, NodeFilter.SHOW_TEXT);
    for (let n; (n = walker.nextNode());) {
      if (!n.textContent.trim() || n.parentElement.closest('[class*="imageMask"]')) continue;
      const rg = document.createRange(); rg.selectNodeContents(n);
      for (const r of rg.getClientRects()) {
        if (!r.width) continue;
        const trecho = n.textContent.trim().slice(0, 70);
        if (r.right > R.right + 2 || r.bottom > R.bottom + 2 || r.left < R.left - 2) fora.add(trecho);
        else if (mascaras.some((m) => intersecta(r, m))) sobre.add(trecho);
      }
    }
    return { fora: [...fora], sobre: [...sobre] };
  });
});

const pedidas = process.argv.slice(2).map(Number).filter(Boolean);
const els = await page.$$('.page');
let transbordos = 0;
for (const [i, r] of relatorio.entries()) {
  const n = i + 1, nome = `p${String(n).padStart(2, '0')}`;
  if (!pedidas.length || pedidas.includes(n)) await els[i].screenshot({ path: path.join(RAIZ, `dist/paginas/${nome}.png`) });
  if (pedidas.length && !pedidas.includes(n)) continue;
  if (r.fora.length) { transbordos++; console.log(`${nome} (${origem[i]})  TRANSBORDO: ${r.fora.length} trecho(s) fora da folha\n    "${r.fora[0]}"`); }
  if (r.sobre.length) console.log(`${nome} (${origem[i]})  MASCARA: ${r.sobre.length} trecho(s) sobre imagem com máscara\n    "${r.sobre[0]}"`);
}
await browser.close();
servidor.close();
console.log(`\n${relatorio.length} páginas, ${transbordos} com transbordo. Prints em dist/paginas/, livro inteiro em dist/preview.html`);
process.exit(transbordos ? 1 : 0);
