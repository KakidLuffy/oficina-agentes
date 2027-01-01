"""Regresiones sin red: cada supervisor escribe en sus propias rutas por defecto."""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from oficina_v2 import watch


class WatchPaths(unittest.TestCase):
    def command(self, *args):
        with patch.object(sys, "argv", ["watch", "--once", *args]), patch.object(watch.subprocess, "run") as run:
            watch.main()
            run.assert_called_once()
            return run.call_args.args[0]

    def value(self, command, option):
        return command[command.index(option) + 1]

    def test_default_paths_are_separated(self):
        kraken = self.command()
        bitvavo = self.command("--exchange", "bitvavo")
        for exchange, cmd in (("kraken", kraken), ("bitvavo", bitvavo)):
            self.assertEqual(self.value(cmd, "--exchange"), exchange)
            self.assertEqual(self.value(cmd, "--mode"), "shadow")
            self.assertEqual(self.value(cmd, "--dashboard"), str(watch.HOME / f"panel-{exchange}.html"))
            self.assertEqual(self.value(cmd, "--alerts"), str(watch.HOME / f"alerts-{exchange}.json"))
        self.assertNotEqual(self.value(kraken, "--dashboard"), self.value(bitvavo, "--dashboard"))
        self.assertNotEqual(self.value(kraken, "--alerts"), self.value(bitvavo, "--alerts"))

    def test_explicit_paths_are_preserved_and_resolved(self):
        with tempfile.TemporaryDirectory() as td:
            for exchange in ("kraken", "bitvavo"):
                dashboard = Path(td) / exchange / "custom.html"
                alerts = Path(td) / exchange / "custom.json"
                cmd = self.command("--exchange", exchange, "--dashboard", str(dashboard), "--alerts", str(alerts))
                self.assertEqual(self.value(cmd, "--dashboard"), str(dashboard.resolve()))
                self.assertEqual(self.value(cmd, "--alerts"), str(alerts.resolve()))

    def test_shared_stop_and_independent_overrides(self):
        cmd = self.command("--exchange", "bitvavo", "--dashboard", "custom.html")
        self.assertEqual(self.value(cmd, "--dashboard"), str(Path("custom.html").resolve()))
        self.assertEqual(self.value(cmd, "--alerts"), str(watch.HOME / "alerts-bitvavo.json"))
        self.assertEqual(self.value(cmd, "--stop-file"), str(watch.HOME / "STOP"))
        cmd = self.command("--exchange", "kraken", "--stop-file", "custom-stop")
        self.assertEqual(self.value(cmd, "--stop-file"), str(Path("custom-stop").resolve()))
