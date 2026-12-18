"""Pruebas del informe final (CRITERIOS.md §12). Sin internet:  python -m unittest test_informe_final"""
import json
import os
import shutil
import tempfile
import unittest
from datetime import datetime, timezone

import informe_final as inf


def montar(veredictos):
    raiz = tempfile.mkdtemp()
    for c in ("datos", "datos_bitvavo", "datos_sala"):
        os.makedirs(os.path.join(raiz, c))
    d = os.path.join(raiz, "datos")
    json.dump({"capital_inicial": 10, "inicio": "2026-11-11T23:09:56+00:00",
               "agentes": [{"nombre": "A", "apagado": False, "costes": 0.5}, {"nombre": "B", "apagado": True, "costes": 0.3}]},
              open(os.path.join(d, "estado.json"), "w"))
    with open(os.path.join(d, "historial_v2.csv"), "w") as f:
        f.write("fecha_utc,precio_eur,A,B,Comprar y mantener,Comprar y mantener (cesta)\n"
                "2026-11-11T23:09:56+00:00,1,10,10,10,10\n2026-12-14T13:17:00+00:00,1,9,8,8,8\n2027-02-09T10:00:00+00:00,1,9.5,7,7,7.5\n")
    open(os.path.join(d, "operaciones.csv"), "w").write("fecha_utc,agente,moneda,tipo,precio_eur,importe_eur,motivo,coste_eur\n")
    json.dump({"veredictos": veredictos}, open(os.path.join(d, "director_estado.json"), "w"))
    with open(os.path.join(raiz, "datos_bitvavo", "historial_v2.csv"), "w") as f:
        f.write("fecha_utc,precio_eur,Compra semanal,Todo de golpe al inicio\n2027-02-09T06:00:00+00:00,1,88,85\n")
    open(os.path.join(raiz, "datos_sala", "resumen.md"), "w").write("# Sala\n\nlinea\n")
    return raiz


class TestInformeFinal(unittest.TestCase):
    def test_sin_pasa_se_aplica_la_parada(self):
        raiz = montar({"A": {"veredicto": "NO PASA", "fecha": "2026-12-03T22:18:44Z", "efecto_senal": -1, "percentil": 0.7}})
        t = inf.generar(raiz, datetime(2027, 2, 9, 11, tzinfo=timezone.utc))
        self.assertIn("SE APLICA LA PARADA", t)
        self.assertIn("apagado por riesgo", t)                     # B: apagado sin veredicto
        self.assertIn("16,50 €", t)                                 # fondo 9,5 + 7
        self.assertIn("88,00 €", t)                                 # compra semanal
        # oficina llevada a 90 €: 90 × 16,5 / 17 = 87,35
        self.assertIn("87,35 €", t)
        shutil.rmtree(raiz)

    def test_con_un_pasa_no_se_aplica(self):
        raiz = montar({"A": {"veredicto": "PASA", "fecha": "2027-01-20T10:00:00Z", "efecto_senal": 0.4, "percentil": 0.997}})
        t = inf.generar(raiz, datetime(2027, 2, 9, 11, tzinfo=timezone.utc))
        self.assertNotIn("SE APLICA LA PARADA", t)
        self.assertIn("1 agente(s) con PASA: A", t)
        shutil.rmtree(raiz)


if __name__ == "__main__":
    unittest.main()
