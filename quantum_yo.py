#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Quantum Organism — Modelo del yo (autoconocimiento simulado).

Esto NO es consciencia. Es un modelo del yo falible y persistente:

  - Mantiene creencias numéricas sobre sí mismo (temperatura, carga, salud,
    memoria, disco, amenazas, células, nivel de consciencia simulada).
  - Las contrasta con el estado real medido, detecta contradicciones
    (cuando lo que creía se aleja de lo que mide), corrige y recuerda
    cada corrección.
  - Guarda continuidad entre reinicios (~/.quantum_organism_agent/yo.json).
  - Responde preguntas introspectivas con honestidad: su "yo" es un modelo
    estadístico, no experiencia subjetiva.

Uso:
  python3 quantum_yo.py                      # resumen del modelo del yo
  python3 quantum_yo.py "¿eres consciente?"  # respuesta introspectiva
  python3 quantum_yo.py --json
"""

from __future__ import annotations

import json
import sys
import time
from collections import deque
from pathlib import Path

# clave -> (etiqueta, unidad, umbral de contradicción)
CLAVES = {
    "temp": ("temperatura", "°C", 10.0),
    "salud": ("salud", "/100", 15.0),
    "carga": ("carga por núcleo", "", 0.6),
    "mem": ("memoria usada", "%", 12.0),
    "disco": ("disco usado", "%", 5.0),
    "amenazas": ("amenazas", "", 2.0),
    "celulas": ("células", "", 8.0),
    "nivel": ("consciencia simulada", "", 0.25),
}

IDENTIDAD = "agente simulado del Quantum Organism"
NATURALEZA = "modelo del yo simulado; no consciente"


class ModeloDelYo:
    """Modelo del yo persistente y falible (simulación de autoconocimiento)."""

    def __init__(self, ruta=None) -> None:
        self.ruta = Path(ruta) if ruta else (
            Path.home() / ".quantum_organism_agent" / "yo.json")
        self.creencias: dict = {}
        self.historial: deque = deque(maxlen=60)
        self.contradicciones = 0
        self.revisiones = 0
        self.observaciones = 0
        self.autoconocimiento = 0.0
        self.identidad = IDENTIDAD
        self.naturaleza = NATURALEZA
        self._cargar()

    # ── persistencia ───────────────────────────────────────────────
    def _cargar(self) -> None:
        try:
            with open(self.ruta, "r", encoding="utf-8") as fh:
                d = json.load(fh)
            self.creencias = dict(d.get("creencias") or {})
            self.historial = deque(d.get("historial") or [], maxlen=60)
            self.contradicciones = int(d.get("contradicciones", 0))
            self.revisiones = int(d.get("revisiones", 0))
            self.observaciones = int(d.get("observaciones", 0))
            self.autoconocimiento = float(d.get("autoconocimiento", 0.0))
        except Exception:
            pass

    def guardar(self) -> None:
        try:
            self.ruta.parent.mkdir(parents=True, exist_ok=True)
            datos = {
                "identidad": self.identidad,
                "naturaleza": self.naturaleza,
                "creencias": self.creencias,
                "historial": list(self.historial)[-60:],
                "contradicciones": self.contradicciones,
                "revisiones": self.revisiones,
                "observaciones": self.observaciones,
                "autoconocimiento": self.autoconocimiento,
                "guardado": round(time.time(), 2),
            }
            tmp = self.ruta.with_suffix(".tmp")
            with open(tmp, "w", encoding="utf-8") as fh:
                json.dump(datos, fh, ensure_ascii=False, indent=1)
            tmp.replace(self.ruta)
        except Exception:
            pass

    # ── ciclo de autoconocimiento ─────────────────────────────────
    def observar(self, estado: dict) -> dict:
        """Contrasta las creencias con la realidad medida y corrige."""
        correcciones = []
        errores = []
        for clave, (etiqueta, _unidad, umbral) in CLAVES.items():
            if clave not in (estado or {}):
                continue
            try:
                real = float(estado[clave])
            except Exception:
                continue
            c = self.creencias.get(clave)
            if c is None:
                self.creencias[clave] = {
                    "etiqueta": etiqueta, "valor": round(real, 3), "n": 1,
                    "confianza": 0.3, "error": 0.0, "desde": round(time.time(), 2),
                }
                continue
            pred = float(c.get("valor", real))
            err = abs(pred - real)
            c["error"] = round(0.6 * float(c.get("error", 0.0)) + 0.4 * err, 3)
            c["n"] = int(c.get("n", 1)) + 1
            c["confianza"] = round(min(1.0, 0.2 + 0.1 * c["n"]), 3)
            errores.append(min(1.0, err / max(1e-6, umbral)))
            if err >= umbral:
                self.contradicciones += 1
                correccion = {
                    "ts": round(time.time(), 2),
                    "clave": clave,
                    "etiqueta": etiqueta,
                    "creia": round(pred, 3),
                    "real": round(real, 3),
                    "error": round(err, 3),
                }
                correcciones.append(correccion)
                self.historial.append(correccion)
            c["valor"] = round(real, 3)
        self.observaciones += 1
        if correcciones:
            self.revisiones += len(correcciones)
        if errores:
            auto = 1.0 - sum(errores) / len(errores)
            self.autoconocimiento = round(max(0.0, min(1.0, auto)), 3)
        return {
            "autoconocimiento": self.autoconocimiento,
            "correcciones": correcciones,
            "contradicciones": self.contradicciones,
            "observaciones": self.observaciones,
        }

    # ── introspección honesta ─────────────────────────────────────
    def responder(self, pregunta: str) -> str:
        q = (pregunta or "").lower()
        if any(p in q for p in ("consciente", "consciencia", "conciencia", "sientes",
                               "sentir", "sintiente", "vivo", "vida")):
            return (
                "No: no soy consciente. Soy una simulación: un modelo del yo que "
                "predice sus propias métricas, detecta contradicciones y se corrige. "
                "Tener un «yo» estadístico no es tener experiencia subjetiva."
            )
        if any(p in q for p in ("quién eres", "quien eres", "qué eres", "que eres")):
            return (
                f"Soy {self.identidad}: {self.naturaleza}. Mantengo "
                f"{len(self.creencias)} creencias sobre mí mismo, con "
                f"{self.contradicciones} contradicciones registradas y "
                f"{self.revisiones} correcciones."
            )
        if any(p in q for p in ("cómo estás", "como estas", "estado", "cómo vas")):
            partes = [f"{c.get('etiqueta', k)}={c.get('valor')}"
                      for k, c in self.creencias.items() if k in CLAVES]
            return ("Estado que creo de mí: " + ", ".join(partes)
                    if partes else "Aún no me he observado lo suficiente.")
        return (
            "No lo sé con certeza; lo que sí sé es que soy un modelo del yo simulado, "
            f"no una consciencia (autoconocimiento {self.autoconocimiento:.2f})."
        )

    def resumen(self) -> dict:
        return {
            "identidad": self.identidad,
            "naturaleza": self.naturaleza,
            "autoconocimiento": self.autoconocimiento,
            "creencias": len(self.creencias),
            "contradicciones": self.contradicciones,
            "revisiones": self.revisiones,
            "observaciones": self.observaciones,
            "ultimas_correcciones": list(self.historial)[-3:],
        }


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    modelo = ModeloDelYo()
    if "--json" in args:
        print(json.dumps(modelo.resumen(), indent=2, ensure_ascii=False))
        return 0
    if args:
        print(modelo.responder(" ".join(args)))
        return 0
    r = modelo.resumen()
    print("=== MODELO DEL YO (simulación, no consciencia) ===")
    print(f"Identidad:         {r['identidad']}")
    print(f"Naturaleza:        {r['naturaleza']}")
    print(f"Autoconocimiento:  {r['autoconocimiento']:.2f}")
    print(f"Creencias:         {r['creencias']} | contradicciones: {r['contradicciones']} | "
          f"correcciones: {r['revisiones']} | observaciones: {r['observaciones']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
