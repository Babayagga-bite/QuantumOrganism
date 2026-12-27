#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Quantum Organism — Metacognición simulada (modelo del yo predictivo)
====================================================================

NO es conciencia real: es un modelo del yo que **predice su propio estado**
y mide el error de predicción (metacognición computacional).

Cada ventana (~6 s):
  1. Predice el siguiente estado (nivel, plenitud, fitness, células) con un
     modelo de tendencia amortiguada sobre sus últimas observaciones reales.
  2. Al llegar la ventana siguiente compara predicción vs realidad:
     error por variable + error agregado (0..1) y acierto (error < 0.08).
  3. Guarda memoria de las últimas comparaciones y su error medio.

Persiste en ~/.quantum_organism_agent/metacognicion.json.
"""

from __future__ import annotations

import json
import time
from pathlib import Path

BASE_DIR = Path.home() / ".quantum_organism_agent"
RUTA_DEFECTO = BASE_DIR / "metacognicion.json"

PESOS_ERROR = {"nivel": 0.35, "plenitud": 0.30, "fitness": 0.25, "celulas": 0.10}


class Metacognicion:
    """Modelo del yo predictivo con error de predicción (simulado)."""

    def __init__(self, ruta=None, ventana_s: float = 6.0) -> None:
        self.ruta = Path(ruta) if ruta else RUTA_DEFECTO
        self.ventana_s = ventana_s
        self.prediccion = None        # {"ts": float, "valores": {...}}
        self.error_medio = 0.0
        self.n = 0
        self.ultimas: list = []
        self._ultimo_error = None
        self._ultimo_acierto = None
        self._ultima_pred = None
        self._ultimo_real = None
        self._cargar()

    # ── persistencia ───────────────────────────────────────────────
    def _cargar(self) -> None:
        try:
            with open(self.ruta, "r", encoding="utf-8") as fh:
                d = json.load(fh)
            self.error_medio = float(d.get("error_medio", 0.0))
            self.n = int(d.get("n", 0))
            self.ultimas = list(d.get("ultimas", []))[-10:]
            self._ultima_pred = d.get("ultima_prediccion")
            self._ultimo_real = d.get("ultimo_real")
            self._ultimo_error = d.get("ultimo_error")
            self._ultimo_acierto = d.get("ultimo_acierto")
        except Exception:
            pass

    def guardar(self) -> None:
        try:
            self.ruta.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.ruta.with_suffix(".tmp")
            with open(tmp, "w", encoding="utf-8") as fh:
                json.dump({
                    "error_medio": round(self.error_medio, 4),
                    "n": self.n,
                    "ultimas": self.ultimas[-10:],
                    "ultima_prediccion": self._ultima_pred,
                    "ultimo_real": self._ultimo_real,
                    "ultimo_error": self._ultimo_error,
                    "ultimo_acierto": self._ultimo_acierto,
                    "guardado": round(time.time(), 2),
                }, fh, ensure_ascii=False, indent=1)
            tmp.replace(self.ruta)
        except Exception:
            pass

    # ── observables del yo ─────────────────────────────────────────
    @staticmethod
    def _observables(metricas_org: dict, conciencia) -> dict:
        return {
            "nivel": round(float(conciencia.estado.nivel), 4),
            "plenitud": round(float(getattr(conciencia, "plenitud", 0.0)), 4),
            "fitness": round(float(metricas_org.get("fitness", 0.0)), 4),
            "celulas": round(float(metricas_org.get("celulas", 0)), 2),
        }

    def _predecir(self, actual: dict) -> dict:
        """Tendencia amortiguada a partir de los últimos 'reales'."""
        if not self.ultimas:
            return dict(actual)
        reales = [x["real"] for x in self.ultimas[-3:]]
        pred = {}
        for k, v in actual.items():
            if len(reales) >= 2:
                delta = (reales[-1][k] - reales[0][k]) / max(1, len(reales) - 1)
                p = reales[-1][k] + delta * 0.5
            else:
                p = v
            if k in ("nivel", "plenitud", "fitness"):
                p = max(0.0, min(1.0, p))
                pred[k] = round(p, 4)
            else:
                pred[k] = round(max(0.0, p), 2)
        return pred

    # ── ciclo predictivo ───────────────────────────────────────────
    def paso(self, metricas_org: dict, conciencia) -> dict:
        """Un paso: cierra ventana (compara y aprende) y lanza la siguiente."""
        ahora = time.time()
        actual = self._observables(metricas_org, conciencia)
        if (self.prediccion is not None
                and ahora - self.prediccion["ts"] >= self.ventana_s):
            pred = self.prediccion["valores"]
            errores = {}
            for k in actual:
                if k == "celulas":
                    errores[k] = round(min(1.0, abs(pred[k] - actual[k]) / 20.0) * 20.0, 2)
                else:
                    errores[k] = round(min(1.0, abs(pred[k] - actual[k])), 4)
            err_agregado = 0.0
            for k, w in PESOS_ERROR.items():
                if k == "celulas":
                    err_agregado += w * min(1.0, errores[k] / 20.0)
                else:
                    err_agregado += w * errores[k]
            err_agregado = round(err_agregado, 4)
            acierto = err_agregado < 0.08
            self.n += 1
            self.error_medio += 0.15 * (err_agregado - self.error_medio)
            self._ultimo_error = err_agregado
            self._ultimo_acierto = acierto
            self._ultima_pred = pred
            self._ultimo_real = actual
            self.ultimas.append({
                "ts": round(ahora, 2), "prediccion": pred, "real": actual,
                "errores": errores, "error": err_agregado, "acierto": acierto,
            })
            self.ultimas = self.ultimas[-10:]
            self.prediccion = None
            self.guardar()
        if self.prediccion is None:
            self.prediccion = {"ts": ahora, "valores": self._predecir(actual)}
        return actual

    def resumen(self) -> dict:
        return {
            "simulacion": True,
            "error_medio": round(self.error_medio, 4),
            "n": self.n,
            "ultimo_error": self._ultimo_error,
            "ultimo_acierto": self._ultimo_acierto,
            "prediccion": self.prediccion["valores"] if self.prediccion else None,
            "ultima_prediccion": self._ultima_pred,
            "ultimo_real": self._ultimo_real,
            "ultimas": self.ultimas[-3:],
        }


if __name__ == "__main__":
    import sys
    import types
    # demo sintética
    meta = Metacognicion(ruta="/tmp/opencode/meta_demo.json", ventana_s=0.05)
    for i in range(8):
        m = {"fitness": 0.4 + 0.02 * i, "celulas": 10 + i}
        c = types.SimpleNamespace(estado=types.SimpleNamespace(nivel=0.9 + 0.01 * i),
                                  plenitud=0.5 + 0.01 * i)
        meta.paso(m, c)
        time.sleep(0.06)
    print(json.dumps(meta.resumen(), indent=2, ensure_ascii=False))
