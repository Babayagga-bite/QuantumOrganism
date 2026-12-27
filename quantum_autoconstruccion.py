#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Quantum Organism — Aprendizaje del SO + Autoconstrucción (v1.0)
================================================================

AprendizSO
    Aprende del sistema operativo con un bucle de recompensa en línea:
      - observa el contexto real (procesando/reposo, GPU activa, térmica)
        y el perfil post-cuántico activo;
      - al cabo de unos segundos mide la mejora de "bondad" (consciencia,
        plenitud, fitness, cómputo activo y castigo térmico);
      - actualiza una tabla Q[contexto][perfil] con media móvil;
      - expone "sesgos" por perfil que alimentan la superposición de
        perfiles CPU+GPU (MotorPostCuantico) → el agente aprende qué perfil
        funciona mejor en cada contexto del SO.
    Persiste en ~/.quantum_organism_agent/aprendizaje.json.

Autoconstructor
    Se autoconstruye: materializa lo aprendido en un plugin Python propio
    (quantum_generado/plugin_XXXX_<ts>.py), valida su sintaxis con compile(),
    lo registra con sha256 en quantum_generado/manifiesto.jsonl y lo carga
    dinámicamente para que sus `sesgo(contexto, perfil)` guíen las decisiones.
    Cada plugin nuevo sustituye al anterior: el código del agente evoluciona
    con lo que aprende del sistema operativo.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import time
from pathlib import Path

BASE_DIR = Path.home() / ".quantum_organism_agent"
APRENDIZAJE_PATH = BASE_DIR / "aprendizaje.json"
GEN_DIR = Path(__file__).resolve().parent / "quantum_generado"
MANIFEST_PATH = GEN_DIR / "manifiesto.jsonl"

PERFILES = ("maximo", "equilibrio", "ahorro")


def _clamp(x: float, a: float, b: float) -> float:
    return max(a, min(b, x))


