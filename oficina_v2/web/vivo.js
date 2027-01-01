"use strict";
/* Precios públicos en directo. Solo lectura: sin claves, sin almacenamiento y sin ningún mensaje de órdenes. */
const VIGENCIA = 30000;        // ms sin confirmación a partir de los cuales el precio deja de enseñarse (igual que el motor)
const CALLADO = 10000;         // Kraken solo avisa si el precio cambia: pasado este tiempo se vuelve a pedir
const PARES = ["BTC", "ETH"];

const num = x => { if (x === null || x === undefined || x === "") return NaN; return Number(x); };

/** Cotización válida o null: nunca se completa un dato que falta. */
function cotizacion(c, ahora) {
  const q = {bid: num(c.bid), ask: num(c.ask), cambio: num(c.cambio), recibido: ahora};
  if (!(q.bid > 0 && q.ask >= q.bid && Number.isFinite(q.ask))) return null;
  if (!Number.isFinite(q.cambio)) q.cambio = null;
  q.medio = (q.bid + q.ask) / 2;
  return q;
}
const vigente = (q, ahora) => !!q && ahora >= q.recibido && ahora - q.recibido <= VIGENCIA;

const FUENTES = {
  kraken: {
    nombre: "Kraken", url: "wss://ws.kraken.com/v2",
    inicio: () => [
      {method: "subscribe", params: {channel: "ticker", symbol: PARES.map(p => p + "/EUR"), event_trigger: "bbo", snapshot: true}},
      {method: "subscribe", params: {channel: "ohlc", symbol: PARES.map(p => p + "/EUR"), interval: 60, snapshot: true}}],
    // Un latido de la conexión no confirma ningún precio: a los pares callados se les pide una foto nueva.
    sondeo: callados => callados.flatMap(p => [
      {method: "unsubscribe", params: {channel: "ticker", symbol: [p + "/EUR"], event_trigger: "bbo"}},
      {method: "subscribe", params: {channel: "ticker", symbol: [p + "/EUR"], event_trigger: "bbo", snapshot: true}}]),
    leer(m, ahora) {
      const r = {precios: {}, velas: {}};
      if (!Array.isArray(m.data)) return r;
      for (const d of m.data) {
        const par = String(d.symbol || "").split("/")[0];
        if (!PARES.includes(par) || d.symbol !== par + "/EUR") continue;
        if (m.channel === "ticker") r.precios[par] = cotizacion({bid: d.bid, ask: d.ask, cambio: d.change_pct}, ahora);
        if (m.channel === "ohlc") (r.velas[par] = r.velas[par] || []).push([Date.parse(d.interval_begin), num(d.close)]);
      }
      return r;
    }
  },
  bitvavo: {
    nombre: "Bitvavo", url: "wss://ws.bitvavo.com/v2/",
    inicio: () => [],
    velas: () => PARES.map((p, i) => ({action: "getCandles", requestId: i + 1, market: p + "-EUR", interval: "1h", limit: 25})),
    sondeo: () => PARES.map(p => ({action: "getTicker24h", market: p + "-EUR"})),   // pregunta cada 5 s: el dato siempre es reciente
    leer(m, ahora) {
      const r = {precios: {}, velas: {}};
      if (m.action === "getTicker24h" && m.response) {
        for (const d of [].concat(m.response)) {
          const par = String(d.market || "").split("-")[0];
          if (!PARES.includes(par) || d.market !== par + "-EUR") continue;
          const abre = num(d.open), ult = num(d.last);
          r.precios[par] = cotizacion({bid: d.bid, ask: d.ask, cambio: abre > 0 && ult > 0 ? (ult / abre - 1) * 100 : NaN}, ahora);
        }
      }
      // La respuesta de velas no dice el mercado: se reconoce por requestId; sin él, no se dibuja nada.
      const par = PARES[m.requestId - 1];
      if (m.action === "getCandles" && par && Array.isArray(m.response)) r.velas[par] = m.response.map(v => [num(v[0]), num(v[4])]);
      return r;
    }
  }
};

