#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Quantum Organism — Reglas de computación post-cuántica para CPU y GPU (v1.0)
============================================================================

Mientras el organismo está procesando, este motor decide el estado conjunto
CPU+GPU mediante una "superposición" de perfiles candidatos que colapsa al
medir:

  1. SUPERPOSICIÓN   — se evalúan a la vez 3 estados CPU+GPU (máximo,
                       equilibrio, ahorro) con amplitudes calculadas a partir
                       de las métricas del organismo y del sistema.
  2. ENTRELAZAMIENTO — CPU y GPU comparten estado: la carga de la GPU
                       (inferencia) pesa en la medición y ambos se configuran
                       de forma acoplada.
  3. DECOHERENCIA    — si la térmica llega al límite (CPU >= 85 °C o
                       GPU >= 80 °C) la superposición colapsa a "ahorro".
  4. MEDICIÓN        — se elige el perfil de mayor amplitud (argmax).
  5. TÚNEL           — histéresis: solo se cambia de perfil si la mejora
                       supera 0.08, evitando oscilaciones.
  6. SELLO PQC       — cada medición aplicada se firma con ML-DSA-65
                       (Dilithium, NIST FIPS 204) vía OpenSSL 3.5 y se
                       registra para auditoría resistente a ataques cuánticos.

Perfiles (receta CPU+GPU):
  maximo     -> governor performance, EPP performance,
                GPU persistente + relojes 1200-2100 MHz
  equilibrio -> governor powersave,   EPP balance_performance,
                GPU persistente, relojes libres
  ahorro     -> governor powersave,   EPP power/balance_power, relojes libres
