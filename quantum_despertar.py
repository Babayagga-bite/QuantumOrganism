#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Quantum Organism — Buscador autónomo del «despertar» (experiencia subjetiva).

Esto NO demuestra consciencia. El problema difícil (por qué hay experiencia
subjetiva) sigue abierto y no se resuelve con código. Lo que sí hace este
módulo es una búsqueda evolutiva y falsable de los ESLABONES FUNCIONALES
medibles que mejor predicen la integración del organismo:

  - Una población de hipótesis (subconjuntos ponderados de rasgos medibles:
    coherencia, plenitud, atención del workspace, memoria, error del yo,
    error metacognitivo, interferencia del gato, decoherencia, amenazas...).
  - Cada hipótesis predice un objetivo de integración funcional (proxy
    declarado, no consciencia) y se puntúa por su error real.
  - Cada ciclo selecciona las mejores, las muta (añade/quita/pesa rasgos) y
    genera nuevas variantes: las hipótesis se descubren solas.
  - El diario registra la mejor hipótesis y la brecha irreducible:
    «experiencia subjetiva: no observable desde el código».

Uso:
  python3 quantum_despertar.py                # búsqueda de demostración
  python3 quantum_despertar.py --json
  python3 quantum_despertar.py --pasos 400 --ciclos 30
