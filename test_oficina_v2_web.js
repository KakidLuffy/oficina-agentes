// Lo lanza test_oficina_v2_web.py. Sin red: un WebSocket de mentira y un reloj manual.
const test = require("node:test"), eq = require("node:assert/strict");
const {FUENTES, Canal, cotizacion, unirVelas, eur} = require("./oficina_v2/web/vivo.js");
let T;
class Falso { constructor(url) { this.url = url; this.readyState = 0; this.env = []; Falso.todos.push(this); }
  send(x) { this.env.push(JSON.parse(x)); } close() { this.readyState = 3; }
  abrir() { this.readyState = 1; this.onopen(); } di(m) { this.onmessage({data: typeof m === "string" ? m : JSON.stringify(m)}); } }
const canal = k => { const c = new Canal(k, {ahora: () => T, Socket: Falso}); c.conectar(); return [c, Falso.todos.at(-1)]; };
const fin = c => { clearInterval(c.sonda); clearTimeout(c.reintento); };
const tick = (bid, ask, s = "BTC/EUR") => ({channel: "ticker", type: "update", data: [{symbol: s, bid, ask, change_pct: -1.5}]});
test.beforeEach(() => { T = 1.8e12; Falso.todos = []; });

test("rechaza precios ausentes, cruzados o no numéricos; nunca 0", () => {
  for (const c of [{}, {bid: 0, ask: 1}, {bid: 2, ask: 1}, {bid: "x", ask: 1}, {bid: 1}, {bid: null, ask: 1}, {bid: 1, ask: Infinity}]) eq.equal(cotizacion(c, T), null);
  eq.equal(cotizacion({bid: "1", ask: "3"}, T).medio, 2);
  eq.equal(cotizacion({bid: 1, ask: 3}, T).cambio, null);
});
test("Kraken: caduca a los 30 s del último precio del par; un latido no lo renueva", () => {
  const [c, w] = canal("kraken"); w.abrir(); w.di(tick(100, 102));
  eq.equal(c.precio("BTC").medio, 101); eq.equal(c.precio("ETH"), null);
  T += 20000; w.di({channel: "heartbeat"}); w.di(tick(5, 6, "ETH/EUR")); T += 11000;
  eq.equal(c.precio("BTC"), null, "ni el latido ni el otro par lo confirman"); eq.ok(c.precio("ETH")); fin(c);
});
test("Kraken: si un par lleva 10 s callado, pide su precio otra vez en lugar de suponerlo", () => {
  const [c, w] = canal("kraken"); w.abrir(); w.di(tick(100, 102)); w.di(tick(5, 6, "ETH/EUR")); T += 11000; w.di(tick(100, 102)); w.env = [];
  c.sondear(); eq.deepEqual(w.env.map(m => [m.method, m.params.channel, m.params.symbol]), [["unsubscribe", "ticker", ["ETH/EUR"]], ["subscribe", "ticker", ["ETH/EUR"]]]); fin(c);
});
test("al cortarse o reconectar no queda ningún precio activo hasta recibir uno nuevo", () => {
  for (const k of ["kraken", "bitvavo"]) {
    const [c, w] = canal(k); w.abrir();
    const da = (x, par) => x.di(k === "kraken" ? tick(100, 102, par + "/EUR") : {action: "getTicker24h", response: {market: par + "-EUR", open: "1", last: "1", bid: "100", ask: "102"}});
    da(w, "BTC"); da(w, "ETH"); T += 1000; w.onclose();
    for (const p of ["BTC", "ETH"]) { eq.equal(c.precio(p), null); eq.equal(c.q[p].medio, 101, "queda como último precio conocido"); }
    c.conectar(); const n = Falso.todos.at(-1); eq.equal(c.precio("BTC"), null); n.abrir(); n.di({channel: "heartbeat"});
    eq.equal(c.precio("BTC"), null); da(n, "BTC"); eq.ok(c.precio("BTC")); eq.equal(c.precio("ETH"), null); fin(c);
  }
});
test("si el reloj retrocede, el precio deja de valer", () => {
  const [c, w] = canal("kraken"); w.abrir(); w.di(tick(100, 102)); T -= 20000; eq.equal(c.precio("BTC"), null); fin(c);
});
test("un dato inválido retira el precio anterior y la basura no rompe nada", () => {
  const [c, w] = canal("kraken"); w.abrir(); w.di(tick(100, 102));
  for (const x of ["{", "null", "[]", "3", {data: [{}]}, tick(1, 2, "DOGE/EUR"), tick(1, 2, "BTC/USD")]) w.di(x);
  eq.equal(c.precio("BTC").medio, 101); w.di(tick(103, 102)); eq.equal(c.precio("BTC"), null); fin(c);
});
test("Bitvavo: sondeo, cambio calculado y velas solo con requestId", () => {
  const [c, w] = canal("bitvavo"); w.abrir();
  w.di({action: "getTicker24h", response: {market: "BTC-EUR", open: "100", last: "110", bid: "109", ask: "111"}});
  eq.equal(Math.round(c.precio("BTC").cambio), 10);
  const v = [[T - 3600000, "1", "1", "1", "105", "9"]];
  w.di({action: "getCandles", response: v}); eq.deepEqual(c.velas, {});
  w.di({action: "getCandles", requestId: 2, response: v}); eq.equal(c.velas.ETH[0][1], 105); eq.equal(c.velas.BTC, undefined); fin(c);
});
test("solo envía mensajes de lectura", () => {
  for (const k of ["kraken", "bitvavo"]) { const [c, w] = canal(k); w.abrir();
    for (const m of w.env) eq.ok(["subscribe", "unsubscribe"].includes(m.method) && ["ticker", "ohlc"].includes(m.params.channel) || ["getCandles", "getTicker24h"].includes(m.action)); fin(c); }
});
test("conexión muda: abre otra e ignora la vieja; al cerrarse, espera cada vez más", () => {
  const [c, w] = canal("kraken"); w.abrir(); w.di(tick(100, 102)); T += 31000; c.vigilar();
  eq.equal(Falso.todos.length, 2); w.di(tick(1, 2)); eq.equal(c.precio("BTC"), null);
  const n = Falso.todos[1]; c.espera = 1000;
  for (const x of [2000, 4000, 8000, 16000, 30000, 30000]) { n.onclose(); eq.equal(c.espera, x); } fin(c);
});
test("velas ordenadas, sin duplicados ni valores imposibles, 24 h", () => {
  const h = 3600000; eq.deepEqual(unirVelas([[T - h, 5]], [[T - h, 6], [T - 2 * h, 4], [T - 30 * h, 1], [T, 0], [NaN, 3], [T + h, 9]], T), [[T - 2 * h, 4], [T - h, 6]]);
});
test("formato español", () => eq.equal(eur(46559.35), "46.559,35\u00a0€"));
