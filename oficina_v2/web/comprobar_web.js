// Abre la web en Chrome a tamaño de móvil y exige precios REALES de los dos exchanges. Solo lectura.
// node oficina_v2/web/comprobar_web.js [comprobacion_vivo.json] [carpeta de capturas]
const fs = require("fs"), path = require("path"), {chromium} = require("playwright-core");
const exigir = (ok, texto) => { console.log((ok ? "ok    " : "FALLO ") + texto); if (!ok) process.exitCode = 1; };
const numero = s => Number(s.replace(/[^\d,]/g, "").replace(",", "."));
(async () => {
  const [ref, salida] = process.argv.slice(2);
  const nav = await chromium.launch(process.env.CHROME_CANAL === "no" ? {} : {channel: "chrome"});
  const p = await nav.newPage({viewport: {width: 360, height: 780}, deviceScaleFactor: 2});
  const errores = [], destinos = new Set();
  p.on("pageerror", e => errores.push(String(e)));
  p.on("console", m => m.type() === "error" && errores.push(m.text()));
  p.on("websocket", w => destinos.add(w.url()));
  p.on("request", r => r.url().startsWith("file:") || destinos.add(r.url()));
  await p.goto("file://" + path.join(__dirname, "index.html"));
  const texto = id => p.locator("#" + id).innerText();
  const ids = ["BTC-kraken", "ETH-kraken", "BTC-bitvavo", "ETH-bitvavo"];
  await p.waitForFunction(l => l.every(i => document.getElementById(i).textContent !== "Sin datos"), ids, {timeout: 45000}).catch(() => {});
  const reales = ref && fs.existsSync(ref) ? JSON.parse(fs.readFileSync(ref, "utf8")) : [];
  for (const id of ids) {
    const t = await texto(id), [par, ex] = id.split("-"), v = numero(t);
    exigir(v > 0, `${id}: ${t}`);
    const r = reales.find(x => x.exchange === ex)?.pares?.[par === "BTC" ? "XBTEUR" : "ETHEUR"];
    if (r) exigir(Math.abs(v / Number(r.mejor_bid) - 1) < 0.03, `${id}: coincide con la API REST (${r.mejor_bid}) con menos de un 3 % de diferencia`);
  }
  for (const ex of ["kraken", "bitvavo"]) {
    await p.click(`[data-exchange=${ex}]`);
    await p.waitForFunction(() => document.querySelectorAll(".moneda polyline").length === 2, null, {timeout: 15000}).catch(() => {});
    exigir(await p.locator(".moneda polyline").count() === 2, `${ex}: gráficos de 24 h`);
    exigir((await texto("conexion")).startsWith("En directo"), `${ex}: ${await texto("conexion")}`);
    if (salida) await p.screenshot({path: path.join(salida, `web-movil-${ex}.png`), fullPage: true});
  }
  // Kraken: darse de baja y volver a suscribirse debe devolver un precio nuevo (así se confirma un par callado).
  const fotos = await p.evaluate(() => new Promise(fin => {
    const w = new WebSocket("wss://ws.kraken.com/v2"), par = {channel: "ticker", symbol: ["ETH/EUR"], event_trigger: "bbo"};
    let n = 0; const di = (method, x) => w.send(JSON.stringify({method, params: {...par, ...x}}));
    setTimeout(() => fin(n), 15000);
    w.onopen = () => di("subscribe", {snapshot: true});
    w.onmessage = e => { const m = JSON.parse(e.data); if (m.channel !== "ticker" || m.type !== "snapshot") return;
      if (++n === 1) { di("unsubscribe"); di("subscribe", {snapshot: true}); } else { w.close(); fin(n); } };
  }));
  exigir(fotos === 2, `kraken: volver a pedir un precio funciona (${fotos} fotos)`);
  await p.waitForTimeout(40000);      // más que la vigencia de 30 s: si sigue en directo es que se actualiza sola
  for (const id of ids) exigir(numero(await texto(id)) > 0, `${id}: sigue al día 40 s después (${await texto(id)})`);
  exigir(await p.evaluate(() => document.documentElement.scrollWidth) <= 360, "cabe en 360 px");
  exigir([...destinos].every(u => ["wss://ws.kraken.com/v2", "wss://ws.bitvavo.com/v2/"].includes(u)), "solo conecta con: " + [...destinos].join(", "));
  exigir(errores.length === 0, "sin errores en la consola " + errores.join(" | "));
  await nav.close();
})().catch(e => { console.error(e); process.exit(1); });
