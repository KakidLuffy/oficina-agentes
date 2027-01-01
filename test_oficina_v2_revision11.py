"""Regresiones de la revisión cruzada de la PR #11 (sin red)."""
import tempfile
import unittest
from datetime import datetime, timezone
from decimal import Decimal as D
from pathlib import Path
from unittest.mock import patch

from oficina_v2.hypotheses import register
from oficina_v2.market import Candle
from oficina_v2.public_context import xml
from oficina_v2.research import circular_controls, research

AHORA = datetime(2027, 1, 1, tzinfo=timezone.utc)


class TestPlacebo(unittest.TestCase):
    def test_si_el_tramo_acaba_con_posicion_quedan_pocos_controles_y_se_declara(self):
        """Solo valen los cortes justo tras una salida: con 3 entradas quedan 2 controles y p nunca baja de 1/3."""
        cero, dentro = [D(0)] * 20, [D(".25")] * 20
        acaba_dentro = (cero + dentro) * 3
        self.assertEqual(len(list(circular_controls(acaba_dentro, 500, 1))), 2)
        self.assertGreater(len(list(circular_controls(acaba_dentro + cero, 500, 1))), 50)
        velas = [Candle(i * 3600, D(100 + i % 7), D(100 + i % 7)) for i in range(321)]   # 200 tras calentar; 80 reservadas
        pesos = [D(0)] * 120 + (cero + dentro) * 2
        with patch("oficina_v2.research.fixed_signals", return_value=pesos):
            r = research(velas, trials=500)
        self.assertEqual(r["trials"], 1)
        self.assertEqual(r["placebo_min_p"], 0.5)

    def test_sin_controles_el_p_minimo_es_1(self):
        velas = [Candle(i * 3600, D(100), D(100)) for i in range(300)]
        with patch("oficina_v2.research.fixed_signals", return_value=[D(0)] * 178 + [D(".25")]):
            r = research(velas, trials=10)
        self.assertEqual((r["trials"], r["placebo_percentile"], r["placebo_min_p"]), (0, 0.0, 1.0))


class TestContexto(unittest.TestCase):
    def test_dtd_en_utf16_tambien_se_rechaza(self):
        malo = '<?xml version="1.0" encoding="UTF-16"?><!DOCTYPE r [<!ENTITY a "x">]><r>&a;</r>'
        for cod in ("utf-16", "utf-16-le", "utf-16-be"):
            with self.assertRaises(ValueError):
                xml(malo.encode(cod))

    def test_utf8_normal_se_lee(self):
        self.assertEqual(xml("<r>año</r>".encode()).text, "año")


class TestHipotesis(unittest.TestCase):
    def ficha(self, **k):
        return {"id": "nueva", "question": "q", "rules": "r", "metrics": "m", "benchmark": "cash", "data_source": "pública",
                "holdout_start": "2027-03-01T00:00:00Z", "holdout_end": "2027-04-01T00:00:00Z", "approved_by": "Ismael",
                "short_term_technical": False, **k}

    def test_la_descartada_no_vuelve_cambiando_mayusculas_espacios_o_separadores(self):
        with tempfile.TemporaryDirectory() as td:
            for i in ("Regime-Consensus-V1", " regime-consensus-v1 ", "regime_consensus_v1"):
                with self.assertRaisesRegex(ValueError, "descartada"):
                    register(Path(td) / "h.db", self.ficha(id=i), AHORA)

    def test_identificador_repetido_da_un_error_claro(self):
        with tempfile.TemporaryDirectory() as td:
            register(Path(td) / "h.db", self.ficha(), AHORA)
            with self.assertRaisesRegex(ValueError, "ya registrad"):
                register(Path(td) / "h.db", self.ficha(id="Nueva", holdout_start="2027-05-01T00:00:00Z",
                                                       holdout_end="2027-06-01T00:00:00Z"), AHORA)


if __name__ == "__main__":
    unittest.main()