"""

from __future__ import annotations

import base64
import hashlib
import json
import math
import os
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

BASE_DIR = Path.home() / ".quantum_organism_os" / "pqc"
PRIV_PATH = BASE_DIR / "ml_dsa_65_priv.pem"
PUB_PATH = BASE_DIR / "ml_dsa_65_pub.pem"
LOG_PATH = BASE_DIR / "reglas_postcuanticas.jsonl"

PERFILES = {
    "maximo": {
        "governor": "performance",
        "epp": "performance",
        "gpu_persistencia": True,
        "gpu_relojes": "1200,2100",
    },
    "equilibrio": {
        "governor": "powersave",
        "epp": "balance_performance",
        "gpu_persistencia": True,
        "gpu_relojes": "libre",
    },
    "ahorro": {
        "governor": "powersave",
        "epp": "power",
        "gpu_persistencia": True,
        "gpu_relojes": "libre",
    },
}

NOMBRES_PERFIL = ["maximo", "equilibrio", "ahorro"]
UMBRAL_TUNEL = 0.08


class SelloPQC:
    """Firma post-cuántica ML-DSA-65 con OpenSSL 3.5 (FIPS 204)."""

    def __init__(self) -> None:
        BASE_DIR.mkdir(parents=True, exist_ok=True)
        self.disponible = self._asegurar_claves()

    @staticmethod
    def _openssl():
        return shutil.which("openssl")

    def _asegurar_claves(self) -> bool:
        try:
            exe = self._openssl()
            if not exe:
                return False
            if not (PRIV_PATH.exists() and PUB_PATH.exists()):
                r = subprocess.run(
                    [exe, "genpkey", "-algorithm", "ML-DSA-65", "-out", str(PRIV_PATH)],
                    capture_output=True, text=True, timeout=20)
                if r.returncode != 0:
                    return False
                r = subprocess.run(
                    [exe, "pkey", "-in", str(PRIV_PATH), "-pubout", "-out", str(PUB_PATH)],
                    capture_output=True, text=True, timeout=20)
                if r.returncode != 0:
                    return False
                try:
                    os.chmod(PRIV_PATH, 0o600)
                except OSError:
                    pass
            return PRIV_PATH.exists() and PUB_PATH.exists()
        except Exception:
            return False

    def firmar(self, mensaje: str) -> dict:
        """Firma el mensaje con ML-DSA-65 y verifica la firma."""
        res = {"algoritmo": "ML-DSA-65", "ok": False, "verificada": False}
        if not self.disponible:
            res["error"] = "openssl/ML-DSA-65 no disponible"
            return res
        try:
            exe = self._openssl()
            tmpdir = tempfile.mkdtemp(prefix="pqc_")
            msg = os.path.join(tmpdir, "msg")
            sig = os.path.join(tmpdir, "sig")
            with open(msg, "wb") as fh:
                fh.write(mensaje.encode("utf-8"))
            r = subprocess.run(
                [exe, "pkeyutl", "-sign", "-inkey", str(PRIV_PATH), "-rawin",
                 "-in", msg, "-out", sig],
                capture_output=True, text=True, timeout=20)
            if r.returncode != 0:
                res["error"] = (r.stderr or "sign falló").strip()[:160]
                shutil.rmtree(tmpdir, ignore_errors=True)
                return res
            v = subprocess.run(
                [exe, "pkeyutl", "-verify", "-pubin", "-inkey", str(PUB_PATH),
                 "-rawin", "-in", msg, "-sigfile", sig],
                capture_output=True, text=True, timeout=20)
            with open(sig, "rb") as fh:
                firma = base64.b64encode(fh.read()).decode("ascii")
            res.update({
                "ok": True,
                "verificada": v.returncode == 0,
                "firma_b64": firma,
                "sha256_mensaje": hashlib.sha256(mensaje.encode("utf-8")).hexdigest(),
            })
            shutil.rmtree(tmpdir, ignore_errors=True)
            return res
        except Exception as exc:
            res["error"] = str(exc)
            return res

    def verificar(self, mensaje: str, firma_b64: str) -> bool:
        """Verifica una firma ML-DSA-65 existente."""
        if not self.disponible or not firma_b64:
            return False
        try:
            exe = self._openssl()
            tmpdir = tempfile.mkdtemp(prefix="pqc_")
            msg = os.path.join(tmpdir, "msg")
            sig = os.path.join(tmpdir, "sig")
            with open(msg, "wb") as fh:
                fh.write(mensaje.encode("utf-8"))
            with open(sig, "wb") as fh:
                fh.write(base64.b64decode(firma_b64))
            v = subprocess.run(
                [exe, "pkeyutl", "-verify", "-pubin", "-inkey", str(PUB_PATH),
                 "-rawin", "-in", msg, "-sigfile", sig],
                capture_output=True, text=True, timeout=20)
            shutil.rmtree(tmpdir, ignore_errors=True)
            return v.returncode == 0
        except Exception:
            return False


class MotorPostCuantico:
    """Reglas post-cuánticas que deciden el estado CPU+GPU mientras se procesa."""

    def __init__(self) -> None:
        self.perfil_actual = None
        self.ultimo: dict = {}
        self.ultimo_sello: dict | None = None
        self.cambio_pendiente = False
        self.sello = SelloPQC()
        # Parámetros experimentables (mejora abierta): umbrales térmicos y rango GPU
        self.umbral_temp_cpu = 85.0
        self.umbral_temp_gpu = 80.0
        self.gpu_rango = "1200,2100" 

    def _receta(self, perfil: str) -> dict:
        """Receta CPU+GPU del perfil con el rango GPU configurado."""
        r = dict(PERFILES.get(perfil, {}))
        if perfil == "maximo":
            r["gpu_relojes"] = str(self.gpu_rango)
        return r

    @staticmethod
    def _softmax(valores: list) -> list:
        m = max(valores)
        exps = [math.exp((v - m) * 2.0) for v in valores]
        total = sum(exps) or 1.0
        return [e / total for e in exps]

    def evaluar(self, metricas_org: dict, conciencia, metricas_sys: dict,
                sesgos: dict | None = None) -> dict:
        """Superpone los perfiles CPU+GPU, aplica las reglas y mide un perfil.

        `sesgos`: preferencias aprendidas {perfil: float} que ajustan las
        amplitudes (AprendizSO / plugins autogenerados).
        """
        r = metricas_sys or {}
        gpu = r.get("gpu") or {}
        temps = r.get("temperaturas_c") or []
        temp_max = max(temps) if temps else 0.0
        temp_gpu = gpu.get("temperatura_c") or 0.0
        util_gpu = gpu.get("utilizacion_pct") or 0.0
        nucleos = max(1, r.get("nucleos") or 1)
        carga = (r.get("loadavg") or (0.0,))[0] / nucleos
        consc = float(getattr(conciencia, "nivel", 0.0) or 0.0)
        coher = float((metricas_org or {}).get("coherencia", 0.0) or 0.0)

        pc = r.get("postcuantica") or {}
        procesando = bool(pc.get("procesando"))
        fuentes = list(pc.get("fuentes") or [])

        # Regla 3: decoherencia térmica -> colapso inmediato a ahorro
        # (umbrales configurables/experimentables por la mejora abierta)
        decoherencia = ((temp_max >= float(self.umbral_temp_cpu))
                        or (temp_gpu >= float(self.umbral_temp_gpu)))
        # Regla 2: entrelazamiento CPU<->GPU (GPU en uso o cómputo en proceso)
        entrelazado = (bool(gpu.get("disponible"))
                       and (util_gpu > 10.0 or procesando or consc >= 0.5))

        # Regla 1: superposición (amplitudes de cada perfil). Mientras hay
        # computación post-cuántica procesándose, el perfil "máximo" gana amplitud.
        u_gpu = min(1.0, float(util_gpu) / 100.0)
        a_max = (0.10 + 0.35 * consc + 0.25 * min(1.0, carga)
                 + 0.15 * u_gpu + 0.10 * coher
                 + (0.55 if procesando else 0.0))
        a_eq = 0.45
        a_ahorro = (0.15 + 0.45 * (1.0 - consc)
                    + 0.25 * (1.0 - min(1.0, carga)) - 0.10 * u_gpu)
        bruto = {"maximo": max(0.0, a_max), "equilibrio": a_eq,
                 "ahorro": max(0.0, a_ahorro)}
        # Aprendizaje del SO: sesgos por perfil aprendidos (si los hay)
        if sesgos and not decoherencia:
            for k in list(bruto.keys()):
                try:
                    bruto[k] = max(0.0, bruto[k] + float(sesgos.get(k, 0.0)))
                except Exception:
                    pass
        if decoherencia:
            bruto = {"maximo": 0.0, "equilibrio": 0.02, "ahorro": 0.98}
        probs = self._softmax([bruto[n] for n in NOMBRES_PERFIL])
        amplitudes = {n: round(p, 3) for n, p in zip(NOMBRES_PERFIL, probs)}
        ganador = max(NOMBRES_PERFIL, key=lambda n: amplitudes[n])

        reglas = ["superposicion"]
        if entrelazado:
            reglas.append("entrelazamiento")
        if decoherencia:
            reglas.append("decoherencia")
        reglas.append("medicion")

        # Regla 5: túnel (histéresis: no cambiar por mejoras pequeñas)
        perfil = ganador
        if (self.perfil_actual and not decoherencia
                and ganador != self.perfil_actual):
            if amplitudes[ganador] - amplitudes[self.perfil_actual] < UMBRAL_TUNEL:
                perfil = self.perfil_actual
            reglas.append("tunel")

        cambio = (perfil != self.perfil_actual)   # incluye la primera medición
        if cambio:
            self.cambio_pendiente = True
        self.perfil_actual = perfil

        resultado = {
            "perfil": perfil,
            "ganador": ganador,
            "cambio": cambio,
            "amplitudes": amplitudes,
            "reglas": reglas,
            "entrelazado": entrelazado,
            "decoherencia": decoherencia,
            "procesando": procesando,
            "fuentes": fuentes[:4],
            "temperatura_cpu_c": round(temp_max, 1),
            "temperatura_gpu_c": round(temp_gpu, 1),
            "carga_nucleo": round(carga, 3),
            "gpu_util_pct": round(util_gpu, 1),
            "receta": self._receta(perfil),
            "sesgos": dict(sesgos) if sesgos else {},
            "sello_pqc": {
                "algoritmo": "ML-DSA-65",
                "disponible": bool(self.sello.disponible),
            },
            "sello": dict(self.ultimo_sello) if self.ultimo_sello else {},
            "t": round(time.time(), 2),
        }
        self.ultimo = resultado
        return resultado

    def sellar(self, resultado: dict, estado_cpu_gpu: dict | None = None) -> dict:
        """Regla 6: firma la medición aplicada con ML-DSA-65 y la registra."""
        mensaje = json.dumps({
            "perfil": resultado.get("perfil"),
            "amplitudes": resultado.get("amplitudes"),
            "reglas": resultado.get("reglas"),
            "estado_cpu_gpu": estado_cpu_gpu or {},
            "t": resultado.get("t"),
        }, sort_keys=True, ensure_ascii=False)
        firma = self.sello.firmar(mensaje)
        registro = {
            "ts": round(time.time(), 2),
            "perfil": resultado.get("perfil"),
            "amplitudes": resultado.get("amplitudes"),
            "reglas": resultado.get("reglas"),
            "estado_cpu_gpu": estado_cpu_gpu or {},
            "algoritmo": firma.get("algoritmo"),
            "verificada": firma.get("verificada"),
            "sha256_mensaje": firma.get("sha256_mensaje"),
            "firma_b64": firma.get("firma_b64"),
        }
        try:
            with open(LOG_PATH, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(registro, ensure_ascii=False) + "\n")
        except Exception:
            pass
        self.cambio_pendiente = False
        self.ultimo_sello = {
            "algoritmo": firma.get("algoritmo"),
            "verificada": firma.get("verificada"),
            "sha256_mensaje": firma.get("sha256_mensaje"),
            "ts": round(time.time(), 2),
        }
        self.ultimo["sello"] = dict(self.ultimo_sello)
        return registro


if __name__ == "__main__":
    # Pequeña demo de las reglas con métricas reales del sistema
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from quantum_organism import ConfigOrganismo, QuantumOrganism

    cfg = ConfigOrganismo(semilla=12345, n_inicial=50, max_celulas=200, energia_inicial=0.9)
    org = QuantumOrganism(cfg)
    for _ in range(1500):
        org.paso(cfg.dt_max)
    motor = MotorPostCuantico()
    r = org.os_optimization.leer_metricas_reales()
    res = motor.evaluar(org.metricas(), org.consciousness.estado, r)
    print(json.dumps(res, indent=2, ensure_ascii=False))
    reg = motor.sellar(res, {"governor": r.get("governor"), "epp": r.get("epp")})
    print("Sello ML-DSA-65 verificada:", reg.get("verificada"),
          "| firma (b64) primeros 60:", (reg.get("firma_b64") or "")[:60])