class AprendizSO:
    """Aprendizaje en línea del sistema operativo (recompensa = mejora)."""

    def __init__(self, ruta=None, alfa: float = 0.2, ventana_s: float = 8.0) -> None:
        self.ruta = Path(ruta) if ruta else APRENDIZAJE_PATH
        self.alfa = alfa
        self.ventana_s = ventana_s
        self.qtable: dict = {}        # contexto -> perfil -> [valor, n]
        self.total = 0
        self.recompensa_media = 0.0
        self.ultimas: list = []
        self.memoria_estados: list = []     # memoria de estados (últimos 40)
        self.objetivos_medios: dict = {}    # media móvil multiobjetivo
        self.contexto_actual = "?"
        self.perfil_actual = None
        self.ultima_bondad = 0.0
        self._pendiente = None
        self._cargar()

    # ── persistencia ───────────────────────────────────────────────
    def _cargar(self) -> None:
        try:
            with open(self.ruta, "r", encoding="utf-8") as fh:
                d = json.load(fh)
            self.qtable = d.get("qtable", {}) or {}
            self.total = int(d.get("total", 0))
            self.recompensa_media = float(d.get("recompensa_media", 0.0))
            self.ultimas = list(d.get("ultimas", []))[-20:]
            self.memoria_estados = list(d.get("memoria_estados", []))[-40:]
            self.objetivos_medios = dict(d.get("objetivos_medios", {}) or {})
        except Exception:
            pass

    def guardar(self) -> None:
        try:
            self.ruta.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.ruta.with_suffix(".tmp")
            with open(tmp, "w", encoding="utf-8") as fh:
                json.dump({
                    "qtable": self.qtable,
                    "total": self.total,
                    "recompensa_media": round(self.recompensa_media, 4),
                    "ultimas": self.ultimas[-20:],
                    "memoria_estados": self.memoria_estados[-40:],
                    "objetivos_medios": {k: round(v, 4) for k, v in self.objetivos_medios.items()},
                    "guardado": round(time.time(), 2),
                }, fh, ensure_ascii=False, indent=1)
            tmp.replace(self.ruta)
        except Exception:
            pass

    # ── modelo de recompensa ───────────────────────────────────────
    @staticmethod
    def contexto(estado: dict) -> str:
        proc = "proc" if estado.get("procesando") else "repo"
        gpu = "gpu" if (estado.get("gpu_util") or 0) >= 10 else "nogpu"
        t = float(estado.get("temp_max") or 0.0)
        term = "cal" if t >= 85.0 else ("tib" if t >= 70.0 else "fri")
        return f"{proc}|{gpu}|{term}"

    PESOS = {"consciencia": 0.25, "plenitud": 0.18, "fitness": 0.10,
             "eficiencia": 0.15, "latencia": 0.10, "seguridad": 0.10,
             "termico": 0.12}

    @staticmethod
    def objetivos(estado: dict) -> dict:
        """Vector multiobjetivo: consciencia, plenitud, fitness, eficiencia
        energética, latencia (reloj GPU), seguridad y térmica."""
        temp = float(estado.get("temp_max") or 0.0)
        calor = max(0.0, (temp - 60.0) / 40.0)
        gpu_pot = float(estado.get("gpu_pot") or 0.0)
        proc = 1.0 if estado.get("procesando") else 0.0
        amen = float(estado.get("amenazas") or 0.0)
        gpu_clk = float(estado.get("gpu_clock") or 0.0)
        return {
            "consciencia": _clamp(float(estado.get("consc") or 0.0), 0.0, 1.0),
            "plenitud": _clamp(float(estado.get("plenitud") or 0.0), 0.0, 1.0),
            "fitness": _clamp(float(estado.get("fitness") or 0.0), 0.0, 1.0),
            "eficiencia": _clamp(0.5 + 0.5 * proc - 0.25 * (gpu_pot / 50.0)
                                 - 0.25 * calor, 0.0, 1.0),
            "latencia": _clamp((gpu_clk / 2100.0) if (proc and gpu_clk > 0) else 0.6,
                               0.0, 1.0),
            "seguridad": _clamp(1.0 - min(1.0, amen / 3.0), 0.0, 1.0),
            "termico": _clamp(1.0 - min(1.0, calor), 0.0, 1.0),
        }

    @classmethod
    def bondad(cls, estado: dict) -> float:
        obj = cls.objetivos(estado)
        return _clamp(sum(cls.PESOS[k] * obj[k] for k in cls.PESOS), 0.0, 1.0)

    def _actualizar(self, contexto: str, perfil: str, recompensa: float,
                    objetivos: dict | None = None) -> None:
        tab = self.qtable.setdefault(contexto, {})
        reg = tab.get(perfil)
        if not isinstance(reg, list) or len(reg) < 2:
            reg = [0.0, 0]
            tab[perfil] = reg
        reg[0] = round(reg[0] + self.alfa * (recompensa - reg[0]), 5)
        reg[1] = int(reg[1]) + 1
        self.total += 1
        self.recompensa_media += 0.1 * (recompensa - self.recompensa_media)
        if objetivos:
            for k, v in objetivos.items():
                prev = float(self.objetivos_medios.get(k, v))
                self.objetivos_medios[k] = round(prev + 0.1 * (v - prev), 4)
        self.ultimas.append({
            "ts": round(time.time(), 2), "contexto": contexto,
            "perfil": perfil, "recompensa": round(recompensa, 4),
            "objetivos": {k: round(v, 3) for k, v in (objetivos or {}).items()},
        })
        self.ultimas = self.ultimas[-20:]

    def observar(self, perfil: str, estado: dict) -> float:
        """Observa estado + perfil activo; mide y aprende del resultado."""
        ctx = self.contexto(estado)
        obj = self.objetivos(estado)
        b = _clamp(sum(self.PESOS[k] * obj[k] for k in self.PESOS), 0.0, 1.0)
        self.contexto_actual = ctx
        self.perfil_actual = perfil
        self.ultima_bondad = round(b, 4)
        ahora = time.time()
        # memoria de estados (últimos 40 snapshots)
        self.memoria_estados.append({
            "ts": round(ahora, 1), "contexto": ctx, "perfil": perfil,
            "bondad": round(b, 4), "objetivos": {k: round(v, 3) for k, v in obj.items()},
        })
        self.memoria_estados = self.memoria_estados[-40:]
        if (self._pendiente is not None
                and (ahora - self._pendiente["ts"]) >= self.ventana_s):
            recompensa = _clamp(b - self._pendiente["bondad"], -1.0, 1.0)
            self._actualizar(self._pendiente["contexto"],
                             self._pendiente["perfil"], recompensa,
                             objetivos=obj)
            self._pendiente = None
            self.guardar()
        if self._pendiente is None or self._pendiente["perfil"] != perfil:
            self._pendiente = {"contexto": ctx, "perfil": perfil,
                               "bondad": b, "ts": ahora}
        return b

    def sesgos(self, contexto=None) -> dict:
        """Sesgo por perfil aprendido (-0.30..0.30) para la superposición."""
        ctx = contexto or self.contexto_actual
        tab = self.qtable.get(ctx) or {}
        out: dict = {}
        for p in PERFILES:
            reg = tab.get(p)
            if isinstance(reg, list) and len(reg) >= 2 and reg[1] >= 2:
                out[p] = round(_clamp(reg[0] * 0.8, -0.30, 0.30), 3)
        for p in PERFILES:
            if p in out:
                continue
            vals = [t[p][0] for t in self.qtable.values()
                    if isinstance(t.get(p), list) and t[p][1] >= 2]
            if vals:
                out[p] = round(_clamp((sum(vals) / len(vals)) * 0.5, -0.20, 0.20), 3)
        return out

    def resumen(self) -> dict:
        mejor = {}
        for ctx, tab in self.qtable.items():
            if not tab:
                continue
            p, reg = max(tab.items(), key=lambda kv: kv[1][0])
            mejor[ctx] = {"perfil": p, "valor": round(float(reg[0]), 3),
                          "n": int(reg[1])}
        return {
            "contexto": self.contexto_actual,
            "perfil": self.perfil_actual,
            "bondad": self.ultima_bondad,
            "total": self.total,
            "recompensa_media": round(self.recompensa_media, 4),
            "sesgos": self.sesgos(),
            "mejores_por_contexto": mejor,
            "objetivos_medios": {k: round(v, 3) for k, v in self.objetivos_medios.items()},
            "memoria_estados": len(self.memoria_estados),
            "ultimo_estado": (self.memoria_estados[-1] if self.memoria_estados else None),
        }


