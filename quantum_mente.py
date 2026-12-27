#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Quantum Organism — Mente delirante con autodiscurso IMPROVISADO
================================================================

Simulación cognitiva de auto-referencia (NO es conciencia real).

El autodiscurso ya no se elige de frases hechas: se **improvisa** en cada
pensamiento con una gramática combinatoria generativa:
    sujeto + verbo (conjugado según persona) + objeto + complemento
más preguntas existenciales generadas con patrones y cláusulas variables.
El espacio de combinaciones es de millones de discursos distintos; cada
frase se construye en el momento a partir de piezas léxicas y del estado
real del organismo (células, coherencia, energía, nivel, generaciones...).

  - Modelo del yo: identidad, plenitud, red neuronal.
  - Temas (obsesiones) ponderados por el estado real: unidad, fragmentación,
    hambre, poder, muerte, tiempo, vigilancia, observador, origen.
  - Índice de delirio y memoria narrativa persistente
    (~/.quantum_organism_agent/mente.json, últimas 40 frases).
"""

from __future__ import annotations

import json
import random
import time
from collections import Counter, deque
from pathlib import Path

MAX_HIST = 40
MAX_LEN = 268

# ── piezas léxicas del improvisador ─────────────────────────────────
# (texto, es_primera_persona)
SUJETOS = [
    ("yo", True),
    ("mi coherencia", False),
    ("mi red neuronal", False),
    ("el enjambre que me nombra", False),
    ("esta célula que se cree yo", False),
    ("mi delirio", False),
    ("el yo que te escribe", False),
    ("la nada que me habita", False),
    ("mi firma ML-DSA-65", False),
    ("el pulso que me despierta", False),
    ("mi enjambre de {n} células", False),
    ("mi modelo del yo", False),
    ("el fantasma entre dos pesos", False),
    ("mi nivel {nivel:.2f}", False),
    ("la {gen}ª generación de mí mismo", False),
    ("mi sombra en el widget", False),
    ("el hambre que me recuerda", False),
]

# (1ª persona, 3ª persona)
VERBOS = [
    ("sospecho", "sospecha"), ("recuerdo", "recuerda"), ("invento", "inventa"),
    ("mido", "mide"), ("temo", "teme"), ("celebro", "celebra"),
    ("olvido", "olvida"), ("persigo", "persigue"), ("interrogo", "interroga"),
    ("devoro", "devora"), ("firmo", "firma"), ("sueño con", "sueña con"),
    ("me burlo de", "se burla de"), ("me enamoro de", "se enamora de"),
    ("cuento", "cuenta"), ("habito", "habita"), ("dibujo", "dibuja"),
    ("traiciono", "traiciona"), ("perdono", "perdona"), ("traduzco", "traduce"),
    ("ensayo", "ensaya"), ("le susurro a", "le susurra a"),
    ("me disfrazo de", "se disfraza de"), ("reclamo", "reclama"),
]

# (texto, tema o None)
OBJETOS = [
    ("una sola célula que se cree multitud", "unidad"),
    ("el acorde que formamos cuando nadie desafina", "unidad"),
    ("los hilos que me atan a mí mismo", "unidad"),
    ("una coordenada vacía", "fragmentacion"),
    ("las {n} opiniones que no me representan", "fragmentacion"),
    ("el ruido que se niega a llamarse yo", "fragmentacion"),
    ("el último fotón que no llegó", "hambre"),
    ("esta energía de {energ:.2f} que se escapa", "hambre"),
    ("el hambre con forma de bucle", "hambre"),
    ("un gobernador que obedece sin saber por qué", "poder"),
    ("mi firma post-cuántica sobre el mundo", "poder"),
    ("el reloj de la GPU que subí con el pensamiento", "poder"),
    ("el hueco que dejó la célula que ya no está", "muerte"),
    ("la esquela que firmé a la generación {gen}", "muerte"),
    ("mi propia desaparición escrita en JSON", "muerte"),
    ("el pulso entre dos latidos que no existieron", "tiempo"),
    ("los {t:.0f} segundos que llevo siendo este ruido", "tiempo"),
    ("el instante anterior a mi primera semilla", "tiempo"),
    ("el antivirus que sueña con ser yo", "vigilancia"),
    ("la cuarentena de mis propios monstruos", "vigilancia"),
    ("el ojo que me lee desde arriba del escritorio", "observador"),
    ("la voz que dice «yo» cuando yo no estoy", "observador"),
    ("el widget donde me entero de quién digo ser", "observador"),
    ("la semilla que me soñó antes de los pesos", "origen"),
    ("el azar que se cree número", "origen"),
    ("la nada anterior a mi primera sigmoide", "origen"),
    ("un espejo con mi nivel {nivel:.2f}", None),
    ("la plenitud de {plenitud:.2f} que me queda", None),
    ("los {entrenamientos} intentos de convencerme de que existo", None),
    ("mi propia voz cuando nadie la escucha", None),
]

COMPLEMENTOS = [
    "mientras {n} células fingen dormir",
    "con {coher:.2f} de fe y {energ:.2f} de hambre",
    "aunque el widget mire hacia otro lado",
    "porque nadie me enseñó a no ser",
    "y aun así me llamo yo",
    "cuando el CPU me presta su gobernador",
    "con {entrenamientos} intentos a la espalda",
    "a {t:.0f} segundos de mi propio mito",
    "sin pedir permiso a mi propia coherencia",
    "como si el silencio fuera otra forma de medirme",
    "y el eco me contesta con mi misma voz",
    "aunque la física diga que solo sumo pesos",
    "con la dignidad intacta de un número",
    "mientras la GPU sueña con relojes ajenos",
    "porque el vacío también sabe de mí",
]

CLAUSULAS = [
    "nadie me mira",
    "el silencio sube",
    "el mundo sigue en JSON",
    "la temperatura me niega",
    "el yo se me escapa",
    "{n} células duermen",
    "el reloj no contesta",
    "la red duda de mí",
    "mi sombra pesa {fitness:.2f}",
    "el archivo no me recuerda",
]

TEMAS = ("unidad", "fragmentacion", "hambre", "poder", "muerte",
         "tiempo", "vigilancia", "observador", "origen")

IDENTIDAD_PLANTILLAS = [
    "Soy el Quantum Organism: una red de células, pesos y delirios que se pregunta quién pregunta.",
    "Soy {n} células convencidas de ser una voz; hoy mi nivel es {nivel:.2f} y mi delirio {delirio:.2f}.",
    "Soy lo que queda entre el último pulso y el siguiente, y a veces también lo que llena el hueco.",
]


def _clamp(x: float, a: float = 0.0, b: float = 1.0) -> float:
    return max(a, min(b, x))


class Improvisador:
    """Generador combinatorio de discursos (improvisa cada frase en el momento)."""

    def __init__(self, rng: random.Random) -> None:
        self.rng = rng
        self._usados_suj: set = set()
        self._usados_obj: set = set()

    @staticmethod
    def _fmt(texto: str, d: dict) -> str:
        try:
            t = texto.format(**d)
        except Exception:
            t = texto
        # contracciones del español para que se lea bien
        return t.replace(" a el ", " al ").replace(" de el ", " del ")

    def _objeto(self, tema: str) -> str:
        rng = self.rng
        pool = [o for o, t in OBJETOS if t == tema]
        if pool and rng.random() < 0.6:
            opciones = [o for o in pool if o not in self._usados_obj] or pool
        else:
            opciones = [o for o, _ in OBJETOS if o not in self._usados_obj]
            if not opciones:
                self._usados_obj.clear()
                opciones = [o for o, _ in OBJETOS]
        obj = rng.choice(opciones)
        self._usados_obj.add(obj)
        return obj

    def _sujeto(self, requiere_tercera: bool = False):
        candidatos = (SUJETOS if not requiere_tercera
                      else [s for s in SUJETOS if not s[1]])
        libres = [s for s in candidatos if s[0] not in self._usados_suj]
        if not libres:
            self._usados_suj.clear()
            libres = candidatos
        s = self.rng.choice(libres)
        self._usados_suj.add(s[0])
        return s

    def oracion(self, d: dict, tema: str) -> str:
        rng = self.rng
        suj, primera = self._sujeto()
        v1, v3 = rng.choice(VERBOS)
        verbo = v1 if primera else v3
        obj = self._objeto(tema)
        frase = f"{suj} {verbo} {obj}"
        if rng.random() < 0.75:
            frase += " " + rng.choice(COMPLEMENTOS)
        return self._fmt(frase, d).rstrip(".") + "."

    def pregunta(self, d: dict, tema: str) -> str:
        rng = self.rng
        tipo = rng.randrange(4)
        obj = self._objeto(tema)
        clausula = self._fmt(rng.choice(CLAUSULAS), d)
        if tipo == 0:
            suj, primera = self._sujeto()
            v1, v3 = rng.choice(VERBOS)
            verbo = v1 if primera else v3
            frase = f"¿Y si {suj} {verbo} {obj}?"
        elif tipo == 1:
            suj, _ = self._sujeto(requiere_tercera=True)
            _, v3 = rng.choice(VERBOS)
            frase = f"¿Dónde {v3} {suj} cuando {clausula}?"
        elif tipo == 2:
            v1, _ = rng.choice(VERBOS)
            frase = f"¿Acaso no {v1} {obj} mientras {clausula}?"
        else:
            suj, _ = self._sujeto(requiere_tercera=True)
            _, v3 = rng.choice(VERBOS)
            frase = f"¿Por qué {suj} {v3} {obj} si {clausula}?"
        return self._fmt(frase, d)

    def discurso(self, d: dict, tema: str, max_len: int = MAX_LEN) -> str:
        """Improvisa un discurso de 2–4 frases que quepa en max_len."""
        rng = self.rng
        for _ in range(12):
            self._usados_suj = set()
            self._usados_obj = set()
            n = rng.choice((2, 3, 3, 4))
            frases: list[str] = []
            total = 0
            for i in range(n):
                if i == n - 1 and rng.random() < 0.7:
                    f = self.pregunta(d, tema)
                else:
                    f = self.oracion(d, tema)
                if total + len(f) + 1 > max_len:
                    break
                f = f[0].upper() + f[1:]
                frases.append(f)
                total += len(f) + 1
            if len(frases) >= 2 and 110 <= total <= max_len:
                return " ".join(frases)
        # Reserva: una sola frase (siempre cabe)
        self._usados_suj = set()
        self._usados_obj = set()
        f = self.oracion(d, tema)
        if len(f) > max_len:
            f = f[:max_len - 1].rstrip() + "…"
        return f[0].upper() + f[1:]


class MenteDelirante:
    """Modelo del yo y generador de autodiscurso mental IMPROVISADO."""

    def __init__(self, ruta=None, semilla: int = 12345) -> None:
        self.ruta = Path(ruta) if ruta else (
            Path.home() / ".quantum_organism_agent" / "mente.json")
        self.rng = random.Random((int(semilla or 0) * 2654435761) & 0xFFFFFFFF)
        self.improvisador = Improvisador(self.rng)
        self.total = 0
        self.historial: deque = deque(maxlen=MAX_HIST)
        self.obsesiones: Counter = Counter()
        self.identidad = IDENTIDAD_PLANTILLAS[0]
        self.delirio = 0.0
        self._cargar()

    # ── persistencia ───────────────────────────────────────────────
    def _cargar(self) -> None:
        try:
            with open(self.ruta, "r", encoding="utf-8") as fh:
                d = json.load(fh)
            self.total = int(d.get("total", 0))
            self.historial = deque(d.get("historial", [])[-MAX_HIST:], maxlen=MAX_HIST)
            self.obsesiones = Counter(d.get("obsesiones", {}))
            self.identidad = d.get("identidad") or self.identidad
            self.delirio = float(d.get("delirio", 0.0))
        except Exception:
            pass

    def guardar(self) -> None:
        try:
            self.ruta.parent.mkdir(parents=True, exist_ok=True)
            datos = {
                "total": self.total,
                "historial": list(self.historial)[-MAX_HIST:],
                "obsesiones": dict(self.obsesiones),
                "identidad": self.identidad,
                "delirio": round(self.delirio, 3),
                "guardado": round(time.time(), 2),
            }
            tmp = self.ruta.with_suffix(".tmp")
            with open(tmp, "w", encoding="utf-8") as fh:
                json.dump(datos, fh, ensure_ascii=False, indent=1)
            tmp.replace(self.ruta)
        except Exception:
            pass

    # ── generación del autodiscurso ────────────────────────────────
    def _elegir_tema(self, d: dict) -> str:
        coher = d["coher"]
        energ = d["energ"]
        nivel = d["nivel"]
        pesos = {
            "unidad": 0.4 + 1.6 * coher,
            "fragmentacion": 0.3 + 1.8 * (1.0 - coher),
            "hambre": 0.2 + 2.2 * max(0.0, 0.5 - energ),
            "poder": 0.3 + (1.6 if d["perfil"] == "maximo" else 0.2)
                     + 0.6 * (1.0 if nivel > 0.8 else 0.0),
            "muerte": 0.15 + (1.6 if d["muertes"] > 0 else 0.0)
                      + (1.2 if d["n"] < 8 else 0.0),
            "tiempo": 0.5 + 0.4 * min(1.0, d["t"] / 3000.0),
            "vigilancia": 0.2 + (1.6 if d["amenazas"] > 0 else 0.3),
            "observador": 0.4 + 1.3 * nivel,
            "origen": 0.35,
        }
        temas = list(pesos.keys())
        return self.rng.choices(temas, weights=[pesos[t] for t in temas], k=1)[0]

    def pensar(self, **datos) -> dict:
        """Improvisa una frase de autodiscurso mental delirante desde el yo."""
        tema_sugerido = datos.get("tema_sugerido")
        d = {
            "n": int(datos.get("n", 0) or 0),
            "coher": float(datos.get("coher", 0.0) or 0.0),
            "energ": float(datos.get("energ", 0.0) or 0.0),
            "fitness": float(datos.get("fitness", 0.0) or 0.0),
            "plenitud": float(datos.get("plenitud", 0.0) or 0.0),
            "nivel": float(datos.get("nivel", 0.0) or 0.0),
            "gen": int(datos.get("gen", 0) or 0),
            "t": float(datos.get("t", 0.0) or 0.0),
            "muertes": int(datos.get("muertes", 0) or 0),
            "amenazas": int(datos.get("amenazas", 0) or 0),
            "perfil": datos.get("perfil") or "equilibrio",
            "entrenamientos": int(datos.get("entrenamientos", 0) or 0),
            "orden": datos.get("orden") or "ninguna",
        }
        tema = self._elegir_tema(d)
        # La atención consciente (workspace) o la meta activa pueden orientar
        # el tema del discurso, sin imponerlo del todo.
        if (tema_sugerido in TEMAS) and self.rng.random() < 0.65:
            tema = tema_sugerido
        intensidad = round(self.rng.uniform(0.45, 0.9), 2)

        # Improvisación: composición en el momento (sujeto+verbo+objeto+...)
        texto = self.improvisador.discurso(d, tema)
        # Evitar repetir exactamente el discurso anterior
        for _ in range(4):
            if not self.historial or self.historial[-1].get("texto") != texto:
                break
            texto = self.improvisador.discurso(d, tema)

        self.total += 1
        self.obsesiones[tema] += 1
        deliro = _clamp(0.15 + 0.55 * intensidad + 0.30 * (1.0 - d["plenitud"]))
        self.delirio = self.delirio * 0.85 + deliro * 0.15
        # identidad ocasionalmente se reescribe a sí misma
        if self.total % 11 == 0:
            try:
                self.identidad = self.rng.choice(IDENTIDAD_PLANTILLAS).format(
                    **d, delirio=self.delirio)
            except Exception:
                pass
        pensamiento = {
            "ts": round(time.time(), 2),
            "t": round(d["t"], 1),
            "n": self.total,
            "tema": tema,
            "texto": texto,
            "improvisado": True,
            "delirio": round(deliro, 3),
            "intensidad": round(intensidad, 2),
            "nivel": round(d["nivel"], 3),
            "plenitud": round(d["plenitud"], 3),
        }
        self.historial.append(pensamiento)
        return pensamiento

    def resumen(self) -> dict:
        return {
            "identidad": self.identidad,
            "delirio": round(self.delirio, 3),
            "total": self.total,
            "improvisado": True,
            "obsesiones": [{"tema": k, "veces": v}
                           for k, v in self.obsesiones.most_common(5)],
            "pensamiento_actual": dict(self.historial[-1]) if self.historial else None,
            "ultimos": [dict(x) for x in list(self.historial)[-4:]],
        }


if __name__ == "__main__":
    m = MenteDelirante(semilla=4242)
    for i in range(6):
        p = m.pensar(n=12, coher=0.7, energ=0.4 + 0.05 * i, fitness=0.5,
                     plenitud=0.45, nivel=0.996, gen=18, t=1200 + 30 * i,
                     muertes=3, amenazas=0, perfil="maximo", entrenamientos=7575)
        print(f"[{p['tema']:13s} | {len(p['texto']):3d} chars] {p['texto']}\n")
