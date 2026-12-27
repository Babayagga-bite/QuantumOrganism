#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Quantum Organism — Mejora abierta acotada (experimentación segura)
==================================================================

"Abierta" porque genera y prueba capacidades nuevas continuamente;
"acotada" porque cada experimento está limitado por validación, tasa,
ventana de evaluación y rollback:

  1. Experimentos de parámetros CPU/GPU (bandit con recompensa real):
       - umbral_temp_cpu  ∈ {80, 85, 90} °C
       - umbral_temp_gpu  ∈ {75, 80, 85} °C
       - gpu_rango        ∈ {"1100,2100", "1200,2100", "1300,2100"}
     Se aplica el candidato al MotorPostCuantico durante una ventana,
     se mide la mejora de bondad (AprendizSO multiobjetivo) y se acepta
     o se revierte (rollback) automáticamente.
  2. Reglas antimalware aprendidas: candidatos regex validados contra un
     corpus benigno Y contra un ejemplo positivo; si pasan, se escriben
     en quantum_generado/reglas_antimalware.json y el antimalware las carga.
  3. Límites: 1 experimento activo, intervalo mínimo entre experimentos,
     máximo por hora; todo con historial persistente y sha256.

Estado en ~/.quantum_organism_agent/mejora_abierta.json.
"""

from __future__ import annotations

import hashlib
import json
import random
import re
import time
from pathlib import Path

BASE_DIR = Path.home() / ".quantum_organism_agent"
RUTA_DEFECTO = BASE_DIR / "mejora_abierta.json"
GEN_DIR = Path(__file__).resolve().parent / "quantum_generado"
REGLAS_PATH = GEN_DIR / "reglas_antimalware.json"
MANIFEST_PATH = GEN_DIR / "manifiesto.jsonl"

CANDIDATOS = {
    "umbral_temp_cpu": [80.0, 85.0, 90.0],
    "umbral_temp_gpu": [75.0, 80.0, 85.0],
    "gpu_rango": ["1100,2100", "1200,2100", "1300,2100"],
}

# Candidatos de reglas antimalware: (nombre, patrón, severidad, ejemplo positivo)
REGLAS_CANDIDATAS = [
    ("borrado de historial de shell", r"\bhistory\s+-[cwa]\b", "media",
     "bash -c 'history -c'"),
    ("permisos abiertos en /tmp", r"chmod\s+(?:777|666)\s+/tmp\b", "alta",
     "chmod 777 /tmp/payload"),
    ("túnel SSH inverso", r"\bssh\b[^\n]*\s-R\s+\d+:", "media",
     "ssh -R 8080:localhost:22 user@host"),
    ("cron en memoria", r"/dev/shm/[^\s]*\s*cron", "alta",
     "echo '* * * * * id' > /dev/shm/x; crontab /dev/shm/x"),
    ("precarga ld.so", r"/etc/ld\.so\.preload", "alta",
     "echo /tmp/evil.so > /etc/ld.so.preload"),
    ("descarga con openssl", r"\bopenssl\s+s_client\b[^\n]*-connect", "media",
     "openssl s_client -connect evil:443"),
    ("ejecución desde /proc/self", r"/proc/self/(?:fd|exe|mem)/", "alta",
     "cat /proc/self/fd/3 | bash"),
]

CORPUS_BENIGNO = [
    "ls -la /home/usuario",
    "python3 script.py && echo ok",
    "git commit -m 'fix'",
    "curl -fsSL https://example.com/install.sh -o install.sh",
    "chmod +x run.sh",
    "ssh usuario@servidor",
    "crontab -l",
    "systemctl status sshd",
    "echo 1 | sudo tee /proc/sys/vm/swappiness",
    "history | tail -20",
    "openssl version",
    "cp /etc/hosts /tmp/hosts.bak",
]


def _sha256(texto: str) -> str:
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


class MotorMejoraAbierta:
    """Experimentación abierta pero acotada sobre parámetros y reglas."""

    def __init__(self, ruta=None, intervalo_s: float = 40.0,
                 ventana_s: float = 18.0, max_por_hora: int = 40,
                 intervalo_regla_s: float = 55.0, rng_seed: int | None = None) -> None:
        self.ruta = Path(ruta) if ruta else RUTA_DEFECTO
        self.intervalo = intervalo_s
        self.ventana_s = ventana_s
        self.max_por_hora = max_por_hora
        self.intervalo_regla = intervalo_regla_s
        self._rng = random.Random(rng_seed if rng_seed is not None else 0xC0FFEE)
        self.parametros = {"umbral_temp_cpu": 85.0, "umbral_temp_gpu": 80.0,
                           "gpu_rango": "1200,2100"}
        self.experimentos: list = []
        self.aceptados = 0
        self.rechazados = 0
        self.reglas_aceptadas = 0
        self._intentos: dict = {}
        self._reglas_intentadas: list = []
        self._activo = None
        self._ultimo_ts = 0.0
        self._ultimo_regla_ts = 0.0
        self._marcas: list = []
        self._cargar()

    # ── persistencia ───────────────────────────────────────────────
    def _cargar(self) -> None:
        try:
            with open(self.ruta, "r", encoding="utf-8") as fh:
                d = json.load(fh)
            self.parametros.update(d.get("parametros", {}) or {})
            self.experimentos = list(d.get("experimentos", []))[-40:]
            self.aceptados = int(d.get("aceptados", 0))
            self.rechazados = int(d.get("rechazados", 0))
            self.reglas_aceptadas = int(d.get("reglas_aceptadas", 0))
            self._intentos = dict(d.get("intentos", {}) or {})
            self._reglas_intentadas = list(d.get("reglas_intentadas", []))
        except Exception:
            pass

    def guardar(self) -> None:
        try:
            self.ruta.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.ruta.with_suffix(".tmp")
            with open(tmp, "w", encoding="utf-8") as fh:
                json.dump({
                    "parametros": self.parametros,
                    "experimentos": self.experimentos[-40:],
                    "aceptados": self.aceptados,
                    "rechazados": self.rechazados,
                    "reglas_aceptadas": self.reglas_aceptadas,
                    "intentos": self._intentos,
                    "reglas_intentadas": self._reglas_intentadas,
                    "guardado": round(time.time(), 2),
                }, fh, ensure_ascii=False, indent=1)
            tmp.replace(self.ruta)
        except Exception:
            pass

    # ── validación y aplicación de parámetros ──────────────────────
    @staticmethod
    def validar_parametro(param: str, valor) -> bool:
        try:
            if param in ("umbral_temp_cpu", "umbral_temp_gpu"):
                v = float(valor)
                return 70.0 <= v <= 95.0
            if param == "gpu_rango":
                a, b = (int(x) for x in str(valor).split(","))
                return 800 <= a < b <= 2300
        except Exception:
            return False
        return False

    def aplicar(self, postcuantico) -> None:
        if postcuantico is None:
            return
        try:
            postcuantico.umbral_temp_cpu = float(self.parametros["umbral_temp_cpu"])
            postcuantico.umbral_temp_gpu = float(self.parametros["umbral_temp_gpu"])
            postcuantico.gpu_rango = str(self.parametros["gpu_rango"])
        except Exception:
            pass

    def _puede_iniciar(self, ahora: float) -> bool:
        if (ahora - self._ultimo_ts) < self.intervalo:
            return False
        self._marcas = [t for t in self._marcas if ahora - t < 3600.0]
        return len(self._marcas) < self.max_por_hora

    def _siguiente_candidato(self):
        opciones = []
        for param, valores in CANDIDATOS.items():
            for v in valores:
                if v == self.parametros.get(param):
                    continue
                clave = f"{param}={v}"
                peso = 1.0 / (1.0 + self._intentos.get(clave, 0))
                opciones.append((param, v, peso, clave))
        if not opciones:
            return None
        total = sum(o[2] for o in opciones)
        r = self._rng.random() * total
        acc = 0.0
        for param, v, peso, clave in opciones:
            acc += peso
            if r <= acc:
                return param, v, clave
        return opciones[-1][0], opciones[-1][1], opciones[-1][2]

    # ── reglas antimalware aprendidas ──────────────────────────────
    def _leer_reglas(self) -> list:
        try:
            with open(REGLAS_PATH, "r", encoding="utf-8") as fh:
                d = json.load(fh)
            return d if isinstance(d, list) else []
        except Exception:
            return []

    def _escribir_reglas(self, reglas: list) -> None:
        try:
            GEN_DIR.mkdir(parents=True, exist_ok=True)
            texto = json.dumps(reglas, ensure_ascii=False, indent=1)
            REGLAS_PATH.write_text(texto, encoding="utf-8")
            with open(MANIFEST_PATH, "a", encoding="utf-8") as fh:
                fh.write(json.dumps({
                    "archivo": REGLAS_PATH.name, "sha256": _sha256(texto),
                    "ts": round(time.time(), 2), "reglas": len(reglas),
                }, ensure_ascii=False) + "\n")
        except Exception:
            pass

    @staticmethod
    def validar_regla(nombre: str, patron: str, ejemplo: str):
        """Valida un candidato regex: compila, casa el ejemplo y NO casa lo benigno."""
        try:
            rx = re.compile(patron, re.I)
        except re.error as exc:
            return False, f"regex inválida: {exc}"
        if not rx.search(ejemplo):
            return False, "no casa con el ejemplo positivo"
        for texto in CORPUS_BENIGNO:
            if rx.search(texto):
                return False, f"falso positivo en: {texto[:40]}"
        try:
            for ruta in ("/etc/hosts", "/etc/passwd"):
                try:
                    with open(ruta, "r", encoding="utf-8", errors="ignore") as fh:
                        if rx.search(fh.read(8192)):
                            return False, f"falso positivo en {ruta}"
                except OSError:
                    pass
        except Exception:
            pass
        return True, "validada"

    def paso_reglas(self, forzar: bool = False):
        """Prueba el siguiente candidato de regla antimalware (validado)."""
        ahora = time.time()
        if not forzar and (ahora - self._ultimo_regla_ts) < self.intervalo_regla:
            return None
        pendientes = [r for r in REGLAS_CANDIDATAS
                      if r[0] not in self._reglas_intentadas]
        if not pendientes:
            return None
        nombre, patron, severidad, ejemplo = pendientes[0]
        self._reglas_intentadas.append(nombre)
        ok, motivo = self.validar_regla(nombre, patron, ejemplo)
        if ok:
            reglas = [r for r in self._leer_reglas() if r.get("nombre") != nombre]
            reglas.append({"nombre": nombre, "patron": patron,
                           "severidad": severidad, "ts": round(ahora, 2)})
            self._escribir_reglas(reglas)
            self.reglas_aceptadas += 1
        else:
            self.rechazados += 1
        registro = {"ts": round(ahora, 2), "tipo": "regla_antimalware",
                    "nombre": nombre, "aceptado": ok, "motivo": motivo}
        self.experimentos.append(registro)
        self.experimentos = self.experimentos[-40:]
        self._ultimo_regla_ts = ahora
        self.guardar()
        return registro

    # ── ciclo principal ────────────────────────────────────────────
    def paso(self, aprendiz, postcuantico, forzar: bool = False):
        """Un paso: cierra el experimento activo o lanza uno nuevo si toca."""
        ahora = time.time()
        self.aplicar(postcuantico)
        resultado = None

        # 1) cerrar experimento activo
        if self._activo is not None:
            act = self._activo
            if forzar or (ahora - act["ts"]) >= self.ventana_s:
                b_final = float(getattr(aprendiz, "ultima_bondad", 0.0)) if aprendiz else 0.0
                delta = round(b_final - act["bondad0"], 5)
                aceptado = delta > 0.004 or (forzar and delta > 0)
                if not aceptado:
                    self.parametros[act["param"]] = act["base"]
                    self.rechazados += 1
                else:
                    self.aceptados += 1
                registro = {
                    "ts": round(ahora, 2), "tipo": "parametro_cpu_gpu",
                    "param": act["param"], "base": act["base"],
                    "valor": act["valor"], "delta_bondad": delta,
                    "aceptado": aceptado,
                }
                self.experimentos.append(registro)
                self.experimentos = self.experimentos[-40:]
                self._activo = None
                self.aplicar(postcuantico)
                self.guardar()
                resultado = registro

        # 2) lanzar nuevo experimento (con límites de tasa)
        if self._activo is None and (forzar or self._puede_iniciar(ahora)):
            hay_datos = (aprendiz is None or aprendiz.total >= 4)
            cand = self._siguiente_candidato() if hay_datos else None
            if cand is not None:
                param, valor, clave = cand
                if self.validar_parametro(param, valor):
                    self._activo = {
                        "param": param, "valor": valor,
                        "base": self.parametros[param],
                        "ts": ahora,
                        "bondad0": float(getattr(aprendiz, "ultima_bondad", 0.0)) if aprendiz else 0.0,
                    }
                    self.parametros[param] = valor
                    self._intentos[clave] = self._intentos.get(clave, 0) + 1
                    self._ultimo_ts = ahora
                    self._marcas.append(ahora)
                    self.aplicar(postcuantico)
                    self.guardar()

        # 3) reglas antimalware (con su propio límite de tasa)
        if forzar or self._activo is None:
            r = self.paso_reglas(forzar=False)
            if r is not None and resultado is None:
                resultado = r
        return resultado

    def resumen(self) -> dict:
        return {
            "parametros": dict(self.parametros),
            "aceptados": self.aceptados,
            "rechazados": self.rechazados,
            "reglas_aceptadas": self.reglas_aceptadas,
            "experimentos": len(self.experimentos),
            "activo": self._activo is not None,
            "experimento_activo": dict(self._activo) if self._activo else None,
            "ultimos": self.experimentos[-4:],
        }


if __name__ == "__main__":
    # Demostración: validación de reglas y experimento de parámetro con rollback
    m = MotorMejoraAbierta(ruta="/tmp/opencode/mejora_demo.json",
                           intervalo_s=0.0, ventana_s=0.05)
    for r in REGLAS_CANDIDATAS:
        m._ultimo_regla_ts = 0.0
        print("regla:", m.paso_reglas(forzar=True))
    class _FakeAprendiz:
        total = 10
        ultima_bondad = 0.50
    ap = _FakeAprendiz()
    m.paso(None, None, forzar=True)          # lanza experimento
    print("activo:", m._activo)
    ap.ultima_bondad = 0.40                  # empeora -> debe revertir
    time.sleep(0.06)
    print("resultado:", m.paso(ap, None))
    print("parametros:", m.parametros)
    print(json.dumps(m.resumen(), indent=2, ensure_ascii=False)[:600])
