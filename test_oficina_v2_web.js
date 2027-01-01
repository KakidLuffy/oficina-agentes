// Lo lanza test_oficina_v2_web.py. Sin red: un WebSocket de mentira y un reloj manual.
const test = require("node:test"), eq = require("node:assert/strict");
const {FUENTES, Canal, cotizacion, unirVelas, eur} = require("./oficina_v2/web/vivo.js");
let T, M;   // reloj del sistema y reloj monótono
const pasa = ms => { T += ms; M += ms; };
class Falso { constructor(url) { this.url = url; this.readyState = 0; this.env = []; Falso.todos.push(this); }
  send(x) { this.env.push(JSON.parse(x)); } close() { this.readyState = 3; }
  abrir() { this.readyState = 1; this.onopen(); } di(m) { this.onmessage({data: typeof m === "string" ? m : JSON.stringify(m)}); } }
const canales = [];
const canal = k => { const c = new Canal(k, {reloj: () => ({fecha: T, mono: M}), Socket: Falso}); canales.push(c); c.conectar(); return [c, Falso.todos.at(-1)]; };
test.afterEach(() => { for (const c of canales.splice(0)) c.soltar(); });   // también si la prueba falla: sin temporizadores colgando
const tick = (bid, ask, s = "BTC/EUR") => ({channel: "ticker", type: "update", data: [{symbol: s, bid, ask, change_pct: -1.5}]});
test.beforeEach(() => { T = 1.8e12; M = 5000; Falso.todos = []; });

