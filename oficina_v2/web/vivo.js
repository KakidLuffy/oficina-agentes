"use strict";
/* Precios públicos en directo. Solo lectura: sin claves, sin almacenamiento y sin ningún mensaje de órdenes. */
const VIGENCIA = 30000;        // ms desde que el exchange mandó el precio de ESE par hasta que deja de enseñarse (igual que el motor)
const REPEDIR = 12000;         // Kraken solo avisa si el precio cambia: pasado este tiempo se le pide la cotización otra vez
const PARES = ["BTC", "ETH"];

const num = x => { if (x === null || x === undefined || x === "") return NaN; return Number(x); };

/** Cotización válida o null: nunca se completa un dato que falta. */
function cotizacion(c) {
  const q = {bid: num(c.bid), ask: num(c.ask), cambio: num(c.cambio)};
  if (!(q.bid > 0 && q.ask >= q.bid && Number.isFinite(q.ask))) return null;
  if (!Number.isFinite(q.cambio)) q.cambio = null;
  q.medio = (q.bid + q.ask) / 2;
  return q;
}
/* Dos relojes: el del sistema cuenta el tiempo dormido y el monótono no se puede atrasar. Manda el más pesimista. */
const transcurrido = (desde, ahora) => {
  const d = ahora.fecha - desde.fecha, m = ahora.mono - desde.mono;
  return d >= 0 && m >= 0 ? Math.max(d, m) : Infinity;
};

const tickerKraken = (method, pares) => ({method, params: {channel: "ticker", symbol: pares.map(p => p + "/EUR"), event_trigger: "bbo",
  ...(method === "subscribe" ? {snapshot: true} : {})}});

