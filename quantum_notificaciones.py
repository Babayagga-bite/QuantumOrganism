#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Quantum Organism — Notificaciones de escritorio (estilo Electra)
================================================================

Envía notificaciones al escritorio de Cinnamon mediante notify-send
(org.freedesktop.Notifications), igual que hace Electra con su daily brief,
cuando el agente logra una mejora real del sistema:

  - Mejora del SO aplicada (gobernador CPU, EPP, GPU...).
  - Experimento CPU/GPU aceptado por la mejora abierta.
  - Regla antimalware aprendida y validada.
  - Plugin de política autoconstruido.
  - Meta propia cumplida.

Incluye anti-spam: cooldown por clave (categoría+objetivo) y máximo de
notificaciones por hora. Persiste historial en
~/.quantum_organism_agent/notificaciones.json.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import time
from pathlib import Path

BASE_DIR = Path.home() / ".quantum_organism_agent"
RUTA_DEFECTO = BASE_DIR / "notificaciones.json"
APP_NAME = "Quantum Organism"


class Notificador:
    """Notificaciones de escritorio con cooldown y límite por hora."""

    def __init__(self, ruta=None, cooldown_s: float = 180.0,
                 max_por_hora: int = 24) -> None:
        self.ruta = Path(ruta) if ruta else RUTA_DEFECTO
        self.cooldown_s = cooldown_s
        self.max_por_hora = max_por_hora
        self.enviadas = 0
        self.fallidas = 0
        self._ultimas: dict = {}       # clave -> ts del último envío
        self.historial: list = []
        self._marcas: list = []
        self._cargar()

    def _cargar(self) -> None:
        try:
            with open(self.ruta, "r", encoding="utf-8") as fh:
                d = json.load(fh)
            self.enviadas = int(d.get("enviadas", 0))
            self.fallidas = int(d.get("fallidas", 0))
            self.historial = list(d.get("historial", []))[-30:]
            self._ultimas = dict(d.get("ultimas", {}) or {})
        except Exception:
            pass

    def guardar(self) -> None:
        try:
            self.ruta.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.ruta.with_suffix(".tmp")
            with open(tmp, "w", encoding="utf-8") as fh:
                json.dump({
                    "enviadas": self.enviadas, "fallidas": self.fallidas,
                    "historial": self.historial[-30:],
                    "ultimas": self._ultimas,
                    "guardado": round(time.time(), 2),
                }, fh, ensure_ascii=False, indent=1)
            tmp.replace(self.ruta)
        except Exception:
            pass

    def _puede(self, clave: str, ahora: float, cooldown: float | None) -> bool:
        cd = self.cooldown_s if cooldown is None else float(cooldown)
        ult = self._ultimas.get(clave)
        if ult is not None and (ahora - float(ult)) < cd:
            return False
        self._marcas = [t for t in self._marcas if ahora - t < 3600.0]
        return len(self._marcas) < self.max_por_hora

    def notificar(self, titulo: str, cuerpo: str, categoria: str = "mejora",
                  icono: str = "dialog-information", clave: str | None = None,
                  cooldown: float | None = None) -> bool:
        """Envía una notificación de escritorio (si pasa cooldown/límite)."""
        ahora = time.time()
        clave = clave or f"{categoria}:{titulo}"
        if not self._puede(clave, ahora, cooldown):
            return False
        ok = False
        try:
            exe = shutil.which("notify-send")
            if exe:
                env = os.environ.copy()
                env.setdefault("DISPLAY", ":0")
                res = subprocess.run(
                    [exe, "--app-name", APP_NAME, "--icon", icono,
                     "--urgency", "normal", "--expire-time", "7000",
                     titulo, cuerpo],
                    capture_output=True, text=True, timeout=5, env=env)
                ok = res.returncode == 0
        except Exception:
            ok = False
        if ok:
            self.enviadas += 1
            self._ultimas[clave] = ahora
            self._marcas.append(ahora)
        else:
            self.fallidas += 1
        self.historial.append({
            "ts": round(ahora, 2), "titulo": titulo, "cuerpo": cuerpo,
            "categoria": categoria, "ok": ok,
        })
        self.historial = self.historial[-30:]
        self.guardar()
        return ok

    def estado(self) -> dict:
        return {
            "enviadas": self.enviadas,
            "fallidas": self.fallidas,
            "ultima": self.historial[-1] if self.historial else None,
            "ultimas": self.historial[-6:],
        }


if __name__ == "__main__":
    n = Notificador(ruta="/tmp/opencode/notif_demo.json", cooldown_s=0)
    print("ok:", n.notificar("Quantum Organism", "Prueba del notificador",
                             categoria="prueba", icono="dialog-information"))
    print(json.dumps(n.estado(), indent=2, ensure_ascii=False))
