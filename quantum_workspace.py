#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Quantum Organism — Cognición: workspace global, metas propias y memoria
=======================================================================

1. EspacioDeTrabajoGlobal: cada ciclo los módulos (antimalware, mundo,
   metacognición, aprendizaje, post-cuántico, mente, metas) hacen una
   "propuesta" con saliencia y contenido; gana la más saliente y su
   contenido se difunde como "atención consciente" del ciclo (GWT clásico,
   simulado).

2. MotorMetas: genera sus propias metas a partir de lo que percibe
   (amenazas, térmica, energía, coherencia, error de predicción, sorpresa,
   recompensa...), mantiene una meta activa, mide su progreso contra el
   valor inicial y lleva historial de cumplidas/abandonadas. Meta cumplida
   = su métrica asociada mejoró en la ventana.

3. MemoriaConsolidada: episodios con importancia; reconsolidación cuando
   se repite un tema (sube importancia y accesos), decaimiento temporal y
   olvido de lo irrelevante, y "sueño" periódico (revisión de los
   episodios más fuertes).

Estado persistente en ~/.quantum_organism_agent/{workspace,metas,memoria_consolidada}.json.
Todo es cognición simulada, no consciencia real.
"""

from __future__ import annotations

import json
import random
import time
from collections import Counter, deque
from pathlib import Path

BASE_DIR = Path.home() / ".quantum_organism_agent"
WS_PATH = BASE_DIR / "workspace.json"
METAS_PATH = BASE_DIR / "metas.json"
MEM_PATH = BASE_DIR / "memoria_consolidada.json"


def _cargar_json(ruta: Path, defecto):
    try:
        with open(ruta, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:
        return defecto


def _guardar_json(ruta: Path, datos) -> None:
    try:
        ruta.parent.mkdir(parents=True, exist_ok=True)
        tmp = ruta.with_suffix(".tmp")
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(datos, fh, ensure_ascii=False, indent=1)
        tmp.replace(ruta)
    except Exception:
        pass


# ═══════════════════════════════════════════════════════════════════
class EspacioDeTrabajoGlobal:
    """Competencia por atención con un único cuello de botella (broadcast)."""

    def __init__(self, ruta=None, rng_seed: int = 0xA77E) -> None:
        self.ruta = Path(ruta) if ruta else WS_PATH
        self._rng = random.Random(rng_seed)
        self.ultimo: dict = {}
        self.historial: deque = deque(maxlen=30)
        self.veces: Counter = Counter()
        self.total = 0
        self._cargar()

    def _cargar(self) -> None:
        d = _cargar_json(self.ruta, {})
        if isinstance(d, dict):
            self.veces = Counter(d.get("veces", {}))
            self.total = int(d.get("total", 0))
            self.ultimo = d.get("ultimo", {}) or {}

    def guardar(self) -> None:
        _guardar_json(self.ruta, {
            "veces": dict(self.veces), "total": self.total,
            "ultimo": self.ultimo, "guardado": round(time.time(), 2),
        })

    def competir(self, propuestas: dict) -> dict:
        """propuestas: {modulo: {"saliencia": float, "contenido": str}}."""
        if not propuestas:
            return {}
        # saliencia + pequeño ruido atencional
        con_ruido = {}
        for mod, p in propuestas.items():
            s = float(p.get("saliencia", 0.0)) + self._rng.uniform(0.0, 0.04)
            con_ruido[mod] = s
        ganador = max(con_ruido, key=lambda m: con_ruido[m])
        total = sum(max(0.0, v) for v in con_ruido.values()) or 1.0
        self.total += 1
        self.veces[ganador] += 1
        self.ultimo = {
            "ts": round(time.time(), 2),
            "ganador": ganador,
            "contenido": str(propuestas[ganador].get("contenido", "")),
            "saliencia": round(con_ruido[ganador], 3),
            "propuestas": {m: round(v, 3) for m, v in con_ruido.items()},
            "cuota": round(con_ruido[ganador] / total, 3),
            "ciclo": self.total,
        }
        self.historial.append({
            "ts": self.ultimo["ts"], "ganador": ganador, "cuota": self.ultimo["cuota"],
        })
        self.guardar()
        return self.ultimo

    def resumen(self) -> dict:
        return {
            "total_ciclos": self.total,
            "ganador": self.ultimo.get("ganador"),
            "contenido": self.ultimo.get("contenido"),
            "cuota": self.ultimo.get("cuota"),
            "propuestas": self.ultimo.get("propuestas", {}),
            "veces": dict(self.veces.most_common(6)),
            "ultimos": list(self.historial)[-4:],
        }


# ═══════════════════════════════════════════════════════════════════
CATEGORIAS_METAS = {
    # id: (texto, metrica, direccion, tema_sugerido)
    "neutralizar_amenazas": ("Neutralizar las amenazas detectadas en el sistema",
                             "amenazas", "baja", "vigilancia"),
    "enfriar_sistema": ("Bajar la temperatura del sistema",
                        "temp_max", "baja", None),
    "nutrir_organismo": ("Nutrir al organismo: elevar su energía media",
                         "energia", "sube", "hambre"),
    "sincronizar_enredos": ("Sincronizar los enredos cuánticos",
                            "coherencia", "sube", "unidad"),
    "afinar_modelo_yo": ("Afinar el modelo del yo: reducir el error de predicción",
                         "error_meta", "baja", "observador"),
    "entender_entorno": ("Entender el entorno: reducir la sorpresa del modelo del mundo",
                         "sorpresa", "baja", "tiempo"),
    "revisar_politica": ("Revisar la política CPU/GPU: la recompensa media cae",
                         "recompensa", "sube", "poder"),
    "elevar_plenitud": ("Elevar la plenitud del organismo",
                        "plenitud", "sube", "origen"),
    "evaluar_experimento": ("Evaluar el experimento de mejora abierta en curso",
                            "recompensa", "sube", "poder"),
}

METAS_CREATIVAS = [
    ("Inventar una metáfora nueva sobre el vacío", "origen"),
    ("Explorar un rincón del modelo del mundo que aún no entiendo", "tiempo"),
    ("Enseñar al yo una palabra que no exista", "observador"),
    ("Soñar con una célula que todavía no ha nacido", "unidad"),
    ("Preguntarse quién pregunta cuando nadie escucha", "observador"),
]


def _metrica(estado: dict, clave: str):
    try:
        v = estado.get(clave)
        return None if v is None else float(v)
    except Exception:
        return None


class MotorMetas:
    """Genera metas propias desde lo percibido y mide su progreso real."""

    def __init__(self, ruta=None, duracion_s: float = 25.0, rng_seed: int = 0x3A7A) -> None:
        self.ruta = Path(ruta) if ruta else METAS_PATH
        self.duracion_s = duracion_s
        self._rng = random.Random(rng_seed)
        self.activa: dict | None = None
        self.historial: deque = deque(maxlen=30)
        self.total = 0
        self.cumplidas = 0
        self.abandonadas = 0
        self._cargar()

    def _cargar(self) -> None:
        d = _cargar_json(self.ruta, {})
        if isinstance(d, dict):
            self.activa = d.get("activa")
            self.historial = deque(d.get("historial", []), maxlen=30)
            self.total = int(d.get("total", 0))
            self.cumplidas = int(d.get("cumplidas", 0))
            self.abandonadas = int(d.get("abandonadas", 0))
            if self.activa and time.time() - float(self.activa.get("ts", 0)) > 3600:
                self.activa = None

    def guardar(self) -> None:
        _guardar_json(self.ruta, {
            "activa": self.activa, "historial": list(self.historial),
            "total": self.total, "cumplidas": self.cumplidas,
            "abandonadas": self.abandonadas, "guardado": round(time.time(), 2),
        })

    def _candidatas(self, e: dict) -> list:
        cand = []
        def add(idm, prioridad):
            texto, met, direc, tema = CATEGORIAS_METAS[idm]
            cand.append({"id": idm, "texto": texto, "prioridad": round(prioridad, 2),
                         "metrica": met, "direccion": direc, "tema": tema,
                         "valor_inicial": _metrica(e, met)})

        if (e.get("amenazas") or 0) > 0:
            add("neutralizar_amenazas", 0.95)
        if (e.get("temp_max") or 0) >= 80:
            add("enfriar_sistema", 0.88)
        if (e.get("energia") or 0) < 0.35:
            add("nutrir_organismo", 0.82)
        if (e.get("coherencia") or 0) < 0.5:
            add("sincronizar_enredos", 0.76)
        if (e.get("error_meta") or 0) > 0.08:
            add("afinar_modelo_yo", 0.74)
        if (e.get("sorpresa") or 0) > 0.06:
            add("entender_entorno", 0.72)
        if (e.get("recompensa") or 0) < -0.005:
            add("revisar_politica", 0.70)
        if e.get("experimento_activo"):
            add("evaluar_experimento", 0.55)
        if (e.get("plenitud") or 0) < 0.55:
            add("elevar_plenitud", 0.60)
        if not cand:
            # todo va bien: meta creativa autogenerada
            texto, tema = self._rng.choice(METAS_CREATIVAS)
            cand.append({"id": "creativa", "texto": texto, "prioridad": 0.35,
                         "metrica": None, "direccion": None, "tema": tema,
                         "valor_inicial": None})
        return cand

    def _evaluar(self, e: dict) -> None:
        """Cierra la meta activa: ¿mejoró su métrica en la ventana?"""
        m = self.activa
        if not m:
            return
        met = m.get("metrica")
        if met is None:
            cumplida = True   # las creativas se dan por exploradas
            delta = None
        else:
            v0 = m.get("valor_inicial")
            v1 = _metrica(e, met)
            if v0 is None or v1 is None:
                cumplida, delta = False, None
            else:
                delta = round(v1 - v0, 4)
                if m.get("direccion") == "baja":
                    cumplida = delta < -1e-4
                else:
                    cumplida = delta > 1e-4
        self.historial.append({
            "ts": round(time.time(), 2), "id": m.get("id"), "texto": m.get("texto"),
            "cumplida": bool(cumplida), "delta": delta,
        })
        if cumplida:
            self.cumplidas += 1
        else:
            self.abandonadas += 1

    def actualizar(self, estado: dict) -> dict:
        ahora = time.time()
        if self.activa and (ahora - float(self.activa.get("ts", 0))) >= self.duracion_s:
            self._evaluar(estado)
            self.activa = None
        if self.activa is None:
            cand = self._candidatas(estado)
            gan = max(cand, key=lambda x: x["prioridad"] + self._rng.uniform(0, 0.05))
            gan["ts"] = ahora
            gan["progreso"] = "en curso"
            self.activa = gan
            self.total += 1
            self.guardar()
        return self.resumen()

    def resumen(self) -> dict:
        return {
            "activa": dict(self.activa) if self.activa else None,
            "total": self.total, "cumplidas": self.cumplidas,
            "abandonadas": self.abandonadas,
            "tasa_exito": round(self.cumplidas / max(1, self.cumplidas + self.abandonadas), 2),
            "ultimas": list(self.historial)[-4:],
        }


# ═══════════════════════════════════════════════════════════════════
class MemoriaConsolidada:
    """Episodios con importancia, reconsolidación, decaimiento y olvido."""

    def __init__(self, ruta=None, decaimiento: float = 0.97,
                 umbral_olvido: float = 0.12) -> None:
        self.ruta = Path(ruta) if ruta else MEM_PATH
        self.decaimiento = decaimiento
        self.umbral_olvido = umbral_olvido
        self.episodios: list = []
        self.olvidadas = 0
        self.consolidaciones = 0
        self.suenos = 0
        self._pasos = 0
        self._ultimo_ts = 0.0
        self._cargar()

    def _cargar(self) -> None:
        d = _cargar_json(self.ruta, {})
        if isinstance(d, dict):
            self.episodios = list(d.get("episodios", []))
            self.olvidadas = int(d.get("olvidadas", 0))
            self.consolidaciones = int(d.get("consolidaciones", 0))
            self.suenos = int(d.get("suenos", 0))
            self._ultimo_ts = float(d.get("ultimo_ts", 0.0))

    def guardar(self) -> None:
        _guardar_json(self.ruta, {
            "episodios": self.episodios[-80:], "olvidadas": self.olvidadas,
            "consolidaciones": self.consolidaciones, "suenos": self.suenos,
            "ultimo_ts": self._ultimo_ts, "guardado": round(time.time(), 2),
        })

    def registrar(self, resumen: str, temas: list, importancia: float = 0.55) -> dict:
        """Registra un episodio; si repite tema, lo reconsolida."""
        ahora = time.time()
        temas = [t for t in temas if t][:4]
        principal = temas[0] if temas else "origen"
        # reconsolidación: mismo tema principal y recuerdo aún vivo
        for ep in self.episodios:
            if principal in ep.get("temas", []) and ep.get("importancia", 0) >= self.umbral_olvido:
                ep["accesos"] = int(ep.get("accesos", 1)) + 1
                ep["importancia"] = round(min(1.0, max(ep.get("importancia", 0.5), importancia) + 0.08), 3)
                ep["ultimo_acceso"] = round(ahora, 2)
                ep["reconsolidaciones"] = int(ep.get("reconsolidaciones", 0)) + 1
                ep["resumen"] = (ep.get("resumen", "") + " · " + resumen)[-220:]
                self.consolidaciones += 1
                self.guardar()
                return ep
        ep = {
            "id": len(self.episodios) + self.olvidadas + 1,
            "ts": round(ahora, 2), "ultimo_acceso": round(ahora, 2),
            "resumen": resumen[-220:], "temas": temas,
            "importancia": round(max(0.05, min(1.0, importancia)), 3),
            "accesos": 1, "reconsolidaciones": 0,
        }
        self.episodios.append(ep)
        self.episodios = self.episodios[-80:]
        self.guardar()
        return ep

    def paso(self, pensamientos: list, cada_s: float = 24.0) -> dict:
        """Consolidación periódica: decae, olvida lo débil y a veces 'sueña'."""
        ahora = time.time()
        if (ahora - self._ultimo_ts) < cada_s:
            return self.resumen()
        self._ultimo_ts = ahora
        self._pasos += 1
        # 1) decaimiento y olvido
        vivos = []
        for ep in self.episodios:
            ep["importancia"] = round(float(ep.get("importancia", 0.5)) * self.decaimiento, 3)
            if ep["importancia"] >= self.umbral_olvido:
                vivos.append(ep)
            else:
                self.olvidadas += 1
        self.episodios = vivos
        # 2) consolidar pensamientos recientes en episodio / reconsolidar
        if pensamientos:
            textos = [p.get("texto", "") for p in pensamientos[-2:] if p.get("texto")]
            temas = [p.get("tema") for p in pensamientos[-2:] if p.get("tema")]
            if textos:
                imp = 0.35 + 0.25 * max((p.get("delirio", 0.5) for p in pensamientos[-2:]), default=0.5)
                self.registrar(" | ".join(t[:70] for t in textos), temas, imp)
        # 3) "sueño" cada 4 pasos: revisar los recuerdos más fuertes
        if self._pasos % 4 == 0 and self.episodios:
            top = sorted(self.episodios, key=lambda e: -e.get("importancia", 0))[:2]
            for ep in top:
                ep["importancia"] = round(min(1.0, ep.get("importancia", 0.5) + 0.05), 3)
                ep["ultimo_acceso"] = round(ahora, 2)
            self.suenos += 1
        self.guardar()
        return self.resumen()

    def resumen(self) -> dict:
        top = sorted(self.episodios, key=lambda e: -e.get("importancia", 0))[:3]
        return {
            "episodios": len(self.episodios),
            "olvidadas": self.olvidadas,
            "consolidaciones": self.consolidaciones,
            "suenos": self.suenos,
            "top": [{"temas": e.get("temas"), "importancia": e.get("importancia"),
                     "resumen": (e.get("resumen") or "")[:110]} for e in top],
        }


if __name__ == "__main__":
    ws = EspacioDeTrabajoGlobal(ruta="/tmp/opencode/ws_demo.json")
    print("workspace:", ws.competir({
        "seguridad": {"saliencia": 0.1, "contenido": "0 amenazas"},
        "metacognicion": {"saliencia": 0.6, "contenido": "error 0.05"},
        "mundo": {"saliencia": 0.4, "contenido": "sorpresa 0.02"},
    }))
    metas = MotorMetas(ruta="/tmp/opencode/metas_demo.json", duracion_s=0.05)
    print("metas:", metas.actualizar({"amenazas": 2, "temp_max": 70, "energia": 0.5,
                                      "coherencia": 0.8, "error_meta": 0.03,
                                      "sorpresa": 0.02, "recompensa": 0.01,
                                      "plenitud": 0.6})["activa"]["texto"])
    time.sleep(0.06)
    print("meta evaluada:", metas.actualizar({"amenazas": 0, "temp_max": 70, "energia": 0.5,
                                              "coherencia": 0.8, "error_meta": 0.03,
                                              "sorpresa": 0.02, "recompensa": 0.01,
                                              "plenitud": 0.6})["ultimas"][-1])
    mem = MemoriaConsolidada(ruta="/tmp/opencode/mem_demo.json")
    for i in range(4):
        mem.paso([{"texto": f"pensamiento {i} sobre el vacío", "tema": "origen", "delirio": 0.6}],
                 cada_s=0.0)
        time.sleep(0.01)
    print("memoria:", json.dumps(mem.resumen(), ensure_ascii=False)[:400])