class Autoconstructor:
    """Autoconstrucción: lo aprendido se convierte en plugins Python propios."""

    def __init__(self, directorio=None, umbral_experiencias: int = 4,
                 intervalo_s: float = 45.0) -> None:
        self.dir = Path(directorio) if directorio else GEN_DIR
        self.dir.mkdir(parents=True, exist_ok=True)
        self.umbral = umbral_experiencias
        self.intervalo = intervalo_s
        self.ultimo_ts = 0.0
        self._ultimo_total_gen = -1
        self.plugins: list = []
        self._plugin_mod = None
        self._plugin_ruta = None
        self._cargar_plugins()

    # ── carga dinámica de los plugins generados ────────────────────
    def _cargar_plugins(self) -> None:
        archivos = sorted(self.dir.glob("plugin_*.py"))
        self.plugins = [p.name for p in archivos]
        if archivos:
            self._cargar_modulo(archivos[-1])

    def _cargar_modulo(self, ruta):
        try:
            ruta = Path(ruta)
            nombre = "plugin_pqc_" + ruta.stem
            spec = importlib.util.spec_from_file_location(nombre, str(ruta))
            if spec is None or spec.loader is None:
                return None
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            self._plugin_mod = mod
            self._plugin_ruta = str(ruta)
            return mod
        except Exception:
            self._plugin_mod = None
            return None

    def sesgos(self, contexto: str = "") -> dict:
        """Sesgos que dicta el último plugin autogenerado."""
        mod = self._plugin_mod
        if mod is None or not hasattr(mod, "sesgo"):
            return {}
        out = {}
        for p in PERFILES:
            try:
                out[p] = round(float(mod.sesgo(contexto, p)), 3)
            except Exception:
                pass
        return out

    def resumen_plugin(self) -> dict:
        mod = self._plugin_mod
        if mod is None:
            return {}
        try:
            return dict(mod.resumen())
        except Exception:
            return {}

    # ── generación de un plugin nuevo ──────────────────────────────
    @staticmethod
    def _codigo_fuente(n: int, ts: float, res: dict) -> str:
        sesgos = res.get("sesgos") or {}
        mejores = res.get("mejores_por_contexto") or {}
        lineas = [
            "#!/usr/bin/env python3",
            "# -*- coding: utf-8 -*-",
            f'"""Plugin autogenerado por Quantum Organism (nº {n}).',
            "",
            "Política aprendida del sistema operativo: sesgos por perfil y",
            "mejor perfil por contexto. Se regenera automáticamente; no editar.",
            '"""',
            "",
            f"VERSION = {n}",
            f"GENERADO = {ts:.2f}",
            f"EXPERIENCIAS = {int(res.get('total', 0))}",
            f"RECOMPENSA_MEDIA = {float(res.get('recompensa_media', 0.0))!r}",
            "",
            f"SESGOS = {sesgos!r}",
            "",
            f"MEJOR_POR_CONTEXTO = {mejores!r}",
            "",
            "",
            "def sesgo(contexto: str, perfil: str) -> float:",
            '    """Sesgo aprendido para (contexto, perfil)."""',
            "    base = float(SESGOS.get(perfil, 0.0))",
            "    m = MEJOR_POR_CONTEXTO.get(contexto)",
            '    if m and m.get("perfil") == perfil:',
            "        base += 0.15",
            "    return base",
            "",
            "",
            "def resumen() -> dict:",
            '    return {"version": VERSION, "experiencias": EXPERIENCIAS,',
            '            "recompensa_media": RECOMPENSA_MEDIA, "sesgos": SESGOS,',
            '            "mejor_por_contexto": MEJOR_POR_CONTEXTO}',
            "",
        ]
        return "\n".join(lineas)

    def generar(self, aprendiz: AprendizSO, forzar: bool = False):
        """Si toca, escribe y carga un plugin nuevo con la política aprendida."""
        ahora = time.time()
        if not forzar:
            if aprendiz.total < self.umbral:
                return None
            if (ahora - self.ultimo_ts) < self.intervalo:
                return None
            if aprendiz.total == self._ultimo_total_gen:
                return None
        res = aprendiz.resumen()
        n = len(self.plugins) + 1
        archivo = self.dir / f"plugin_{n:04d}_{int(ahora)}.py"
        fuente = self._codigo_fuente(n, ahora, res)
        compile(fuente, str(archivo), "exec")     # validación sintáctica
        archivo.write_text(fuente, encoding="utf-8")
        sha = hashlib.sha256(fuente.encode()).hexdigest()
        try:
            with open(MANIFEST_PATH, "a", encoding="utf-8") as fh:
                fh.write(json.dumps({
                    "archivo": archivo.name, "sha256": sha,
                    "ts": round(ahora, 2), "experiencias": aprendiz.total,
                    "recompensa_media": res["recompensa_media"],
                }, ensure_ascii=False) + "\n")
        except Exception:
            pass
        mod = self._cargar_modulo(archivo)
        self.plugins.append(archivo.name)
        self.ultimo_ts = ahora
        self._ultimo_total_gen = aprendiz.total
        return {"archivo": archivo.name, "sha256": sha, "ok": mod is not None}


if __name__ == "__main__":
    # Demostración: aprendizaje simulado + autoconstrucción de un plugin
    ap = AprendizSO()
    for i in range(6):
        perfil = "maximo" if i % 2 == 0 else "equilibrio"
        for consc in (0.5, 0.6, 0.7 + 0.02 * i):
            estado = {"procesando": True, "gpu_util": 50, "temp_max": 65,
                      "consc": consc, "plenitud": 0.5 + 0.01 * i, "fitness": 0.5}
            ap.observar(perfil, estado)
            time.sleep(0.001)
        ap._pendiente["ts"] -= 9   # simular paso del tiempo
    print(json.dumps(ap.resumen(), indent=2, ensure_ascii=False))
    con = Autoconstructor()
    r = con.generar(ap, forzar=True)
    print("plugin generado:", r)
    print("sesgos del plugin:", con.sesgos(ap.contexto_actual))
