#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Quantum Organism — Encarnación en el sistema operativo + modelo del mundo
=========================================================================

1. PercepcionSO: "sentidos" reales del SO (carga, memoria, disco, térmica,
   GPU NVIDIA, nº de procesos, conexiones, ventanas abiertas, amenazas,
   hora del día) normalizados a un vector de 12 dimensiones.
2. ModeloMundo: red neuronal recurrente (Elman) pequeña (12+3 -> 12 ocultas
   -> 12) entrenada EN LÍNEA para predecir la siguiente percepción a partir
   de la percepción actual y la acción aplicada (perfil CPU+GPU). Su error
   de predicción es la "sorpresa".
3. Encarnacion: une ambos; cada paso devuelve percepción + sorpresa +
   predicción y persiste los pesos en ~/.quantum_organism_agent/mundo.json.

Es un mecanismo de cognición simulada/embodied, no consciencia real.
"""

from __future__ import annotations

import json
import os
import subprocess
import time
from collections import deque
from pathlib import Path

import numpy as np

BASE_DIR = Path.home() / ".quantum_organism_agent"
MUNDO_PATH = BASE_DIR / "mundo.json"
N_FEATURES = 12
N_ACCIONES = 3
ACCIONES = ("maximo", "equilibrio", "ahorro")
N_OCULTAS = 12


class PercepcionSO:
    """Lee el estado real del sistema operativo como vector de sentidos."""

    @staticmethod
    def _leer_archivo(ruta: str):
        try:
            with open(ruta, "r", encoding="utf-8", errors="ignore") as fh:
                return fh.read().strip()
        except Exception:
            return None

    def leer(self, amenazas: int = 0) -> tuple:
        """Devuelve (crudo: dict, features: np.array(12))."""
        crudo: dict = {}
        # carga
        try:
            carga = os.getloadavg()[0] / max(1, os.cpu_count() or 1)
        except Exception:
            carga = 0.0
        crudo["carga"] = round(carga, 3)
        # memoria
        mem_libre = 0.5
        try:
            with open("/proc/meminfo", "r", encoding="utf-8") as fh:
                mi = {}
                for linea in fh:
                    p = linea.split()
                    if len(p) >= 2 and p[0].endswith(":"):
                        mi[p[0][:-1]] = float(p[1])
            if mi.get("MemTotal"):
                mem_libre = mi.get("MemAvailable", mi.get("MemFree", 0.0)) / mi["MemTotal"]
        except Exception:
            pass
        crudo["memoria_libre"] = round(mem_libre, 3)
        # disco
        disc_libre = 1.0
        try:
            import shutil
            uso = shutil.disk_usage("/")
            if uso.total:
                disc_libre = uso.free / uso.total
        except Exception:
            pass
        crudo["disco_libre"] = round(disc_libre, 3)
        # térmica
        temp_max = 0.0
        try:
            import glob
            for r in sorted(glob.glob("/sys/class/thermal/thermal_zone*/temp")):
                v = self._leer_archivo(r)
                if v:
                    try:
                        t = float(v) / 1000.0
                        if 0 < t < 150:
                            temp_max = max(temp_max, t)
                    except ValueError:
                        pass
        except Exception:
            pass
        crudo["temp_max_c"] = round(temp_max, 1)
        # GPU
        gpu_util, gpu_temp = 0.0, 0.0
        try:
            res = subprocess.run(
                ["nvidia-smi", "--query-gpu=utilization.gpu,temperature.gpu",
                 "--format=csv,noheader,nounits"],
                capture_output=True, text=True, timeout=2)
            if res.returncode == 0 and res.stdout.strip():
                p = [x.strip() for x in res.stdout.strip().splitlines()[0].split(",")]
                gpu_util = float(p[0]) / 100.0
                gpu_temp = float(p[1])
        except Exception:
            pass
        crudo["gpu_util"] = round(gpu_util, 3)
        crudo["gpu_temp_c"] = round(gpu_temp, 1)
        # procesos
        n_proc = 0
        try:
            n_proc = sum(1 for p in os.listdir("/proc") if p.isdigit())
        except Exception:
            pass
        crudo["procesos"] = n_proc
        # conexiones TCP
        n_conn = 0
        try:
            for archivo in ("/proc/net/tcp", "/proc/net/tcp6"):
                try:
                    with open(archivo, "r", encoding="utf-8") as fh:
                        n_conn += max(0, sum(1 for _ in fh) - 1)
                except OSError:
                    pass
        except Exception:
            pass
        crudo["conexiones"] = n_conn
        # ventanas (wmctrl)
        n_vent = 0
        try:
            res = subprocess.run(["wmctrl", "-l"], capture_output=True, text=True, timeout=1)
            if res.returncode == 0:
                n_vent = len([l for l in res.stdout.splitlines() if l.strip()])
        except Exception:
            pass
        crudo["ventanas"] = n_vent
        crudo["amenazas"] = int(amenazas)
        # hora del día (cíclica)
        lt = time.localtime()
        hora = lt.tm_hour + lt.tm_min / 60.0
        hora_sin = (np.sin(2 * np.pi * hora / 24.0) + 1.0) / 2.0
        hora_cos = (np.cos(2 * np.pi * hora / 24.0) + 1.0) / 2.0
        crudo["hora"] = round(hora, 2)

        feats = np.array([
            min(1.0, max(0.0, carga)),
            min(1.0, max(0.0, mem_libre)),
            min(1.0, max(0.0, disc_libre)),
            min(1.0, max(0.0, temp_max / 100.0)),
            min(1.0, max(0.0, gpu_util)),
            min(1.0, max(0.0, gpu_temp / 100.0)),
            min(1.0, n_proc / 1000.0),
            min(1.0, n_conn / 200.0),
            min(1.0, n_vent / 50.0),
            min(1.0, max(0.0, amenazas / 3.0)),
            float(hora_sin),
            float(hora_cos),
        ], dtype=float)
        return crudo, feats


class ModeloMundo:
    """RNN de Elman (12+3 -> 12 -> 12) entrenada en línea con BPTT-1."""

    # medias típicas de las 12 features (buen punto de partida para bout)
    _MEDIA_FEATURES = np.array([0.30, 0.50, 0.35, 0.80, 0.50, 0.60,
                                0.40, 0.40, 0.20, 0.05, 0.50, 0.50])

    def __init__(self, ruta=None, lr: float = 0.08) -> None:
        self.ruta = Path(ruta) if ruta else MUNDO_PATH
        self.lr = lr
        self.entrada = N_FEATURES + N_ACCIONES
        rng = np.random.default_rng(12345)
        self.Wxh = rng.normal(0, 0.1, (N_OCULTAS, self.entrada))
        self.Whh = rng.normal(0, 0.1, (N_OCULTAS, N_OCULTAS))
        self.bh = np.zeros(N_OCULTAS)
        self.Wout = rng.normal(0, 0.1, (N_FEATURES, N_OCULTAS))
        self.bout = self._MEDIA_FEATURES.copy()
        self.h = np.zeros(N_OCULTAS)
        self.error_medio = 0.0
        self.pasos = 0
        self._prev = None   # (x, h_prev, pred)
        self.ultimo_error = None
        self.ultima_sorpresa = 0.0
        self._cargar()

    # ── persistencia ───────────────────────────────────────────────
    def _cargar(self) -> None:
        try:
            with open(self.ruta, "r", encoding="utf-8") as fh:
                d = json.load(fh)
            self.Wxh = np.array(d["Wxh"], dtype=float)
            self.Whh = np.array(d["Whh"], dtype=float)
            self.bh = np.array(d["bh"], dtype=float)
            self.Wout = np.array(d["Wout"], dtype=float)
            self.bout = np.array(d["bout"], dtype=float)
            self.h = np.array(d.get("h", [0.0] * N_OCULTAS), dtype=float)
            self.error_medio = float(d.get("error_medio", 0.0))
            self.pasos = int(d.get("pasos", 0))
        except Exception:
            pass

    def guardar(self) -> None:
        try:
            self.ruta.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.ruta.with_suffix(".tmp")
            with open(tmp, "w", encoding="utf-8") as fh:
                json.dump({
                    "Wxh": self.Wxh.tolist(), "Whh": self.Whh.tolist(),
                    "bh": self.bh.tolist(), "Wout": self.Wout.tolist(),
                    "bout": self.bout.tolist(), "h": self.h.tolist(),
                    "error_medio": round(self.error_medio, 6),
                    "pasos": self.pasos, "guardado": round(time.time(), 2),
                }, fh)
            tmp.replace(self.ruta)
        except Exception:
            pass

    # ── forward / aprendizaje ──────────────────────────────────────
    def _forward(self, x: np.ndarray, h_prev: np.ndarray):
        h = np.tanh(self.Wxh @ x + self.Whh @ h_prev + self.bh)
        y = self.Wout @ h + self.bout
        return h, y

    def paso(self, features: np.ndarray, accion_idx: int) -> dict:
        """Un paso: mide sorpresa respecto a la predicción previa, entrena
        el RNN con el error y predice la próxima percepción."""
        x = np.concatenate([np.asarray(features, dtype=float),
                            np.eye(N_ACCIONES)[accion_idx]])
        y_real = np.asarray(features, dtype=float)

        # 1) error de predicción anterior + entrenamiento BPTT-1
        if self._prev is not None:
            x_prev, h_prev, _pred = self._prev
            h_t, y_pred = self._forward(x_prev, h_prev)
            err = y_pred - y_real
            self.ultimo_error = float(np.mean(err ** 2))
            self.ultima_sorpresa = float(np.sqrt(self.ultimo_error))
            self.error_medio += 0.1 * (self.ultimo_error - self.error_medio)
            # gradientes (MSE sin normalizar; recorte a [-1, 1])
            dWout = np.outer(err, h_t)
            dbout = err
            dh = (self.Wout.T @ err) * (1.0 - h_t ** 2)
            dWxh = np.outer(dh, x_prev)
            dWhh = np.outer(dh, h_prev)
            dbh = dh
            for g in (dWout, dbout, dh, dWxh, dWhh, dbh):
                np.clip(g, -1.0, 1.0, out=g)
            self.Wout -= self.lr * dWout
            self.bout -= self.lr * dbout
            self.Wxh -= self.lr * dWxh
            self.Whh -= self.lr * dWhh
            self.bh -= self.lr * dbh
            self.h = h_t

        # 2) predecir la próxima percepción con la acción actual
        h_prev = self.h
        h_t, y_next = self._forward(x, h_prev)
        self._prev = (x, h_prev, y_next)
        self.pasos += 1
        if self.pasos % 20 == 0:
            self.guardar()
        return {
            "sorpresa": round(self.ultima_sorpresa, 4),
            "error_cuadratico": None if self.ultimo_error is None else round(self.ultimo_error, 5),
            "error_medio": round(self.error_medio, 5),
            "pasos": self.pasos,
            "prediccion_siguiente": [round(float(v), 3) for v in y_next],
            "accion": ACCIONES[accion_idx],
        }

    def resumen(self) -> dict:
        return {
            "tipo": "RNN Elman 15->12->12 (aprendizaje en línea BPTT-1)",
            "pasos": self.pasos,
            "error_medio": round(self.error_medio, 5),
            "ultima_sorpresa": round(self.ultima_sorpresa, 4),
            "prediccion_siguiente": ([round(float(v), 3) for v in self._prev[2]]
                                     if self._prev is not None else None),
        }


class Encarnacion:
    """Percepción del SO + modelo del mundo: el organismo 'siente' el sistema."""

    def __init__(self, ruta_mundo=None) -> None:
        self.percepcion = PercepcionSO()
        self.mundo = ModeloMundo(ruta=ruta_mundo)
        self.ultima: dict = {}
        self.historial: deque = deque(maxlen=24)

    def paso(self, amenazas: int = 0, perfil: str = "equilibrio") -> dict:
        crudo, feats = self.percepcion.leer(amenazas)
        accion_idx = ACCIONES.index(perfil) if perfil in ACCIONES else 1
        mundo = self.mundo.paso(feats, accion_idx)
        self.ultima = {
            "ts": round(time.time(), 2),
            "sentidos": crudo,
            "mundo": mundo,
            "accion": perfil,
        }
        self.historial.append(self.ultima)
        return self.ultima

    def resumen(self) -> dict:
        return {
            "sentidos": self.ultima.get("sentidos", {}),
            "mundo": self.mundo.resumen(),
            "pasos": len(self.historial),
            "ultima": self.ultima.get("ts"),
        }


if __name__ == "__main__":
    enc = Encarnacion(ruta_mundo="/tmp/opencode/mundo_demo.json")
    for i in range(6):
        r = enc.paso(amenazas=0, perfil="maximo")
        print(f"paso {i+1}: sorpresa={r['mundo']['sorpresa']} error_medio={r['mundo']['error_medio']}")
        time.sleep(0.05)
    print(json.dumps(enc.resumen(), indent=2, ensure_ascii=False))