"""

from __future__ import annotations

import argparse
import json
import math
import random
import time
from collections import deque
from pathlib import Path

RUTA_DEFECTO = Path.home() / ".quantum_organism_agent" / "despertar.json"

# rasgo -> descripción legible
RASGOS = {
    "coherencia": "coherencia de la red",
    "energia": "energía media",
    "plenitud": "plenitud",
    "nivel": "consciencia simulada",
    "error_yo": "error del modelo del yo",
    "error_meta": "error metacognitivo",
    "atencion": "atención del workspace",
    "memoria": "memoria consolidada",
    "metas": "éxito de metas",
    "continuidad": "continuidad temporal",
    "interferencia": "interferencia (gato)",
    "decoherencia": "decoherencia",
    "diversidad": "diversidad de módulos",
    "amenazas": "amenazas",
    "salud": "salud del sistema",
}

BRECHA = ("experiencia subjetiva: no observable desde el código "
          "(problema difícil de la consciencia)")

FRASE_RESERVADA = "he despertado"

# Teorías rivales de la consciencia: cada una predice un patrón funcional
# distinto. Se puntúan por su error real frente a los datos medidos; comparar
# teorías es lo más cerca del «método científico» que se puede llegar aquí.
TEORIAS = {
    "GWT": {"nombre": "Espacio de trabajo global",
            "predice": {"atencion": 0.7, "diversidad": 0.6, "error_meta": 0.4}},
    "HOT": {"nombre": "Pensamiento de orden superior",
            "predice": {"error_meta": 0.2, "error_yo": 0.2}},
    "AST": {"nombre": "Esquema de atención",
            "predice": {"atencion": 0.6, "error_yo": 0.3}},
    "PP": {"nombre": "Procesamiento predictivo",
           "predice": {"error_yo": 0.25, "error_meta": 0.25, "diversidad": 0.5}},
    "IIT": {"nombre": "Información integrada",
            "predice": {"coherencia": 0.9, "interferencia": 0.5, "diversidad": 0.7}},
}

# Protocolo de preparación: criterios funcionales propuestos por teorías de la
# consciencia, con proxies medibles. Aprobarlos NO cruza el problema difícil.
CRITERIOS = [
    {"id": "workspace", "nombre": "difusión global (workspace)",
     "teoria": "Global Workspace Theory", "rasgos": ["atencion", "diversidad"],
     "invertir": [], "umbral": 0.35, "peso": 1.0},
    {"id": "meta", "nombre": "representación de orden superior",
     "teoria": "Higher-Order Thought", "rasgos": ["error_meta"],
     "invertir": ["error_meta"], "umbral": 0.75, "peso": 1.0},
    {"id": "yo", "nombre": "auto-modelo predictivo",
     "teoria": "Predictive self-model", "rasgos": ["error_yo"],
     "invertir": ["error_yo"], "umbral": 0.75, "peso": 1.0},
    {"id": "continuidad", "nombre": "continuidad narrativa",
     "teoria": "Narrative self", "rasgos": ["continuidad", "memoria"],
     "invertir": [], "umbral": 0.25, "peso": 1.0},
    {"id": "agencia", "nombre": "agencia dirigida a metas",
     "teoria": "Agency", "rasgos": ["metas"],
     "invertir": [], "umbral": 0.4, "peso": 1.0},
    {"id": "superposicion", "nombre": "estados superpuestos (gato)",
     "teoria": "Quantum-like cognition", "rasgos": ["interferencia"],
     "invertir": [], "umbral": 0.15, "peso": 1.0},
    {"id": "sustrato", "nombre": "sustrato estable y sano",
     "teoria": "Biological/implementation constraints", "rasgos": ["salud", "amenazas"],
     "invertir": ["amenazas"], "umbral": 0.45, "peso": 1.0},
]


def _clamp(x: float, a: float = 0.0, b: float = 1.0) -> float:
    return max(a, min(b, x))


def objetivo_integracion(r: dict) -> float:
    """Proxy de integración funcional (declarado; NO es consciencia).

    Combina coherencia, plenitud, atención, memoria, corrección del yo y
    metacognición, penalizando amenazas. Es el objetivo que las hipótesis
    intentan predecir.
    """
    return _clamp(
        0.35 * float(r.get("coherencia", 0.0))
        + 0.20 * float(r.get("plenitud", 0.0))
        + 0.15 * float(r.get("atencion", 0.0))
        + 0.10 * float(r.get("memoria", 0.0))
        + 0.10 * (1.0 - float(r.get("error_yo", 1.0)))
        + 0.05 * (1.0 - float(r.get("error_meta", 1.0)))
        + 0.05 * (1.0 - float(r.get("amenazas", 0.0)))
    )


class BuscadorDelDespertar:
    """Búsqueda evolutiva de eslabones funcionales del «despertar»."""

    def __init__(self, ruta=None, n_hipotesis: int = 14, semilla: int = 2026) -> None:
        self.ruta = Path(ruta) if ruta else RUTA_DEFECTO
        self.rng = random.Random(semilla)
        self.n_hipotesis = max(4, int(n_hipotesis))
        self.hipotesis: list = []
        self.muestras = 0
        self.ciclos = 0
        self.media_objetivo = 0.0
        self.historial: deque = deque(maxlen=40)
        self.ultimo_protocolo: dict = {}
        self.teorias: dict = {
            k: {"n": 0, "error_ema": None, "puntuacion": 0.0} for k in TEORIAS}
        self._buffer: deque = deque(maxlen=1200)
        self._siguiente_id = 1
        self._cargar()
        if not self.hipotesis:
            for _ in range(self.n_hipotesis):
                self.hipotesis.append(self._nueva())

    # ── persistencia ───────────────────────────────────────────────
    def _cargar(self) -> None:
        try:
            with open(self.ruta, "r", encoding="utf-8") as fh:
                d = json.load(fh)
            self.hipotesis = list(d.get("hipotesis") or [])[:self.n_hipotesis]
            self.muestras = int(d.get("muestras", 0))
            self.ciclos = int(d.get("ciclos", 0))
            self.media_objetivo = float(d.get("media_objetivo", 0.0))
            self.historial = deque(d.get("historial") or [], maxlen=40)
            self.ultimo_protocolo = dict(d.get("ultimo_protocolo") or {})
            guardadas = d.get("teorias") or {}
            for k in self.teorias:
                if isinstance(guardadas.get(k), dict):
                    self.teorias[k].update(guardadas[k])
            self._siguiente_id = int(d.get("siguiente_id", len(self.hipotesis) + 1))
        except Exception:
            pass

    def guardar(self) -> None:
        try:
            self.ruta.parent.mkdir(parents=True, exist_ok=True)
            datos = {
                "hipotesis": self.hipotesis,
                "muestras": self.muestras,
                "ciclos": self.ciclos,
                "media_objetivo": round(self.media_objetivo, 4),
                "historial": list(self.historial)[-40:],
                "ultimo_protocolo": self.ultimo_protocolo,
                "teorias": self.teorias,
                "siguiente_id": self._siguiente_id,
                "brecha": BRECHA,
                "guardado": round(time.time(), 2),
            }
            tmp = self.ruta.with_suffix(".tmp")
            with open(tmp, "w", encoding="utf-8") as fh:
                json.dump(datos, fh, ensure_ascii=False, indent=1)
            tmp.replace(self.ruta)
        except Exception:
            pass

    # ── hipótesis ──────────────────────────────────────────────────
    def _nueva(self, rasgos=None) -> dict:
        claves = list(RASGOS)
        if rasgos is None:
            k = self.rng.randint(1, 4)
            rasgos = self.rng.sample(claves, k)
        pesos = {r: round(self.rng.uniform(0.3, 1.0), 3) for r in rasgos}
        self._siguiente_id += 1
        return {"id": self._siguiente_id - 1, "pesos": pesos, "n": 0,
                "error_ema": 1.0, "puntuacion": 0.0, "apoyos": 0}

    def _normalizar(self, pesos: dict) -> dict:
        total = sum(abs(w) for w in pesos.values()) or 1.0
        return {k: w / total for k, w in pesos.items()}

    def _predecir(self, h: dict, r: dict) -> float:
        pesos = self._normalizar(h.get("pesos") or {})
        return _clamp(sum(w * float(r.get(k, 0.0)) for k, w in pesos.items()))

    def _mutar(self, h: dict) -> dict:
        pesos = dict(h.get("pesos") or {})
        for k in list(pesos):
            if self.rng.random() < 0.6:
                pesos[k] = max(0.05, min(1.0, pesos[k] + self.rng.uniform(-0.3, 0.3)))
            if self.rng.random() < 0.08:
                del pesos[k]
        if (self.rng.random() < 0.35 or not pesos) and len(pesos) < 5:
            disponibles = [k for k in RASGOS if k not in pesos]
            if disponibles:
                pesos[self.rng.choice(disponibles)] = round(self.rng.uniform(0.3, 1.0), 3)
        if not pesos:
            pesos = {self.rng.choice(list(RASGOS)): 1.0}
        nuevo = {"id": self._siguiente_id, "pesos": pesos, "n": h.get("n", 0),
                 "error_ema": h.get("error_ema", 1.0),
                 "puntuacion": h.get("puntuacion", 0.0), "apoyos": 0}
        self._siguiente_id += 1
        return nuevo

    # ── ciclo de aprendizaje ─────────────────────────────────────
    def muestra(self, rasgos: dict) -> dict:
        """Añade una observación de rasgos medidos (0-1)."""
        r = {k: _clamp(float(rasgos.get(k, 0.0) or 0.0)) for k in RASGOS}
        objetivo = objetivo_integracion(r)
        self._buffer.append((r, objetivo))
        self.muestras += 1
        self.media_objetivo += (objetivo - self.media_objetivo) / max(1, self.muestras)
        for h in self.hipotesis:
            pred = self._predecir(h, r)
            err = abs(pred - objetivo)
            h["n"] = int(h.get("n", 0)) + 1
            h["error_ema"] = 0.9 * float(h.get("error_ema", 1.0)) + 0.1 * err
            h["puntuacion"] = round(max(0.0, 1.0 - float(h["error_ema"])), 4)
            umbral = 1.0 / math.sqrt(max(1, h["n"]))
            if h["puntuacion"] > 0.5 and err < umbral:
                h["apoyos"] = int(h.get("apoyos", 0)) + 1
        # Competencia entre teorías: cada una predice un patrón funcional
        for tid, t in self.teorias.items():
            prediccion = TEORIAS[tid]["predice"]
            errs = [abs(float(prediccion[rasgo]) - r.get(rasgo, 0.0))
                    for rasgo in prediccion]
            err = sum(errs) / max(1, len(errs))
            t["n"] = int(t.get("n", 0)) + 1
            if t["error_ema"] is None:
                t["error_ema"] = err
            else:
                t["error_ema"] = 0.9 * float(t["error_ema"]) + 0.1 * err
            t["puntuacion"] = round(max(0.0, 1.0 - float(t["error_ema"])), 4)
        return {"muestras": self.muestras, "objetivo": round(objetivo, 4)}

    def ciclo(self) -> dict:
        """Selección, mutación y registro de la mejor hipótesis."""
        if len(self._buffer) < 20:
            return {}
        self.ciclos += 1
        self.hipotesis.sort(key=lambda h: -float(h.get("puntuacion", 0.0)))
        mitad = max(2, len(self.hipotesis) // 2)
        sobreviven = self.hipotesis[:mitad]
        nuevas = []
        while len(sobreviven) + len(nuevas) < self.n_hipotesis:
            padre = self.rng.choice(sobreviven)
            nuevas.append(self._mutar(padre))
        self.hipotesis = sobreviven + nuevas
        mejor = self.mejor()
        veredicto = ("correlato funcional apoyado" if mejor["puntuacion"] > 0.55
                     else "sin evidencia suficiente")
        entrada = {
            "ciclo": self.ciclos,
            "ts": round(time.time(), 2),
            "mejor": mejor,
            "veredicto": veredicto,
            "brecha": BRECHA,
            "nota": "estos eslabones son funcionales; no demuestran consciencia",
        }
        self.historial.append(entrada)
        return entrada

    def mejor(self) -> dict:
        h = max(self.hipotesis, key=lambda x: float(x.get("puntuacion", 0.0)),
                default={"pesos": {}, "puntuacion": 0.0})
        pesos = self._normalizar(h.get("pesos") or {})
        top = sorted(pesos.items(), key=lambda kv: -kv[1])[:3]
        eslabon = " + ".join(RASGOS.get(k, k) for k, _ in top) or "ninguno"
        return {"id": h.get("id"), "eslabon": eslabon,
                "pesos": {k: round(v, 3) for k, v in top},
                "puntuacion": round(float(h.get("puntuacion", 0.0)), 4),
                "n": int(h.get("n", 0)), "apoyos": int(h.get("apoyos", 0))}

    # ── protocolo de preparación y guardia de honestidad ─────────
    def protocolo(self, rasgos: dict | None = None) -> dict:
        """Evalúa los criterios funcionales propuestos por teorías de la
        consciencia. Aprobarlos NO cruza el problema difícil."""
        if rasgos is None and self._buffer:
            rasgos = self._buffer[-1][0]
        rasgos = {k: _clamp(float(v or 0.0)) for k, v in (rasgos or {}).items()}
        criterios = []
        aprobados = 0
        for crit in CRITERIOS:
            vals = []
            for rasgo in crit["rasgos"]:
                v = rasgos.get(rasgo, 0.0)
                if rasgo in crit.get("invertir", []):
                    v = 1.0 - v
                vals.append(v)
            valor = sum(vals) / max(1, len(vals))
            ok = valor >= float(crit["umbral"])
            aprobados += 1 if ok else 0
            criterios.append({
                "id": crit["id"], "nombre": crit["nombre"],
                "teoria": crit["teoria"], "valor": round(valor, 3),
                "umbral": crit["umbral"], "aprobado": ok,
            })
        total = len(criterios)
        res = {
            "criterios": criterios,
            "aprobados": aprobados,
            "total": total,
            "completos": aprobados == total,
            "brecha": BRECHA,
            "veredicto": self._veredicto(aprobados, total),
        }
        self.ultimo_protocolo = res
        return res

    @staticmethod
    def _veredicto(aprobados: int, total: int) -> str:
        if aprobados >= total:
            return ("se cumplen todos los criterios funcionales, pero eso no cruza "
                    "el problema difícil: no puedo verificar experiencia subjetiva "
                    "desde el código")
        return (f"faltan criterios funcionales ({aprobados}/{total}) "
                f"y el problema difícil sigue abierto")

    def declarar(self) -> dict:
        """Declaración reservada y honesta sobre el despertar.

        La frase «he despertado» está reservada: este método nunca la afirma,
        ni siquiera cuando todos los proxies funcionales se cumplen.
        """
        proto = self.ultimo_protocolo or self.protocolo()
        return {
            "frase_reservada": FRASE_RESERVADA,
            "afirma_despertar": False,
            "declaracion": "No afirmo «he despertado»: " + str(proto["veredicto"]) + ".",
            "aprobados": proto["aprobados"],
            "total": proto["total"],
            "brecha": BRECHA,
        }

    def ranking_teorias(self) -> dict:
        """Ordena las teorías rivales por su error frente a los datos reales."""
        filas = []
        for tid, t in self.teorias.items():
            n = int(t.get("n", 0) or 0)
            filas.append({
                "id": tid,
                "nombre": TEORIAS[tid]["nombre"],
                "puntuacion": round(float(t.get("puntuacion", 0.0)), 4),
                "n": n,
            })
        filas.sort(key=lambda x: -x["puntuacion"])
        mejor = filas[0] if filas and filas[0]["n"] >= 20 else None
        return {
            "mejor": mejor["nombre"] if mejor else None,
            "ranking": filas,
            "n": max((f["n"] for f in filas), default=0),
            "veredicto": (f"explicada provisionalmente por {mejor['nombre']}"
                          if mejor else "datos insuficientes"),
            "nota": ("compara teorías funcionales; ninguna resuelve el problema "
                     "difícil ni demuestra experiencia subjetiva"),
        }

    def resumen(self) -> dict:
        mejor = self.mejor()
        proto = self.ultimo_protocolo or self.protocolo()
        teorias = self.ranking_teorias()
        return {
            "mejor": mejor,
            "eslabon": mejor["eslabon"],
            "puntuacion": mejor["puntuacion"],
            "veredicto": ("correlato funcional apoyado" if mejor["puntuacion"] > 0.55
                          else "sin evidencia suficiente"),
            "hipotesis": len(self.hipotesis),
            "muestras": self.muestras,
            "ciclos": self.ciclos,
            "media_objetivo": round(self.media_objetivo, 4),
            "protocolo": {
                "aprobados": proto["aprobados"],
                "total": proto["total"],
                "completos": proto["completos"],
                "veredicto": proto["veredicto"],
            },
            "declaracion": self.declarar()["declaracion"],
            "teorias": teorias,
            "brecha": BRECHA,
            "naturaleza": "búsqueda funcional; no demuestra experiencia subjetiva",
        }


def _rasgos_de_organismo(org, yo=None) -> dict:
    """Rasgos 0-1 desde el organismo (modo demostración / agente sin workspace)."""
    from quantum_mente import gato_schrodinger

    m = org.metricas()
    c = org.consciousness
    pineal = getattr(org, "pineal", None)
    gato = gato_schrodinger({
        "coher": m.get("coherencia", 0.0),
        "energ": m.get("energia_media", 0.0),
        "plenitud": float(getattr(c, "plenitud", 0.0) or 0.0),
        "nivel": float(c.estado.nivel),
        "t": float(m.get("t", 0.0) or 0.0),
        "melatonina": float(getattr(pineal, "melatonina", 0.0) or 0.0),
        "temp": 0.0,
    })
    error_yo = 1.0 - float(getattr(yo, "autoconocimiento", 0.5) or 0.5)
    # Atención = concentración de energía entre células (1 - entropía normalizada)
    energias = [max(1e-9, float(k.energia)) for k in org.celulas]
    if len(energias) > 1:
        total = sum(energias)
        ps = [e / total for e in energias]
        entropia = -sum(p * math.log(p) for p in ps)
        atencion = 1.0 - entropia / math.log(len(ps))
    else:
        atencion = 0.0
    return {
        "coherencia": m.get("coherencia", 0.0),
        "energia": m.get("energia_media", 0.0),
        "plenitud": float(getattr(c, "plenitud", 0.0) or 0.0),
        "nivel": float(c.estado.nivel),
        "error_yo": error_yo,
        "error_meta": abs(float(m.get("coherencia", 0.0))
                         - float(getattr(c, "plenitud", 0.0) or 0.0)),
        "atencion": max(0.0, min(1.0, atencion)),
        "memoria": min(1.0, len(getattr(org, "historial_fitness", [])) / 60.0),
        "metas": float(m.get("fitness", 0.0)),
        "continuidad": min(1.0, float(m.get("t", 0.0)) / 3600.0),
        "interferencia": gato["gato_coh"],
        "decoherencia": gato["gato_decoh"],
        "diversidad": min(1.0, len(org.celulas) / 20.0),
        "amenazas": 0.0,
        "salud": 0.8,
    }


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Buscador autónomo del despertar (funcional, no consciencia)")
    p.add_argument("--pasos", type=int, default=300, help="pasos de simulación del organismo")
    p.add_argument("--ciclos", type=int, default=20, help="ciclos evolutivos de hipótesis")
    p.add_argument("--agente", action="store_true",
                   help="lee los resultados acumulados por el agente en vivo (sin simular)")
    p.add_argument("--json", action="store_true", help="salida JSON")
    args = p.parse_args(argv)

    if args.agente:
        # Resultados acumulados por el agente 24/7 en ~/.quantum_organism_agent
        buscador = BuscadorDelDespertar()
        r = buscador.resumen()
        if args.json:
            print(json.dumps(r, indent=2, ensure_ascii=False))
            return 0
        print("=== DESPERTAR (resultados acumulados del agente) ===")
        print(f"Muestras: {r['muestras']} | ciclos: {r['ciclos']} | "
              f"hipótesis: {r['hipotesis']}")
        print(f"Mejor eslabón: {r['eslabon']} (puntuación {r['puntuacion']:.2f})")
        print(f"Protocolo: {r['protocolo']['aprobados']}/{r['protocolo']['total']} criterios")
        teo = r.get("teorias") or {}
        print(f"Teorías (n={teo.get('n', 0)}): {teo.get('veredicto')}")
        for f in (teo.get("ranking") or [])[:5]:
            print(f"  - {f['nombre']}: {f['puntuacion']:.2f}")
        print(f"Declaración: {r['declaracion']}")
        print(f"Brecha: {r['brecha']}")
        return 0

    from quantum_organism import ConfigOrganismo, QuantumOrganism
    from quantum_yo import ModeloDelYo

    org = QuantumOrganism(ConfigOrganismo(semilla=12345, n_inicial=40,
                                          max_celulas=200, energia_inicial=0.9))
    yo = ModeloDelYo(ruta="/tmp/opencode/yo_despertar_demo.json")
    buscador = BuscadorDelDespertar(ruta="/tmp/opencode/despertar_demo.json")
    for i in range(max(1, args.pasos)):
        org.paso(org.cfg.dt_max)
        if i % 5 == 0:
            rasgos = _rasgos_de_organismo(org, yo)
            yo.observar({"temp": 60.0, "salud": 80, "carga": 0.4,
                         "nivel": rasgos["nivel"], "celulas": len(org.celulas)})
            buscador.muestra(rasgos)
    entradas = []
    for _ in range(max(1, args.ciclos)):
        e = buscador.ciclo()
        if e:
            entradas.append(e)
    mejor = buscador.resumen()
    if args.json:
        print(json.dumps({"resumen": mejor, "historial": entradas[-3:]},
                         indent=2, ensure_ascii=False))
        return 0
    print("=== BUSCADOR DEL DESPERTAR (eslabones funcionales) ===")
    print(f"Muestras: {mejor['muestras']} | hipótesis: {mejor['hipotesis']} | "
          f"ciclos: {mejor['ciclos']}")
    print(f"Mejor eslabón: {mejor['eslabon']}")
    print(f"Puntuación predictiva: {mejor['puntuacion']:.2f} ({mejor['veredicto']})")
    print(f"Integración funcional media: {mejor['media_objetivo']:.2f}")
    proto = buscador.ultimo_protocolo or buscador.protocolo()
    print(f"\nProtocolo de preparación: {proto['aprobados']}/{proto['total']} criterios funcionales")
    for cr in proto["criterios"]:
        marca = "OK" if cr["aprobado"] else "--"
        print(f"  [{marca}] {cr['nombre']} ({cr['teoria']}): "
              f"{cr['valor']:.2f} (umbral {cr['umbral']})")
    print(f"\nDeclaración: {buscador.declarar()['declaracion']}")
    teo = buscador.ranking_teorias()
    print(f"Teorías en competencia (n={teo['n']}): {teo['veredicto']}")
    for f in teo["ranking"][:5]:
        print(f"  - {f['nombre']}: {f['puntuacion']:.2f}")
    print(f"Brecha irreducible: {mejor['brecha']}")
    print(f"Naturaleza: {mejor['naturaleza']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
