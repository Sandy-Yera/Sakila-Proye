// Convierte salidas reales de consola (texto) en imágenes PNG con aspecto de
// terminal. Uso: node render.js capturas.json carpeta_salida
// capturas.json: [{ "archivo": "X.png", "titulo": "...", "texto": "..." }, ...]
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

function html(c) {
  // Resalta las líneas de verificación, los prompts y los encabezados
  const lineas = c.texto.replace(/\t/g, '    ').split('\n').map(l => {
    const e = esc(l);
    if (/^\$ /.test(l)) return `<span class="cmd">${e}</span>`;
    if (/^OK\b|\bOK$/.test(l)) return `<span class="ok">${e}</span>`;
    if (/^REVISAR|ALERTA|ATRASO'|ERROR/.test(l)) return `<span class="warn">${e}</span>`;
    if (/^(=+|PASO \d|PARTE \d|=== )/.test(l)) return `<span class="hd">${e}</span>`;
    return e;
  }).join('\n');
  return `<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    body { margin: 0; background: #ffffff; }
    .term { display: inline-block; margin: 0; background: #0f1724; border-radius: 8px;
            overflow: hidden; box-shadow: 0 0 0 1px #1e293b; }
    .bar { background: #1e293b; color: #cbd5e1; font: 600 13px/1 "DejaVu Sans", sans-serif;
           padding: 9px 14px; display: flex; align-items: center; gap: 8px; }
    .dot { width: 11px; height: 11px; border-radius: 50%; display: inline-block; }
    pre { margin: 0; padding: 14px 18px 16px; color: #e2e8f0;
          font: 13px/1.38 "DejaVu Sans Mono", monospace; white-space: pre; }
    .ok { color: #86efac; } .warn { color: #fca5a5; } .hd { color: #fcd34d; } .cmd { color: #7dd3fc; }
  </style></head><body><div class="term"><div class="bar">
    <span class="dot" style="background:#ef4444"></span><span class="dot" style="background:#f59e0b"></span>
    <span class="dot" style="background:#22c55e"></span><span style="margin-left:6px">${esc(c.titulo)}</span>
  </div><pre>${lineas}</pre></div></body></html>`;
}

(async () => {
  const [, , spec, salida] = process.argv;
  const capturas = JSON.parse(fs.readFileSync(spec, 'utf8'));
  fs.mkdirSync(salida, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ deviceScaleFactor: 2, viewport: { width: 1400, height: 900 } });
  for (const c of capturas) {
    await page.setContent(html(c));
    await page.locator('.term').screenshot({ path: path.join(salida, c.archivo) });
    console.log('ok', c.archivo);
  }
  await browser.close();
})();