const FUENTES = {
  kraken: {
    nombre: "Kraken", url: "wss://ws.kraken.com/v2",
    inicio: () => [
      tickerKraken("subscribe", PARES),
      {method: "subscribe", params: {channel: "ohlc", symbol: PARES.map(p => p + "/EUR"), interval: 60, snapshot: true}}],
    sondeo: () => [],
    repedir: p => [tickerKraken("unsubscribe", [p]), tickerKraken("subscribe", [p])],   // la nueva suscripción trae la cotización actual
    leer(m) {   // los latidos ("heartbeat") no traen precio: no confirman nada
      const r = {precios: {}, velas: {}};
      if (m.success === false) r.error = String(m.error || "suscripción rechazada");
      if (!Array.isArray(m.data)) return r;
      if (m.channel === "status" && m.data[0]) r.parado = m.data[0].system !== "online";   // en mantenimiento no hay mercado
      for (const d of m.data) {
        if (!d) continue;
        const par = String(d.symbol || "").split("/")[0];
        if (!PARES.includes(par) || d.symbol !== par + "/EUR") continue;
        if (m.channel === "ticker") r.precios[par] = cotizacion({bid: d.bid, ask: d.ask, cambio: d.change_pct});
        if (m.channel === "ohlc") (r.velas[par] = r.velas[par] || []).push([Date.parse(d.interval_begin), num(d.close)]);
      }
      return r;
    }
  },
  bitvavo: {
    nombre: "Bitvavo", url: "wss://ws.bitvavo.com/v2/",
    inicio: () => PARES.map((p, i) => ({action: "getCandles", requestId: i + 1, market: p + "-EUR", interval: "1h", limit: 25})),
    sondeo: () => PARES.map(p => ({action: "getTicker24h", market: p + "-EUR"})),   // pregunta cada 5 s: el dato siempre es reciente
    repedir: () => [],
    leer(m) {
      const r = {precios: {}, velas: {}};
      if (m.error || m.errorCode) r.error = String(m.error || m.errorCode);
      if (m.action === "getTicker24h" && m.response) {
        for (const d of [].concat(m.response)) {
          if (!d) continue;
          const par = String(d.market || "").split("-")[0];
          if (!PARES.includes(par) || d.market !== par + "-EUR") continue;
          const abre = num(d.open), ult = num(d.last);
          r.precios[par] = cotizacion({bid: d.bid, ask: d.ask, cambio: abre > 0 && ult > 0 ? (ult / abre - 1) * 100 : NaN});
        }
      }
      // La respuesta de velas no dice el mercado: se reconoce por requestId; sin él, no se dibuja nada.
      const par = PARES[m.requestId - 1];
      if (m.action === "getCandles" && par && Array.isArray(m.response)) r.velas[par] = m.response.filter(Array.isArray).map(v => [num(v[0]), num(v[4])]);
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

/** Una conexión por exchange, con reconexión progresiva (1 s … 30 s).
 *  `q` solo tiene precios recibidos por la conexión abierta; al perderla pasan a `ultimo`, que es historia y nunca se enseña como actual. */
class Canal {
  constructor(clave, opciones) {
    Object.assign(this, {clave, f: FUENTES[clave], q: {}, ultimo: {}, pedido: {}, velas: {}, espera: 1000, abierto: false, parado: false, fallo: false, error: "", generacion: 0, alCambiar() {}}, opciones);
    this.reloj = this.reloj || (() => ({fecha: Date.now(), mono: performance.now()}));
    this.Socket = this.Socket || WebSocket;
  }
  edad(desde) { return transcurrido(desde, this.reloj()); }
  /** Cierra la conexión actual e invalida sus precios. Lo que llegue tarde por ella se ignora. */
  soltar() {
    this.generacion++; clearTimeout(this.reintento); clearInterval(this.sonda);
    this.abierto = false; this.parado = false; this.q = {}; this.pedido = {};
    const previo = this.ws; this.ws = null;
    if (previo) try { previo.close(); } catch (e) { /* ya cerrado */ }
    this.alCambiar();
  }
  conectar() {
    this.soltar();
    const g = this.generacion; this.nacido = this.reloj();
    let ws;
    try { ws = this.ws = new this.Socket(this.f.url); } catch (e) { this.programar(); return; }
    ws.onopen = () => {
      if (g !== this.generacion) return;
      this.abierto = true; this.fallo = false; this.error = ""; this.nacido = this.reloj();
      this.enviar(this.f.sondeo()); this.enviar(this.f.inicio());
      let n = 0;   // las velas se vuelven a pedir cada 5 min; Kraken las manda solo
      if (this.f.sondeo().length) this.sonda = setInterval(() => this.enviar(++n % 60 ? this.f.sondeo() : [...this.f.sondeo(), ...this.f.inicio()]), 5000);
    };
    ws.onmessage = e => { if (g === this.generacion) this.recibir(e.data); };
    ws.onclose = () => { if (g === this.generacion) { this.soltar(); this.programar(); } };
  }
  enviar(lista) { if (this.abierto && this.ws.readyState === 1) for (const x of lista) this.ws.send(JSON.stringify(x)); }
  programar() {
    this.fallo = true; this.alCambiar();
    clearTimeout(this.reintento);
    this.reintento = setTimeout(() => this.conectar(), this.espera);
    this.espera = Math.min(this.espera * 2, 30000);
  }
  recibir(texto) {
    let m; try { m = JSON.parse(texto); } catch (e) { return; }
    if (!m || typeof m !== "object") return;
    const r = this.f.leer(m), t = this.reloj(), ver = () => PARES.map(p => !!this.q[p] + " " + !!this.velas[p]).join() + this.parado, antes = ver();
    if (r.error) this.error = r.error;
    if (r.parado !== undefined) { this.parado = r.parado; if (r.parado) this.q = {}; }
    for (const p of PARES) {
      if (p in r.precios && !this.parado) {
        const q = r.precios[p];
        this.q[p] = q && {...q, recibido: t};
        if (q) { this.ultimo[p] = this.q[p]; this.espera = 1000; }
      }
      if (r.velas[p]) this.velas[p] = unirVelas(this.velas[p], r.velas[p], t.fecha);
    }
    if (antes !== ver()) this.alCambiar();   // aparece o se pierde un precio: se pinta ya
  }
  /** Único acceso al precio actual: conexión abierta, mercado en marcha y cotización de este par de hace 30 s o menos. */
  precio(p) {
    const q = this.q[p];
    return this.abierto && !this.parado && this.ws.readyState === 1 && q && this.edad(q.recibido) <= VIGENCIA ? q : null;
  }
  /** Se llama cada segundo: pide los precios que envejecen y abre otra conexión si la actual está muda. */
  vigilar() {
    const t = this.reloj();
    if (!this.abierto) { if (this.ws && this.edad(this.nacido) > 15000) this.conectar(); return; }
    const faltan = PARES.filter(p => !this.precio(p)), vida = this.edad(this.nacido);
    if (faltan.length && vida > (faltan.length === PARES.length ? 1 : 4) * VIGENCIA) { this.conectar(); return; }
    for (const p of PARES) {
      const desde = this.q[p] ? this.q[p].recibido : this.nacido;
      if (this.edad(desde) >= REPEDIR && (!this.pedido[p] || this.edad(this.pedido[p]) >= REPEDIR)) {
        this.pedido[p] = t; this.enviar(this.f.repedir(p));
      }
    }
  }
}

/** Estado de la conexión en una frase corta; la sala y la línea de estado dicen siempre lo mismo. */
function estadoDe(c) {
  const vivos = PARES.filter(p => c.precio(p)).length;
  if (vivos === PARES.length) return {ok: true, sala: "Recibe precios", texto: `En directo desde ${c.f.nombre}`};
  if (vivos) return {ok: false, sala: "Falta una moneda", texto: `${c.f.nombre}: falta el precio de una moneda`};
  if (c.parado) return {ok: false, sala: "Mercado parado", texto: `${c.f.nombre} ha parado su mercado. No hay precios actuales.`};
  return c.abierto ? {ok: false, sala: "Esperando precios", texto: `Conectado a ${c.f.nombre}, esperando precios…`}
    : !c.fallo ? {ok: false, sala: "Conectando…", texto: `Conectando con ${c.f.nombre}…`}
    : {ok: false, sala: "Sin conexión", texto: `Sin conexión con ${c.f.nombre}. Reintentando…`};
}

function pintar(doc, canales, elegido) {
  const c = canales[elegido], poner = (el, s) => { if (el.textContent !== s) el.textContent = s; };
  for (const [clave, canal] of Object.entries(canales)) {
    const sala = doc.querySelector(`[data-sala="${clave}"]`), e = estadoDe(canal);
    sala.classList.toggle("apagada", !PARES.some(p => canal.precio(p)));
    poner(sala.querySelector(".chapa"), e.sala);
    for (const p of PARES) { const q = canal.precio(p); poner(sala.querySelector(`[data-s="${p}"]`), q ? eur(q.medio) : "Sin datos"); }
  }
  const estado = estadoDe(c);
  doc.getElementById("punto").className = estado.ok ? "punto ok" : "punto";
  poner(doc.getElementById("conexion"), estado.texto);
  for (const p of PARES) {
    const art = doc.querySelector(`[data-par="${p}"]`), $ = n => art.querySelector(`[data-c="${n}"]`), q = c.precio(p), viejo = c.ultimo[p];
    poner($("precio"), q ? eur(q.medio) : "Sin datos");
    $("precio").className = q ? "precio" : "precio nada";
    const d = q && q.cambio !== null ? q.cambio : null;
    poner($("cambio"), d === null ? "Cambio en 24 h: sin datos" : `${d > 0 ? "▲ Sube" : d < 0 ? "▼ Baja" : "Igual"} ${fmt(Math.abs(d), 2)}\u00a0% en 24 h`);
    $("cambio").className = "cambio" + (d > 0 ? " sube" : d < 0 ? " baja" : "");
    poner($("ask"), q ? eur(q.ask) : "Sin datos");
    poner($("bid"), q ? eur(q.bid) : "Sin datos");
    const s = q ? Math.round(c.edad(q.recibido) / 1000) : 0;
    poner($("edad"), q ? (s < 2 ? "Recibido ahora mismo" : `Recibido hace ${s} s`)
      : viejo ? `Último precio recibido: ${eur(viejo.medio)}, a las ${new Date(viejo.recibido.fecha).toLocaleTimeString("es-ES")}. Ya no es actual.`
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
  for (const c of Object.values(canales)) c.alCambiar = dibujar;
  const todos = f => { for (const c of Object.values(canales)) f(c); dibujar(); };
  let ronda = canales.kraken.reloj();
  /* Tras una pausa larga (móvil bloqueado, portátil dormido) puede haber mensajes viejos en cola: se empieza con conexiones nuevas. */
  const revisar = () => {
    const pausa = canales.kraken.edad(ronda) > VIGENCIA; ronda = canales.kraken.reloj();
    todos(c => pausa ? c.conectar() : c.vigilar());
  };
  todos(c => c.conectar());
  setInterval(() => { if (!document.hidden) revisar(); }, 1000);
  document.addEventListener("visibilitychange", () => { if (!document.hidden) revisar(); });
  addEventListener("pageshow", e => { if (e.persisted) todos(c => c.conectar()); });
  addEventListener("offline", () => todos(c => { c.soltar(); c.programar(); }));
  addEventListener("online", () => todos(c => { c.espera = 1000; c.conectar(); }));
}
if (typeof module !== "undefined") module.exports = {FUENTES, Canal, cotizacion, transcurrido, unirVelas, eur, VIGENCIA};