/** Junta velas por hora, descarta las no válidas y deja las últimas 24 h. */
function unirVelas(antes, nuevas, ahora) {
  const m = new Map(antes || []);
  for (const [t, v] of nuevas) if (Number.isFinite(t) && v > 0 && t <= ahora + 60000) m.set(t, v);
  return [...m].filter(([t]) => ahora - t <= 25 * 3600000).sort((a, b) => a[0] - b[0]);
}

const fmt = (x, d) => x.toLocaleString("es-ES", {minimumFractionDigits: d, maximumFractionDigits: d, useGrouping: "always"});
const eur = x => fmt(x, 2) + "\u00a0€";

/** Una conexión por exchange, con reconexión progresiva (1 s … 30 s). */
class Canal {
  constructor(clave, opciones) {
    Object.assign(this, {clave, f: FUENTES[clave], q: {}, velas: {}, espera: 1000, abierto: false, generacion: 0}, opciones);
    this.ahora = this.ahora || Date.now;
    this.Socket = this.Socket || WebSocket;
  }
  conectar() {
    clearTimeout(this.reintento); clearInterval(this.sonda);
    const g = ++this.generacion, previo = this.ws;
    this.abierto = false; this.nacido = this.ahora();
    if (previo) try { previo.close(); } catch (e) { /* ya cerrado */ }
    let ws;
    try { ws = this.ws = new this.Socket(this.f.url); } catch (e) { this.programar(); return; }
    this.enviar = lista => { if (g === this.generacion && ws.readyState === 1) for (const x of lista) ws.send(JSON.stringify(x)); };
    ws.onopen = () => {
      if (g !== this.generacion) return;
      this.abierto = true;
      this.enviar(this.f.inicio());
      if (this.f.velas) { this.enviar(this.f.sondeo(PARES)); this.enviar(this.f.velas()); }
      let n = 0;
      this.sonda = setInterval(() => { this.sondear(); if (this.f.velas && ++n % 60 === 0) this.enviar(this.f.velas()); }, 5000);
    };
    ws.onmessage = e => { if (g === this.generacion) this.recibir(e.data); };
    ws.onclose = () => { if (g === this.generacion) { this.abierto = false; clearInterval(this.sonda); this.programar(); } };
  }
  programar() {
    clearTimeout(this.reintento);
    this.reintento = setTimeout(() => this.conectar(), this.espera);
    this.espera = Math.min(this.espera * 2, 30000);
  }
  recibir(texto) {
    let m; try { m = JSON.parse(texto); } catch (e) { return; }
    if (!m || typeof m !== "object") return;
    const t = this.ahora(), r = this.f.leer(m, t);
    for (const p of PARES) {
      if (p in r.precios) { this.q[p] = r.precios[p]; if (r.precios[p]) { r.precios[p].generacion = this.generacion; this.espera = 1000; } }
      if (r.velas[p]) this.velas[p] = unirVelas(this.velas[p], r.velas[p], t);
    }
  }
  sondear() {
    const t = this.ahora();
    this.enviar(this.f.sondeo(this.f.velas ? PARES : PARES.filter(p => !this.q[p] || !(t >= this.q[p].recibido && t - this.q[p].recibido < CALLADO))));
  }
  /** Solo vale un precio recibido por la conexión actual, abierta y hace menos de 30 s. Lo demás queda en q como histórico. */
  precio(p) {
    const q = this.q[p];
    return this.abierto && q && q.generacion === this.generacion && vigente(q, this.ahora()) ? q : null;
  }
  /** Conectado pero mudo (típico del móvil al volver de segundo plano): se abre otra conexión. */
  vigilar() {
    const t = this.ahora();
    if (this.abierto && t - this.nacido > VIGENCIA && PARES.some(p => !this.precio(p))) this.conectar();
    else if (!this.abierto && this.ws && this.ws.readyState === 0 && t - this.nacido > 15000) this.conectar();
  }
}

