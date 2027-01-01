"""Demo SINTÉTICA del libro de limitadas: precios inventados, base temporal, sin red, sin motor y sin señales.

python -m oficina_v2.demo_limitadas

Pasa el mismo guion por los dos modelos de volumen para ver cuánto depende el resultado del supuesto.
No mide rentabilidad: el guion está escrito a mano.
"""
import json
import tempfile
from pathlib import Path

from .limitadas import HORA, Barra, LibroLimitadas, completar
from .market import D, Quote, Rules

PAR, T = "XBTEUR", 1800000000 // HORA * HORA
REGLAS = Rules(D("0.001"), D(5), 3, D("0.01"))


def _guion(modelo):
    barra = lambda h, low, high, vol: Barra(T + h * HORA, D(100), D(high), D(low), D(100), D(vol))
    # Falta la hora 1: se imputa con volumen 0 y debe aparecer en el informe.
    barras = completar([barra(0, 97, 103, 20), barra(2, 96, 102, 30), barra(3, 99, 103, 20), barra(4, 100, 106, 40)])
    cot = lambda now: Quote(PAR, now, ((D(99), D(10)),), ((D(101), D(10)),))
    with tempfile.TemporaryDirectory() as td:
        libro = LibroLimitadas(Path(td) / "demo.sqlite", "100", "0.0025", modelo=modelo)
        try:
            def poner(id, lado, qty, precio, now, horas):
                libro.poner(id, PAR, lado, D(qty), D(precio), cot(now), REGLAS, now, horas)
            poner("compra", "BUY", "0.3", "98", T, 6)
            poner("compra-lejana", "BUY", "0.2", "90", T, 2)
            poner("compra-cancelada", "BUY", "0.2", "97", T, 10)
            libro.procesar(PAR, barras, REGLAS, T + HORA)
            tarde = T + 3 * HORA + 600
            libro.cancelar("compra-cancelada", "cancelación tardía", tarde)     # faltaban por procesar las horas 1 y 2
            libro.procesar(PAR, barras, REGLAS, tarde)
            poner("venta", "SELL", "0.1", "104", tarde, 5)
            poner("venta-parada", "SELL", "0.1", "110", tarde, 5)
            libro.procesar(PAR, barras, REGLAS, T + 5 * HORA)
            libro.parar("STOP de la demo", T + 5 * HORA + 1)
            return {"informe": libro.informe(), "conciliacion": libro.conciliar()}
        finally:
            libro.cerrar()


def demo():
    return {m: _guion(m) for m in ("rango", "total")}


if __name__ == "__main__":
    print(json.dumps({"aviso": "Precios inventados. No mide rentabilidad.", **demo()}, indent=2, ensure_ascii=False))