test("rechaza precios ausentes, cruzados o no numéricos; nunca 0", () => {
  for (const c of [{}, {bid: 0, ask: 1}, {bid: 2, ask: 1}, {bid: "x", ask: 1}, {bid: 1}, {bid: null, ask: 1}, {bid: 1, ask: Infinity}]) eq.equal(cotizacion(c), null);
  eq.equal(cotizacion({bid: "1", ask: "3"}).medio, 2);
  eq.equal(cotizacion({bid: 1, ask: 3}).cambio, null);
});
test("Kraken: el precio caduca a los 30 s y los latidos no lo renuevan", () => {
  const [c, w] = canal("kraken"); w.abrir(); w.di(tick(100, 102));
  eq.equal(c.precio("BTC").medio, 101); eq.equal(c.precio("ETH"), null);
  for (let i = 0; i < 3; i++) { pasa(10000); w.di({channel: "heartbeat"}); eq.ok(c.precio("BTC")); }
  pasa(1); eq.equal(c.precio("BTC"), null); eq.equal(c.ultimo.BTC.medio, 101, "queda solo como historia");
});
for (const [k, di] of [["kraken", (w, p, b) => w.di(tick(b, b + 2, p + "/EUR"))],
  ["bitvavo", (w, p, b) => w.di({action: "getTicker24h", response: {market: p + "-EUR", bid: b, ask: b + 2}})]]) {
  test(k + ": al cerrarse y al reconectar no queda ningún precio hasta que llega uno nuevo de cada par", () => {
    const [c, w] = canal(k); w.abrir(); di(w, "BTC", 100); di(w, "ETH", 10); eq.ok(c.precio("BTC") && c.precio("ETH"));
    pasa(1000); w.onclose(); eq.equal(c.precio("BTC"), null); eq.equal(c.precio("ETH"), null);
    c.conectar(); const n = Falso.todos.at(-1); eq.equal(c.precio("BTC"), null);
    n.abrir(); pasa(1000); n.di({channel: "heartbeat"}); eq.equal(c.precio("BTC"), null, "el latido no resucita");
    di(w, "BTC", 500); eq.equal(c.precio("BTC"), null, "mensaje tardío de la conexión vieja");
    di(n, "BTC", 200); eq.equal(c.precio("BTC").medio, 201); eq.equal(c.precio("ETH"), null, "cada par se confirma por separado");
    eq.equal(c.ultimo.ETH.medio, 11);
  });
  test(k + ": un reloj que se atrasa, o que salta al dormir el equipo, retira el precio", () => {
    for (const mover of [() => { T -= 20000; }, () => { T += 31000; }, () => { M += 31000; }, () => { M += 25000; T += 5000 - 20000; }]) {
      const [c, w] = canal(k); w.abrir(); di(w, "BTC", 100); mover(); eq.equal(c.precio("BTC"), null); pasa(1); eq.equal(c.precio("BTC"), null);
    }
  });
}
test("reloj atrasado: la vigilancia abre una conexión nueva en vez de esperar a que se ponga en hora", () => {
  const [c, w] = canal("kraken"); w.abrir(); w.di(tick(100, 102)); T -= 3600000; c.vigilar(); eq.equal(Falso.todos.length, 2);
  Falso.todos[1].abrir(); Falso.todos[1].di(tick(100, 102)); eq.ok(c.precio("BTC"));
});
test("socket cerrándose sin avisar todavía: no hay precio", () => {
  const [c, w] = canal("kraken"); w.abrir(); w.di(tick(100, 102)); w.readyState = 2; eq.equal(c.precio("BTC"), null);
});
test("Kraken quieto: se vuelve a pedir la cotización del par a los 12 s, sin repetir la petición cada segundo", () => {
  const [c, w] = canal("kraken"); w.abrir(); w.di(tick(100, 102)); w.di(tick(10, 12, "ETH/EUR")); w.env.length = 0;
  for (let i = 0; i < 14; i++) { pasa(1000); w.di(tick(100, 102)); c.vigilar(); }
  eq.deepEqual(w.env.map(m => [m.method, ...m.params.symbol]), [["unsubscribe", "ETH/EUR"], ["subscribe", "ETH/EUR"]]);
  eq.equal(w.env[1].params.snapshot, true);
  w.di(tick(10, 12, "ETH/EUR")); pasa(20000); eq.ok(c.precio("ETH"), "la respuesta sí confirma"); eq.equal(Falso.todos.length, 1);
});
test("si falta un solo par no se tira el otro hasta pasados 2 min", () => {
  const [c, w] = canal("kraken"); w.abrir();
  for (let i = 0; i < 120; i++) { pasa(1000); w.di(tick(100, 102)); c.vigilar(); eq.ok(c.precio("BTC")); }
  eq.equal(Falso.todos.length, 1); pasa(1000); c.vigilar(); eq.equal(Falso.todos.length, 2);
});
test("Kraken en mantenimiento: sin precios hasta que vuelve y manda uno nuevo", () => {
  const [c, w] = canal("kraken"); w.abrir(); w.di(tick(100, 102));
  const estado = system => w.di({channel: "status", type: "update", data: [{system}]});
  estado("maintenance"); eq.equal(c.precio("BTC"), null); w.di(tick(100, 102)); eq.equal(c.precio("BTC"), null);
  estado("online"); eq.equal(c.precio("BTC"), null, "lo recibido durante la parada no vale"); w.di(tick(103, 105)); eq.equal(c.precio("BTC").medio, 104);
});
test("avisa al instante de cada cambio visible, sin esperar al repintado de cada segundo", () => {
  const [c, w] = canal("kraken"); let n = 0; c.alCambiar = () => { n++; };
  const cambia = f => { const a = n; f(); return n > a; };
  w.abrir(); eq.ok(cambia(() => w.di(tick(100, 102)))); eq.ok(!cambia(() => w.di(tick(101, 103))));
  eq.ok(cambia(() => w.di(tick(103, 102)))); eq.ok(cambia(() => w.onclose())); eq.equal(c.fallo, true);
});
test("sin red: se suelta la conexión y los cierres tardíos no duplican reintentos", () => {
  const [c, w] = canal("bitvavo"); w.abrir(); c.soltar(); c.programar(); eq.equal(c.precio("BTC"), null); eq.equal(w.readyState, 3);
  const e = c.espera; w.onclose(); eq.equal(c.espera, e);
});
test("un dato inválido retira el precio anterior y la basura no rompe nada", () => {
  const [c, w] = canal("kraken"); w.abrir(); w.di(tick(100, 102));
  for (const x of ["{", "null", "[]", "3", {data: [{}]}, {data: [null]}, {channel: "status", data: []}, tick(1, 2, "DOGE/EUR"), tick(1, 2, "BTC/USD")]) w.di(x);
  eq.equal(c.precio("BTC").medio, 101); w.di(tick(103, 102)); eq.equal(c.precio("BTC"), null);
});
test("Bitvavo: sondeo, cambio calculado y velas solo con requestId", () => {
  const [c, w] = canal("bitvavo"); w.abrir();
  w.di({action: "getTicker24h", response: {market: "BTC-EUR", open: "100", last: "110", bid: "109", ask: "111"}});
  eq.equal(Math.round(c.precio("BTC").cambio), 10);
  const v = [[T - 3600000, "1", "1", "1", "105", "9"]];
  w.di({action: "getCandles", response: v}); eq.deepEqual(c.velas, {});
  w.di({action: "getCandles", requestId: 2, response: v}); eq.equal(c.velas.ETH[0][1], 105); eq.equal(c.velas.BTC, undefined);
});
test("solo envía mensajes de lectura", () => {
  for (const k of ["kraken", "bitvavo"]) { const [c, w] = canal(k); w.abrir(); pasa(13000); c.vigilar();
    for (const m of w.env) eq.ok(["subscribe", "unsubscribe"].includes(m.method) && ["ticker", "ohlc"].includes(m.params.channel) || ["getCandles", "getTicker24h"].includes(m.action)); }
});
test("conexión muda: abre otra e ignora la vieja; al cerrarse, espera cada vez más", () => {
  const [c, w] = canal("kraken"); w.abrir(); w.di(tick(100, 102)); pasa(31000); c.vigilar();
  eq.equal(Falso.todos.length, 2); w.di(tick(1, 2)); eq.equal(c.precio("BTC"), null);
  c.espera = 1000;
  for (const x of [2000, 4000, 8000, 16000, 30000, 30000]) { Falso.todos.at(-1).onclose(); eq.equal(c.espera, x); c.conectar(); }
});
test("velas ordenadas, sin duplicados ni valores imposibles, 24 h", () => {
  const h = 3600000; eq.deepEqual(unirVelas([[T - h, 5]], [[T - h, 6], [T - 2 * h, 4], [T - 30 * h, 1], [T, 0], [NaN, 3], [T + h, 9]], T), [[T - 2 * h, 4], [T - h, 6]]);
});
test("formato español", () => eq.equal(eur(46559.35), "46.559,35\u00a0€"));