function pintar(doc, canales, elegido) {
  const c = canales[elegido], t = c.ahora(), poner = (el, s) => { if (el.textContent !== s) el.textContent = s; };
  const vivos = PARES.filter(p => c.precio(p)).length;
  doc.getElementById("punto").className = vivos === PARES.length ? "punto ok" : "punto";
  poner(doc.getElementById("conexion"), vivos === PARES.length ? `En directo desde ${c.f.nombre}`
    : vivos ? `${c.f.nombre}: falta el precio de una moneda`
    : c.abierto ? `Conectado a ${c.f.nombre}, esperando precios…` : `Sin conexión con ${c.f.nombre}. Reintentando…`);
  for (const p of PARES) {
    const art = doc.querySelector(`[data-par="${p}"]`), $ = n => art.querySelector(`[data-c="${n}"]`), q = c.precio(p), viejo = c.q[p];
    poner($("precio"), q ? eur(q.medio) : "Sin datos");
    $("precio").className = q ? "precio" : "precio nada";
    const d = q && q.cambio !== null ? q.cambio : null;
    poner($("cambio"), d === null ? "Cambio en 24 h: sin datos" : `${d > 0 ? "▲ Sube" : d < 0 ? "▼ Baja" : "Igual"} ${fmt(Math.abs(d), 2)}\u00a0% en 24 h`);
    $("cambio").className = "cambio" + (d > 0 ? " sube" : d < 0 ? " baja" : "");
    poner($("ask"), q ? eur(q.ask) : "Sin datos");
    poner($("bid"), q ? eur(q.bid) : "Sin datos");
    const s = viejo ? Math.max(0, Math.round((t - viejo.recibido) / 1000)) : 0;
    poner($("edad"), q ? (s < 2 ? "Recibido ahora mismo" : `Recibido hace ${s} s`)
      : viejo ? `Último precio: ${eur(viejo.medio)}, a las ${new Date(viejo.recibido).toLocaleTimeString("es-ES")}. Ya no es actual.`
      : "Esperando el primer precio");
    const v = (c.velas[p] || []).map(x => x[1]); if (q && v.length) v.push(q.medio);
    const g = $("grafico");
    if (q && v.length > 2) {
      const lo = Math.min(...v), hi = Math.max(...v), h = hi - lo || 1;
      const puntos = v.map((y, i) => `${(i / (v.length - 1) * 300).toFixed(1)},${(76 - (y - lo) / h * 72).toFixed(1)}`).join(" ");
      let l = g.querySelector("polyline");
      if (!l) { l = doc.createElementNS("http://www.w3.org/2000/svg", "polyline"); g.appendChild(l); }
      if (l.getAttribute("points") !== puntos) l.setAttribute("points", puntos);
      g.setAttribute("aria-label", `Precio por horas en las últimas 24 horas, entre ${eur(lo)} y ${eur(hi)}`);
      poner($("rango"), `Últimas 24 horas, cierre de cada hora: de ${eur(lo)} a ${eur(hi)}`);
    } else {
      g.replaceChildren(); g.setAttribute("aria-label", "Sin gráfico"); poner($("rango"), "Últimas 24 horas: sin datos");
    }
    const a = canales.kraken.precio(p), b = canales.bitvavo.precio(p);
    poner(doc.getElementById(p + "-kraken"), a ? eur(a.medio) : "Sin datos");
    poner(doc.getElementById(p + "-bitvavo"), b ? eur(b.medio) : "Sin datos");
    poner(doc.getElementById(p + "-dif"), a && b ? fmt(Math.abs(a.medio / b.medio - 1) * 100, 2) + "\u00a0%" : "Sin datos");
  }
}

if (typeof document !== "undefined") {
  const canales = {kraken: new Canal("kraken"), bitvavo: new Canal("bitvavo")};
  let elegido = "kraken";
  const botones = [...document.querySelectorAll("[data-exchange]")], dibujar = () => pintar(document, canales, elegido);
  for (const b of botones) b.addEventListener("click", () => {
    elegido = b.dataset.exchange;
    for (const x of botones) x.setAttribute("aria-pressed", String(x === b));
    dibujar();
  });
  const revisar = () => { for (const c of Object.values(canales)) c.vigilar(); dibujar(); };
  for (const c of Object.values(canales)) c.conectar();
  setInterval(() => { if (!document.hidden) revisar(); }, 1000);
  document.addEventListener("visibilitychange", () => { if (!document.hidden) revisar(); });
  addEventListener("online", () => { for (const c of Object.values(canales)) c.conectar(); });
}
if (typeof module !== "undefined") module.exports = {FUENTES, Canal, cotizacion, vigente, unirVelas, eur, VIGENCIA};
