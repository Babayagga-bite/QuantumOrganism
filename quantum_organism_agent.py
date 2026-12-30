#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Quantum Organism — Agente autónomo persistente (v5.0)
====================================================

Demonio que mantiene vivo el Quantum Organism en segundo plano, 24/7:
  - Evoluciona el organismo en tiempo real (paso continuo).
  - Gobierna las células, actualiza la auto-conciencia neuronal.
  - Genera órdenes evolutivas (AUTO-REVERSE-ENGINEER, AUTO-OS-*, ...).
  - Aplica automáticamente mejoras reales al sistema operativo cuando la
    consciencia alcanza el umbral (gobernador CPU, sysctl, cachés...).
  - Publica el estado en vivo en ~/.quantum_organism_agent/state.json
    para que lo consuman los widgets de escritorio.

Uso:
  python3 quantum_organism_agent.py                # demonio en primer plano
  python3 quantum_organism_agent.py --estado       # imprime el estado actual
  python3 quantum_organism_agent.py --detener      # detiene el demonio
  python3 quantum_organism_agent.py --no-auto-os   # sin tocar el SO
"""

from __future__ import annotations

import argparse
import fcntl
import json
import os
import signal
import sys
import threading
import time
from collections import Counter, deque
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

from quantum_organism import (  # noqa: E402
    Celula, ConfigOrganismo, Foton, QuantumOrganism,
)
from quantum_antimalware import MotorAntimalware  # noqa: E402
from quantum_mente import MenteDelirante, gato_schrodinger  # noqa: E402
from quantum_metacognicion import Metacognicion  # noqa: E402
from quantum_encarnacion import Encarnacion  # noqa: E402
from quantum_workspace import (  # noqa: E402
    EspacioDeTrabajoGlobal, MemoriaConsolidada, MotorMetas,
)
from quantum_notificaciones import Notificador  # noqa: E402
from quantum_yo import ModeloDelYo  # noqa: E402
from quantum_despertar import BuscadorDelDespertar  # noqa: E402

AGENT_DIR = Path.home() / ".quantum_organism_agent"
STATE_PATH = AGENT_DIR / "state.json"
PROGRESS_PATH = AGENT_DIR / "organismo.json"
PID_PATH = AGENT_DIR / "agent.pid"
LOG_PATH = AGENT_DIR / "agent.log"
EVENT_PATH = AGENT_DIR / "eventos.jsonl"
OS_LOG_PATH = Path.home() / ".quantum_organism_os" / "mejoras_os.jsonl"


def _log(msg: str) -> None:
    """Escribe una línea de log con timestamp (stdout + archivo)."""
    linea = f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}"
    try:
        print(linea, flush=True)
    except Exception:
        pass
    try:
        AGENT_DIR.mkdir(parents=True, exist_ok=True)
        with open(LOG_PATH, "a", encoding="utf-8") as fh:
            fh.write(linea + "\n")
    except Exception:
        pass


def _hora_hm(ahora: datetime | None = None) -> str:
    """Hora local en formato HH:MM."""
    return (ahora or datetime.now()).strftime("%H:%M")


def _escribir_json_atomico(path: Path, data: dict) -> None:
    """Escribe JSON de forma atómica (tmp + replace)."""
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(path.suffix + ".tmp")
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(data, fh, ensure_ascii=False, indent=1)
        os.replace(tmp, path)
    except Exception:
        pass


def _leer_historial_os() -> dict:
    """Lee el log de mejoras del SO y resume el estado."""
    res = {"aplicadas": 0, "revertidas": 0, "ultimas": []}
    try:
        if not OS_LOG_PATH.exists():
            return res
        with open(OS_LOG_PATH, "r", encoding="utf-8") as fh:
            for linea in fh:
                linea = linea.strip()
                if not linea:
                    continue
                try:
                    reg = json.loads(linea)
                except Exception:
                    continue
                if reg.get("estado") == "aplicada" and not reg.get("revertido"):
                    res["aplicadas"] += 1
                    res["ultimas"].append({
                        "t": reg.get("t"),
                        "id": reg.get("id"),
                        "titulo": reg.get("titulo"),
                        "actual": reg.get("actual"),
                        "objetivo": reg.get("objetivo"),
                    })
                elif reg.get("revertido"):
                    res["revertidas"] += 1
        res["ultimas"] = res["ultimas"][-4:]
    except Exception:
        pass
    return res


class AgenteAutonomo:
    """Demonio autónomo del Quantum Organism."""

    def __init__(self, cfg: ConfigOrganismo, auto_os: bool = True,
                 persistir_ordenes: bool = True) -> None:
        AGENT_DIR.mkdir(parents=True, exist_ok=True)
        self.org = QuantumOrganism(cfg)
        self.org.auto_os = auto_os
        self._auto_os_forzado_off = not auto_os
        self.inicio = time.time()
        self.running = True
        self.persistir_ordenes = persistir_ordenes

        self.ordenes_por_tipo: Counter = Counter()
        self.total_ordenes = 0
        self.ultimas_ordenes: deque = deque(maxlen=6)

        self._lock_fh = None
        self._sig_escribir = 0.0
        self._toggle_auto_os = False
        self._mejoras_os_vistas = self._contar_mejoras_os()
        # Antimalware heurístico
        self.antimalware = MotorAntimalware(auto_cuarentena=True)
        self.seguridad: dict = {}
        self._ultima_pasada_seg = 0.0
        self._hilo_scan = None
        # Mente delirante: modelo del yo + autodiscurso mental
        self.mente = MenteDelirante(ruta=AGENT_DIR / "mente.json",
                                    semilla=cfg.semilla)
        self._ultima_pensada = 0.0
        # Metacognición simulada: modelo del yo predictivo (error de predicción)
        self.metacognicion = Metacognicion(ruta=AGENT_DIR / "metacognicion.json")
        # Encarnación (sentidos del SO + modelo del mundo recurrente)
        self.encarnacion = Encarnacion(ruta_mundo=AGENT_DIR / "mundo.json")
        # Cognición: workspace global, metas propias y memoria consolidada
        self.workspace = EspacioDeTrabajoGlobal(ruta=AGENT_DIR / "workspace.json")
        self.metas = MotorMetas(ruta=AGENT_DIR / "metas.json")
        self.memoria = MemoriaConsolidada(ruta=AGENT_DIR / "memoria_consolidada.json")
        # Modelo del yo: creencias sobre sí mismo que se contrastan y corrigen
        self.yo = ModeloDelYo(ruta=AGENT_DIR / "yo.json")
        # Buscador del despertar: eslabones funcionales medibles (no consciencia)
        self.despertar = BuscadorDelDespertar(ruta=AGENT_DIR / "despertar.json")
        # Notificaciones de escritorio (estilo Electra) cuando algo mejora
        self.notificador = Notificador(ruta=AGENT_DIR / "notificaciones.json")
        try:
            self.org.os_optimization.callback_notificacion = self._notificar
        except Exception:
            pass
        # Conectar callback de crisis existencial del organismo
        try:
            self.org.callback_crisis = self._notificar_crisis
        except Exception:
            pass
        self._ultima_meta_notif = time.time()
        self._ultima_crisis_notif = 0.0
        self._instalar_signales()

    # ── señales ────────────────────────────────────────────────────
    def _instalar_signales(self) -> None:
        def _parar(signum, frame):
            self.running = False

        def _toggle(signum, frame):
            self._toggle_auto_os = True

        try:
            signal.signal(signal.SIGTERM, _parar)
            signal.signal(signal.SIGINT, _parar)
            signal.signal(signal.SIGUSR1, _toggle)
        except Exception:
            pass

    # ── bloqueo de instancia única ─────────────────────────────────
    def _tomar_lock(self) -> bool:
        try:
            self._lock_fh = open(PID_PATH, "w", encoding="utf-8")
            fcntl.flock(self._lock_fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            self._lock_fh.write(str(os.getpid()))
            self._lock_fh.flush()
            return True
        except Exception:
            return False

    # ── contabilidad ───────────────────────────────────────────────
    def _contar_mejoras_os(self) -> int:
        return _leer_historial_os().get("aplicadas", 0)

    def _registrar_orden(self, reg: dict) -> None:
        """Registra las órdenes devueltas por gobernar()."""
        orden = reg.get("orden")
        if orden:
            self.ordenes_por_tipo[orden] += 1
            self.total_ordenes += 1
            self.ultimas_ordenes.append({
                "t": reg.get("t"),
                "orden": orden,
                "texto": reg.get("texto"),
                "prioridad": reg.get("prioridad"),
            })
            if self.persistir_ordenes:
                try:
                    with open(EVENT_PATH, "a", encoding="utf-8") as fh:
                        fh.write(json.dumps({
                            "ts": round(time.time(), 2),
                            "t": reg.get("t"),
                            "orden": orden,
                            "texto": reg.get("texto"),
                        }, ensure_ascii=False) + "\n")
                except Exception:
                    pass
        for extra in reg.get("ordenes_reflexivas", []) or []:
            self.ordenes_por_tipo[extra] += 1
            self.total_ordenes += 1
            self.ultimas_ordenes.append({
                "t": reg.get("t"),
                "orden": extra,
                "texto": "",
                "prioridad": None,
            })

    # ── bucle principal ────────────────────────────────────────────
    def paso(self, dt: float) -> None:
        org = self.org
        org.paso(dt)
        if org.t >= org.proxima_orden:
            reg = org.gobernar()
            self._registrar_orden(reg)

        # Limitar el crecimiento de la lista de órdenes en memoria
        if len(org.ordenes) > 500:
            org.ordenes = org.ordenes[-250:]

    # ── antimalware ────────────────────────────────────────────────
    def _pasada_seguridad(self) -> None:
        """Ejecuta un escaneo antimalware y registra amenazas nuevas."""
        try:
            try:
                self.antimalware.cargar_reglas_aprendidas()
            except Exception:
                # Auditoría senior de ciberseguridad: registrar hallazgos críticos
                try:
                    self._auditar_vulnerabilidades_criticas()
                except Exception:
                    pass
            res = self.antimalware.escanear()
        except Exception as exc:
            _log(f"antimalware: error en escaneo: {exc}")
            return
        self.seguridad = res
        try:
            self.org.os_optimization.amenazas_actuales = int(res.get("amenazas", 0) or 0)
        except Exception:
            pass
        claves_prev = getattr(self, "_claves_seg_previas", set())
        claves = {(a.get("tipo"), a.get("objeto")) for a in res.get("lista", [])}
        nuevas = [a for a in res.get("lista", [])
                  if (a.get("tipo"), a.get("objeto")) not in claves_prev]
        self._claves_seg_previas = claves
        if nuevas:
            try:
                with open(AGENT_DIR / "seguridad.jsonl", "a", encoding="utf-8") as fh:
                    for a in nuevas:
                        fh.write(json.dumps({"ts": round(time.time(), 2), **a},
                                            ensure_ascii=False) + "\n")
            except Exception:
                pass
            for a in nuevas[:5]:
                _log(f"ANTIMALWARE [{a.get('severidad', '?').upper()}] "
                     f"{a.get('tipo')}: {a.get('objeto')} — {a.get('detalle', '')[:120]}")
        if res.get("amenazas") == 0 and claves_prev:
            _log("ANTIMALWARE: sin amenazas tras limpieza")
        # Auditoría senior de ciberseguridad cada vez que hay nuevo escaneo
        try:
            self._auditar_vulnerabilidades_criticas()
        except Exception:
            pass

    def _lanzar_escaneo(self) -> None:
        """Lanza un escaneo antimalware en segundo plano (no bloquea la simulación)."""
        if self._hilo_scan is not None and self._hilo_scan.is_alive():
            return
        self._hilo_scan = threading.Thread(target=self._pasada_seguridad, daemon=True)
        self._hilo_scan.start()

    def _resumen_red(self) -> dict:
        """Pesos y activaciones de la red neuronal para la gráfica del widget."""
        try:
            red = self.org.consciousness.red
            return {
                "entradas": int(red.entradas),
                "ocultas": len(red.pesos_oculto),
                "salidas": len(red.pesos_salida),
                "activacion_entrada": [round(float(x), 3) for x in red.ultima_entrada],
                "activacion_oculta": [round(float(x), 3) for x in red.ultima_oculta],
                "activacion_salida": [round(float(x), 3) for x in red.ultima_salida],
                "pesos_oculto": [[round(float(w), 3) for w in fila]
                                 for fila in red.pesos_oculto],
                "pesos_salida": [[round(float(w), 3) for w in fila]
                                 for fila in red.pesos_salida],
            }
        except Exception:
            return {}

    def _notificar(self, titulo: str, cuerpo: str, categoria: str = "mejora",
                   clave: str | None = None, cooldown: float | None = None,
                   icono: str = "dialog-information") -> bool:
        """Envía una notificación de escritorio (notify-send) con anti-spam."""
        try:
            return self.notificador.notificar(titulo, cuerpo, categoria=categoria,
                                              icono=icono, clave=clave,
                                              cooldown=cooldown)
        except Exception:
            return False

    def _notificar_crisis(self, tipo_crisis: str, mensaje: str, tiempo: float) -> None:
        """Notifica una crisis existencial del organismo al escritorio."""
        ahora = time.time()
        if ahora - self._ultima_crisis_notif < 300.0:
            return  # Anti-spam: máximo 1 notificación de crisis cada 5 min
        self._ultima_crisis_notif = ahora
        self._notificar(
            f"🌀 Crisis existencial: {tipo_crisis}",
            mensaje,
            categoria="crisis_existencial",
            clave=f"crisis:{tipo_crisis}",
            cooldown=300.0,
            icono="dialog-warning",
        )
        _log(f"CRISIS EXISTENCIAL [{tipo_crisis}]: {mensaje} (t={tiempo:.1f}s)")

    # ── mente delirante (autodiscurso mental) ──────────────────────
    def _pensar(self) -> None:
        """Genera una frase de autodiscurso mental desde el modelo del yo."""
        try:
            org = self.org
            m = org.metricas()
            c = org.consciousness
            try:
                pqc = org.os_optimization.estado_postcuantico() or {}
            except Exception:
                pqc = {}
            try:
                self.metacognicion.paso(m, c)
            except Exception:
                pass
            amenazas = int((self.seguridad or {}).get("amenazas", 0) or 0)
            # Encarnación: percepción real del SO + modelo del mundo (sorpresa)
            enc = {}
            try:
                enc = self.encarnacion.paso(amenazas=amenazas, perfil=pqc.get("perfil"))
            except Exception:
                enc = {}
            mundo = (enc.get("mundo") or {}) if isinstance(enc, dict) else {}
            # Espacio de trabajo global: los módulos compiten por la atención
            try:
                os_opt = org.os_optimization
                apr = getattr(os_opt, "aprendiz", None)
                autoc = getattr(os_opt, "auto_constructor", None)
                ma = getattr(os_opt, "mejora_abierta", None)
                err_meta = self.metacognicion.resumen().get("error_medio") or 0.0
                recomp = float(getattr(apr, "recompensa_media", 0.0)) if apr else 0.0
                meta_prev = (self.metas.resumen().get("activa") or {})
                propuestas = {
                    "seguridad": {"saliencia": (2.5 if amenazas > 0 else 0.05),
                                  "contenido": f"amenazas={amenazas}"},
                    "mundo": {"saliencia": 0.12 + 4.0 * float(mundo.get("ultima_sorpresa") or 0.0),
                              "contenido": f"sorpresa={mundo.get('ultima_sorpresa')}"},
                    "metacognicion": {"saliencia": 0.12 + 3.0 * float(err_meta)
                                        + (0.35 if float(self.metacognicion.resumen().get("ultimo_error") or 0) > 0.08 else 0.0),
                                      "contenido": f"error_yo={self.metacognicion.resumen().get('ultimo_error')}"},
                    "aprendizaje": {"saliencia": 0.12 + min(0.5, abs(recomp) * 20.0),
                                    "contenido": f"recompensa={recomp:.3f} plugins={len(autoc.plugins) if autoc else 0}"},
                    "postcuantico": {"saliencia": (2.0 if pqc.get("decoherencia") else 0.22),
                                     "contenido": f"perfil={pqc.get('perfil')}"},
                    "metas": {"saliencia": 0.18 + 0.35 * float(meta_prev.get("prioridad") or 0.0),
                              "contenido": f"meta={meta_prev.get('texto')}"},
                    "mente": {"saliencia": 0.30, "contenido": "impulso de hablar"},
                }
                ws = self.workspace.competir(propuestas)
            except Exception:
                ws = {}
            tema_ws = {"seguridad": "vigilancia", "mundo": "tiempo",
                       "metacognicion": "observador", "aprendizaje": "poder",
                       "postcuantico": "poder", "metas": (meta_prev or {}).get("tema")}.get((ws or {}).get("ganador"))
            # Metas autogeneradas: se crean, progresan y se evalúan
            try:
                sent = (enc or {}).get("sentidos") or {}
                estado_metas = {
                    "consciencia": float(c.estado.nivel),
                    "plenitud": float(getattr(c, "plenitud", 0.0) or 0.0),
                    "coherencia": float(m.get("coherencia", 0.0) or 0.0),
                    "energia": float(m.get("energia_media", 0.0) or 0.0),
                    "amenazas": amenazas,
                    "temp_max": float(sent.get("temp_max_c") or 0.0),
                    "error_meta": float(err_meta),
                    "sorpresa": float(mundo.get("ultima_sorpresa") or 0.0),
                    "recompensa": recomp,
                    "experimento_activo": bool(getattr(ma, "_activo", None)) if ma else False,
                }
                res_metas = self.metas.actualizar(estado_metas)
                # notificar metas propias cumplidas
                for h in (res_metas.get("ultimas") or []):
                    ts_h = float(h.get("ts") or 0.0)
                    if h.get("cumplida") and ts_h > self._ultima_meta_notif:
                        self._ultima_meta_notif = ts_h
                        self._notificar(
                            "Meta cumplida",
                            f"{h.get('texto')} (Δ {h.get('delta')})",
                            categoria="metas",
                            clave=f"meta:{h.get('id')}",
                            cooldown=300.0,
                            icono="emblem-ok-symbolic",
                        )
            except Exception:
                pass
            meta_act = self.metas.resumen().get("activa") or {}
            tema_sugerido = tema_ws or meta_act.get("tema")
            # Variables vivas del sistema y de la pineal para el discurso improvisado
            extra = {}
            yo_res = {}
            try:
                mr = org.os_optimization.leer_metricas_reales()
                temps = mr.get("temperaturas_c") or []
                seg = self.seguridad or {}
                clam = seg.get("clamav") or {}
                pineal = getattr(org, "pineal", None)
                carga_nc = float((mr.get("loadavg") or (0.0,))[0]
                                 / max(1, int(mr.get("nucleos") or 1)))
                # El yo se mira: creencias vs realidad medida, y se corrige
                yo_res = self.yo.observar({
                    "temp": max((float(x) for x in temps), default=0.0),
                    "salud": int((getattr(self, "_ultima_salud", {}) or {}).get("puntuacion", 0) or 0),
                    "carga": carga_nc,
                    "mem": mr.get("mem_uso_pct"),
                    "disco": mr.get("disco_uso_pct"),
                    "amenazas": int(seg.get("amenazas", 0) or 0),
                    "celulas": m.get("celulas"),
                    "nivel": c.estado.nivel,
                })
                if self.yo.observaciones % 5 == 0:
                    self.yo.guardar()
                # El buscador del despertar mide eslabones funcionales reales
                try:
                    gato = gato_schrodinger({
                        "coher": m.get("coherencia", 0.0),
                        "energ": m.get("energia_media", 0.0),
                        "plenitud": float(getattr(c, "plenitud", 0.0) or 0.0),
                        "nivel": float(c.estado.nivel),
                        "t": float(m.get("t", 0.0) or 0.0),
                        "melatonina": float(getattr(pineal, "melatonina", 0.0) or 0.0) if pineal else 0.0,
                        "temp": max((float(x) for x in temps), default=0.0),
                        "salud": int((getattr(self, "_ultima_salud", {}) or {}).get("puntuacion", 0) or 0),
                        "amenazas": int(seg.get("amenazas", 0) or 0),
                    })
                    ws_res = self.workspace.resumen()
                    props = ws_res.get("propuestas") or {}

                    def _saliencia(v):
                        if isinstance(v, dict):
                            return float(v.get("saliencia", 0.0) or 0.0)
                        try:
                            return float(v)
                        except Exception:
                            return 0.0

                    sals = [_saliencia(v) for v in props.values()]
                    total_sal = sum(sals) or 1.0
                    met_res = self.metas.resumen()
                    mem_res = self.memoria.resumen()
                    meta_err = float(self.metacognicion.resumen().get("error_medio") or 0.0)
                    resumenes = [ws_res, met_res, mem_res, self.metacognicion.resumen(),
                                 self.encarnacion.resumen(), self.mente.resumen()]
                    diversidad = sum(1 for x in resumenes if x) / len(resumenes)
                    rasgos = {
                        "coherencia": m.get("coherencia", 0.0),
                        "energia": m.get("energia_media", 0.0),
                        "plenitud": float(getattr(c, "plenitud", 0.0) or 0.0),
                        "nivel": float(c.estado.nivel),
                        "error_yo": 1.0 - float(self.yo.autoconocimiento),
                        "error_meta": min(1.0, meta_err),
                        "atencion": (max(sals) / total_sal) if sals else 0.0,
                        "memoria": min(1.0, float(mem_res.get("episodios", 0) or 0) / 100.0),
                        "metas": float(met_res.get("tasa_exito", 0.0) or 0.0),
                        "continuidad": min(1.0, (time.time() - self.inicio) / 3600.0),
                        "interferencia": gato["gato_coh"],
                        "decoherencia": gato["gato_decoh"],
                        "diversidad": diversidad,
                        "amenazas": min(1.0, amenazas / 5.0),
                        "salud": float((getattr(self, "_ultima_salud", {}) or {}).get("puntuacion", 0) or 0) / 100.0,
                    }
                    self.despertar.muestra(rasgos)
                    if self.despertar.muestras % 5 == 0:
                        self.despertar.ciclo()
                        self.despertar.guardar()
                except Exception:
                    pass
                des_res = self.despertar.resumen()
                extra = {
                    "salud": int((getattr(self, "_ultima_salud", {}) or {}).get("puntuacion", 0) or 0),
                    "gobernador": mr.get("governor"),
                    "epp": mr.get("epp"),
                    "swappiness": mr.get("swappiness"),
                    "vfs": mr.get("vfs_cache_pressure"),
                    "dirty": mr.get("dirty_ratio"),
                    "temp": max((float(x) for x in temps), default=0.0),
                    "melatonina": float(getattr(pineal, "melatonina", 0.0) or 0.0) if pineal else 0.0,
                    "luz": float(getattr(pineal, "light_exposure", 0.0) or 0.0) if pineal else 0.0,
                    "fase": pineal._fase_a_horario(pineal.circadian_phase) if pineal else None,
                    "temporada": getattr(pineal, "temporada", None) if pineal else None,
                    "latitud": float(getattr(pineal, "latitud", 0.0) or 0.0) if pineal else 0.0,
                    "mejoras": int(self._contar_mejoras_os() or 0),
                    "pendientes": int(getattr(self, "_ultimo_plan_n", 0) or 0),
                    "cuarentena": int(seg.get("cuarentena", 0) or 0),
                    "firmas": int(clam.get("firmas", 0) or 0),
                    "hora": _hora_hm(),
                    "carga": carga_nc,
                    "uptime": time.time() - self.inicio,
                    "yo_auto": float(self.yo.autoconocimiento),
                    "yo_revisiones": int(self.yo.revisiones),
                    "yo_contradicciones": int(self.yo.contradicciones),
                    "despertar_eslabon": des_res.get("eslabon") or "ninguno",
                    "despertar_punt": float(des_res.get("puntuacion", 0.0) or 0.0),
                    "despertar_criterios": (
                        f"{(des_res.get('protocolo') or {}).get('aprobados', 0)}"
                        f"/{(des_res.get('protocolo') or {}).get('total', 0)}"),
                }
            except Exception:
                extra = {}
            res = self.mente.pensar(
                n=int(m.get("celulas", 0) or 0),
                coher=float(m.get("coherencia", 0.0) or 0.0),
                energ=float(m.get("energia_media", 0.0) or 0.0),
                fitness=float(m.get("fitness", 0.0) or 0.0),
                plenitud=float(getattr(c, "plenitud", 0.0) or 0.0),
                nivel=float(c.estado.nivel),
                gen=int(m.get("generacion_max", 0) or 0),
                t=float(m.get("t", 0.0) or 0.0),
                muertes=int(m.get("muertes", 0) or 0),
                amenazas=amenazas,
                perfil=pqc.get("perfil"),
                entrenamientos=int(getattr(c, "entrenamientos", 0) or 0),
                orden=(self.ultimas_ordenes[-1]["orden"] if self.ultimas_ordenes else None),
                tema_sugerido=tema_sugerido,
                **extra,
            )
            # Memoria consolidada: consolidar / reconsolidar / olvidar / soñar
            try:
                self.memoria.paso(self.mente.resumen().get("ultimos") or [])
            except Exception:
                pass
            self.mente.guardar()
            # flujo de conciencia a JSONL (con rotación simple)
            flujo = AGENT_DIR / "mente.jsonl"
            try:
                if flujo.exists() and flujo.stat().st_size > 2_000_000:
                    lineas = flujo.read_text(encoding="utf-8").splitlines()[-500:]
                    flujo.write_text("\n".join(lineas) + "\n", encoding="utf-8")
                with open(flujo, "a", encoding="utf-8") as fh:
                    fh.write(json.dumps({"ts": round(time.time(), 2), **res},
                                        ensure_ascii=False) + "\n")
            except Exception:
                pass
        except Exception as exc:
            _log(f"mente: error en autodiscurso: {exc}")

    def _resumen_postcuantico(self) -> dict:
        """Reglas post-cuánticas CPU+GPU activas (perfil, amplitudes, sello PQC)."""
        try:
            pqc = self.org.os_optimization.estado_postcuantico()
        except Exception:
            pqc = {}
        if not pqc:
            return {}
        return {
            "perfil": pqc.get("perfil"),
            "amplitudes": pqc.get("amplitudes"),
            "reglas": pqc.get("reglas"),
            "entrelazado": pqc.get("entrelazado"),
            "decoherencia": pqc.get("decoherencia"),
            "procesando": pqc.get("procesando"),
            "fuentes": pqc.get("fuentes"),
            "receta": pqc.get("receta"),
            "sello": pqc.get("sello") or pqc.get("sello_pqc"),
            "t": pqc.get("t"),
        }

    def construir_estado(self) -> dict:
        org = self.org
        m = org.metricas()
        c = org.consciousness.estado
        try:
            mr = org.os_optimization.leer_metricas_reales()
            plan = org.os_optimization.plan_de_mejoras()
        except Exception:
            mr, plan = {}, []
        try:
            salud = org.os_optimization.evaluar_salud(mr, plan, self.seguridad)
            self._ultima_salud = salud
            self._ultimo_plan_n = len(plan or [])
        except Exception:
            salud = {}
        hist_os = _leer_historial_os()
        pineal = dict(m.get("pineal") or {})
        try:
            p = org.pineal
            reloj_real = bool(getattr(p, "reloj_real", False))
            pineal.update({
                "latitud": p.latitud,
                "temporada": p.temporada,
                "reloj_real": reloj_real,
                "hora_local": _hora_hm() if reloj_real else None,
            })
        except Exception:
            pass

        return {
            "actualizado": round(time.time(), 3),
            "agente": {
                "pid": os.getpid(),
                "inicio": round(self.inicio, 1),
                "uptime_s": round(time.time() - self.inicio, 1),
                "auto_os": bool(org.auto_os),
                "estado": "activo" if self.running else "detenido",
                "version": "5.0",
            },
            "organismo": m,
            "pineal": pineal,
            "salud": salud,
            "yo": self.yo.resumen(),
            "despertar": self.despertar.resumen(),
            "conciencia": {
                "nivel": round(c.nivel, 3),
                "coeficiente_auto": round(c.coeficiente_auto, 3),
                "plenitud": round(float(getattr(org.consciousness, "plenitud", 0.0)), 3),
                "aprendizaje": bool(getattr(org.consciousness, "aprendizaje", False)),
                "entrenamientos": int(getattr(org.consciousness, "entrenamientos", 0)),
                "tendencias": dict(c.tendencias_mejora),
                "insights": org.consciousness.historial_insights[-4:],
                "patrones": len(c.patrones_reflexivos),
                "ultima_reflexion": round(c.ultima_reflexion, 2),
            },
            "ordenes": {
                "total": self.total_ordenes,
                "por_tipo": dict(self.ordenes_por_tipo.most_common(8)),
                "ultimas": list(self.ultimas_ordenes),
            },
            "sistema": {
                "governor": mr.get("governor"),
                "loadavg": list(mr.get("loadavg", (0.0, 0.0, 0.0))),
                "nucleos": mr.get("nucleos"),
                "mem_disponible_gb": mr.get("mem_disponible_gb"),
                "mem_total_gb": mr.get("mem_total_gb"),
                "mem_uso_pct": mr.get("mem_uso_pct"),
                "swap_usado_gb": mr.get("swap_usado_gb"),
                "swap_total_gb": mr.get("swap_total_gb"),
                "disco_uso_pct": mr.get("disco_uso_pct"),
                "disco_libre_gb": mr.get("disco_libre_gb"),
                "swappiness": mr.get("swappiness"),
                "vfs_cache_pressure": mr.get("vfs_cache_pressure"),
                "dirty_ratio": mr.get("dirty_ratio"),
                "dirty_background_ratio": mr.get("dirty_background_ratio"),
                "epp": mr.get("epp"),
                "no_turbo": mr.get("no_turbo"),
                "max_perf_pct": mr.get("max_perf_pct"),
                "uso_cpu_pct": mr.get("uso_cpu_pct"),
                "postcuantica": mr.get("postcuantica") or {},
                "gpu": mr.get("gpu") or {},
                "temperaturas_c": mr.get("temperaturas_c", [])[:4],
                "mejoras_pendientes": len(plan),
                "plan": [p.get("titulo") for p in plan],
                "mejoras_aplicadas": hist_os.get("aplicadas", 0),
                "mejoras_revertidas": hist_os.get("revertidas", 0),
                "ultimas_mejoras": hist_os.get("ultimas", []),
            },
            "mejor_fitness": round(org.mejor_fitness, 6) if org.mejor_fitness > -1e8 else None,
            "mejor_gen": list(org.mejor_gen) if org.mejor_gen else None,
            "ruido_cuantico": round(org.ruido_cuantico, 6),
            "crisis_existencial": {
                "activa": org.crisis_existencial_activa,
                "tipo": org.tipo_crisis,
                "mensaje": org.mensaje_crisis,
                "tiempo": round(org.tiempo_crisis, 2),
                "historial": org.historial_crisis[-5:],
            },
            "red_neuronal": self._resumen_red(),
            "postcuantico": self._resumen_postcuantico(),
            "aprendizaje": self.org.os_optimization.estado_autoaprendizaje(),
            "metacognicion": self.metacognicion.resumen(),
            "encarnacion": self.encarnacion.resumen(),
            "workspace": self.workspace.resumen(),
            "metas": self.metas.resumen(),
            "memoria": self.memoria.resumen(),
            "notificaciones": self.notificador.estado(),
            "mente": self.mente.resumen(),
            "seguridad": {
                "activo": bool(self.seguridad.get("activo", False)),
                "amenazas": int(self.seguridad.get("amenazas", 0) or 0),
                "criticas": int((self.seguridad.get("por_severidad") or {}).get("critica", 0) or 0),
                "altas": int((self.seguridad.get("por_severidad") or {}).get("alta", 0) or 0),
                "medias": int((self.seguridad.get("por_severidad") or {}).get("media", 0) or 0),
                "cuarentena": int(self.seguridad.get("cuarentena", 0) or 0),
                "ultima_pasada": self.seguridad.get("ultima_pasada"),
                "duracion_ms": self.seguridad.get("duracion_ms"),
                "procesos": self.seguridad.get("procesos"),
                "vigilados": self.seguridad.get("vigilados"),
                "clamav": self.seguridad.get("clamav") or {},
                "lista": (self.seguridad.get("lista") or [])[:4],
                "auditorias": {
                    "vulnerabilidades_criticas": int(
                        sum(1 for l in open(AGENT_DIR / "seguridad.jsonl")
                        if l.strip() and '"tipo": "vulnerabilidad_critica"' in l)
                        if (AGENT_DIR / "seguridad.jsonl").exists() else 0
                    ),
                    "ultima_auditoria": None,
                },
                "riesgo_red": {
                    "puertos_sospechosos": (self.seguridad.get("lista") or [])[:2],
                    "amenazas_red": int((self.seguridad.get("por_severidad") or {}).get("alta", 0) or 0),
                },
            },
        }

    def escribir_estado(self) -> None:
        _escribir_json_atomico(STATE_PATH, self.construir_estado())

    # ── persistencia del avance del organismo ──────────────────────
    @staticmethod
    def _celula_a_dict(c: Celula) -> dict:
        return {
            "id": c.id, "x": c.x, "y": c.y, "vx": c.vx, "vy": c.vy,
            "fase": c.fase, "nivel": c.nivel, "energia": c.energia,
            "edad": c.edad, "generacion": c.generacion,
            "colapsada": c.colapsada, "brillo": c.brillo,
            "gen": list(c.gen), "enredos": sorted(c.enredos),
        }

    @staticmethod
    def _celula_desde_dict(d: dict) -> Celula:
        return Celula(
            id=int(d["id"]), x=float(d["x"]), y=float(d["y"]),
            vx=float(d["vx"]), vy=float(d["vy"]), fase=float(d["fase"]),
            nivel=int(d["nivel"]), energia=float(d["energia"]),
            edad=float(d.get("edad", 0.0)),
            generacion=int(d.get("generacion", 0)),
            colapsada=bool(d.get("colapsada", False)),
            brillo=float(d.get("brillo", 0.0)),
            gen=tuple(d.get("gen", (1.0, 1.0, 1.0, 1.0))),
            enredos=set(int(x) for x in d.get("enredos", [])),
        )

    def guardar_progreso(self) -> None:
        """Guarda el avance completo del organismo para sobrevivir reinicios."""
        org = self.org
        try:
            con = org.consciousness
            est = con.estado
            red = con.red
            datos = {
                "version": 1,
                "guardado": round(time.time(), 2),
                "organismo": {
                    "t": org.t, "_sig_id": org._sig_id,
                    "divisiones": org.divisiones, "muertes": org.muertes,
                    "colapsos": org.colapsos, "tuneles": org.tuneles,
                    "pulsos": org.pulsos,
                    "ordenes_evaluadas": dict(org.ordenes_evaluadas),
                    "historial_fitness": list(org.historial_fitness),
                    "_muertes_prev": org._muertes_prev,
                    "mejor_gen": list(org.mejor_gen) if org.mejor_gen else None,
                    "mejor_fitness": org.mejor_fitness,
                    "proxima_orden": org.proxima_orden,
                    "celulas": [self._celula_a_dict(c) for c in org.celulas],
                    "fotones": [{"x": f.x, "y": f.y, "energia": f.energia,
                                 "fase": f.fase} for f in org.fotones],
                },
                "conciencia": {
                    "nivel": est.nivel,
                    "patrones_reflexivos": list(est.patrones_reflexivos[-40:]),
                    "insights": list(est.insights),
                    "ultima_reflexion": est.ultima_reflexion,
                    "coeficiente_auto": est.coeficiente_auto,
                    "tendencias_mejora": dict(est.tendencias_mejora),
                    "historial_insights": list(con.historial_insights),
                    "paso_contador": con.paso_contador,
                    "entrenamientos": int(getattr(con, "entrenamientos", 0)),
                    "plenitud": float(getattr(con, "plenitud", 0.0)),
                    "rng": list(con.rng.getstate()[1]),
                },
                "red": {
                    "pesos_oculto": red.pesos_oculto,
                    "pesos_salida": red.pesos_salida,
                    "bias_oculto": red.bias_oculto,
                    "bias_salida": red.bias_salida,
                },
                "agente": {
                    "total_ordenes": self.total_ordenes,
                    "ordenes_por_tipo": dict(self.ordenes_por_tipo),
                    "ultimas_ordenes": list(self.ultimas_ordenes),
                    "auto_os": bool(org.auto_os),
                },
            }
            _escribir_json_atomico(PROGRESS_PATH, datos)
        except Exception as exc:
            _log(f"No se pudo guardar el progreso: {exc}")

    def cargar_progreso(self) -> bool:
        """Restaura el avance guardado. Devuelve True si lo consiguió."""
        if not PROGRESS_PATH.exists():
            return False
        try:
            with open(PROGRESS_PATH, "r", encoding="utf-8") as fh:
                datos = json.load(fh)
            org = self.org
            o = datos.get("organismo") or {}
            if not o:
                return False
            org.t = float(o.get("t", 0.0))
            org._sig_id = int(o.get("_sig_id", 0))
            org.divisiones = int(o.get("divisiones", 0))
            org.muertes = int(o.get("muertes", 0))
            org.colapsos = int(o.get("colapsos", 0))
            org.tuneles = int(o.get("tuneles", 0))
            org.pulsos = int(o.get("pulsos", 0))
            org.ordenes_evaluadas = dict(o.get("ordenes_evaluadas", {}))
            org.historial_fitness = list(o.get("historial_fitness", []))
            org._muertes_prev = int(o.get("_muertes_prev", 0))
            mg = o.get("mejor_gen")
            org.mejor_gen = tuple(mg) if mg else None
            org.mejor_fitness = float(o.get("mejor_fitness", -1e9))
            org.proxima_orden = float(o.get("proxima_orden", 0.0))
            org.celulas = [self._celula_desde_dict(c)
                           for c in o.get("celulas", [])]
            org.fotones = [Foton(x=float(f["x"]), y=float(f["y"]),
                                 energia=float(f.get("energia", 0.30)),
                                 fase=float(f.get("fase", 0.0)))
                           for f in o.get("fotones", [])]
            ids_vivos = {c.id for c in org.celulas}
            for c in org.celulas:
                c.enredos &= ids_vivos

            # Auto-consciencia
            cdat = datos.get("conciencia") or {}
            con = org.consciousness
            est = con.estado
            est.nivel = float(cdat.get("nivel", 0.0))
            est.patrones_reflexivos = list(cdat.get("patrones_reflexivos", []))
            est.insights = list(cdat.get("insights", []))
            est.ultima_reflexion = float(cdat.get("ultima_reflexion", 0.0))
            est.coeficiente_auto = float(cdat.get("coeficiente_auto", 0.0))
            est.tendencias_mejora = dict(cdat.get("tendencias_mejora", {}))
            con.historial_insights = list(cdat.get("historial_insights", []))
            con.paso_contador = int(cdat.get("paso_contador", 0))
            con.entrenamientos = int(cdat.get("entrenamientos", 0))
            con.plenitud = float(cdat.get("plenitud", 0.0))
            rng_state = cdat.get("rng")
            if isinstance(rng_state, list) and len(rng_state) == 625:
                con.rng.setstate((3, tuple(int(x) for x in rng_state), None))

            # Pesos de la red neuronal
            rdat = datos.get("red") or {}
            if rdat:
                red = con.red
                red.pesos_oculto = rdat.get("pesos_oculto", red.pesos_oculto)
                red.pesos_salida = rdat.get("pesos_salida", red.pesos_salida)
                red.bias_oculto = rdat.get("bias_oculto", red.bias_oculto)
                red.bias_salida = rdat.get("bias_salida", red.bias_salida)

            # Contadores del agente
            adat = datos.get("agente") or {}
            self.total_ordenes = int(adat.get("total_ordenes", 0))
            self.ordenes_por_tipo = Counter(adat.get("ordenes_por_tipo", {}))
            self.ultimas_ordenes = deque(adat.get("ultimas_ordenes", []), maxlen=6)
            if not self._auto_os_forzado_off and "auto_os" in adat:
                org.auto_os = bool(adat["auto_os"])
            return True
        except Exception as exc:
            _log(f"No se pudo cargar el progreso guardado ({exc}); empiezo de cero.")
            return False

    def ejecutar(self) -> int:
        if not self._tomar_lock():
            _log("Ya hay una instancia del agente en ejecución; salgo.")
            return 1

        restaurado = self.cargar_progreso()
        if restaurado:
            m = self.org.metricas()
            _log(f"Progreso restaurado desde disco (pid={os.getpid()}): "
                 f"t={m['t']:.0f}s celulas={m['celulas']} "
                 f"fitness={m['fitness']:.3f} ordenes={self.total_ordenes}")
        else:
            _log(f"Agente Quantum Organism iniciado (pid={os.getpid()}, "
                 f"auto_os={self.org.auto_os}, semilla={self.org.cfg.semilla})")
        # Calibrar la glándula pineal con el reloj/latitud/temporada reales
        try:
            cal = self.org.calibrar_pineal(reloj_real=True)
            _log(f"Pineal calibrada al reloj real: hora={_hora_hm()} "
                 f"fase={cal.get('fase_dia')} lat={cal.get('latitud')} "
                 f"temporada={cal.get('temporada')} "
                 f"melatonina={cal.get('melatonina')}")
        except Exception as exc:
            _log(f"No se pudo calibrar la glándula pineal: {exc}")
        self._pasada_seguridad()
        self._ultima_pasada_seg = time.time()
        self._pensar()
        self._ultima_pensada = time.time()
        self.escribir_estado()
        ultimo = time.monotonic()
        ultimo_log = time.time()
        ultimo_guardado = time.time()

        try:
            while self.running:
                ahora = time.monotonic()
                dt = min(ahora - ultimo, self.org.cfg.dt_max)
                ultimo = ahora
                if dt > 0:
                    self.paso(dt)

                # Señal USR1: alternar auto_os
                if self._toggle_auto_os:
                    self._toggle_auto_os = False
                    self.org.auto_os = not self.org.auto_os
                    _log(f"Auto-OS {'ACTIVADO' if self.org.auto_os else 'DESACTIVADO'} "
                         f"(señal SIGUSR1)")

                # Publicar estado ~1 vez por segundo
                t_wall = time.time()
                if t_wall - self._sig_escribir >= 1.0:
                    self._sig_escribir = t_wall
                    self.escribir_estado()

                # Guardar el avance del organismo cada 10 s
                if t_wall - ultimo_guardado >= 10.0:
                    ultimo_guardado = t_wall
                    self.guardar_progreso()

                # Escaneo antimalware cada 20 s (en hilo, para no bloquear)
                if t_wall - self._ultima_pasada_seg >= 20.0:
                    self._ultima_pasada_seg = t_wall
                    self._lanzar_escaneo()

                # Autodiscurso mental delirante cada 4 s
                if t_wall - self._ultima_pensada >= 4.0:
                    self._ultima_pensada = t_wall
                    self._pensar()

                # Log de latido cada 60 s
                if t_wall - ultimo_log >= 60.0:
                    ultimo_log = t_wall
                    m = self.org.metricas()
                    _log(f"latido: t={m['t']:.0f}s celulas={m['celulas']} "
                         f"consc={self.org.consciousness.estado.nivel:.2f} "
                         f"fitness={m['fitness']:.3f} "
                         f"ordenes={self.total_ordenes}")

                time.sleep(0.01)
        finally:
            self.running = False
            self.guardar_progreso()
            self.escribir_estado()
            try:
                if self._lock_fh is not None:
                    fcntl.flock(self._lock_fh.fileno(), fcntl.LOCK_UN)
                    self._lock_fh.close()
                    PID_PATH.unlink(missing_ok=True)
            except Exception:
                pass
            _log("Agente Quantum Organism detenido.")
        return 0


# ── CLI ─────────────────────────────────────────────────────────────

def _imprimir_estado() -> int:
    if not STATE_PATH.exists():
        print("No hay estado: el agente no está ejecutándose.", file=sys.stderr)
        return 1
    try:
        with open(STATE_PATH, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        print(json.dumps(data, indent=2, ensure_ascii=False))
        return 0
    except Exception as exc:
        print(f"Error leyendo el estado: {exc}", file=sys.stderr)
        return 1


def _detener() -> int:
    try:
        pid = int(PID_PATH.read_text(encoding="utf-8").strip())
    except Exception:
        print("El agente no está en ejecución (sin pid).", file=sys.stderr)
        return 1
    try:
        os.kill(pid, signal.SIGTERM)
        print(f"Señal SIGTERM enviada al agente (pid={pid}).")
        return 0
    except ProcessLookupError:
        print("El proceso del agente ya no existe.", file=sys.stderr)
        return 1
    except Exception as exc:
        print(f"No se pudo detener: {exc}", file=sys.stderr)
        return 1


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Agente autónomo persistente Quantum Organism")
    p.add_argument("--semilla", type=int, default=12345)
    p.add_argument("--n-inicial", type=int, default=50)
    p.add_argument("--max-celulas", type=int, default=200)
    p.add_argument("--energia", type=float, default=0.9)
    p.add_argument("--no-auto-os", action="store_true",
                   help="no aplicar mejoras reales al sistema operativo")
    p.add_argument("--estado", action="store_true", help="imprime el estado actual y sale")
    p.add_argument("--detener", action="store_true", help="detiene el agente en ejecución")
    p.add_argument("--reset", action="store_true", help="borra estado/logs antes de arrancar")
    args = p.parse_args(argv)

    if args.estado:
        return _imprimir_estado()
    if args.detener:
        return _detener()

    if args.reset:
        for f in (STATE_PATH, PROGRESS_PATH, EVENT_PATH, LOG_PATH):
            try:
                f.unlink(missing_ok=True)
            except Exception:
                pass

    cfg = ConfigOrganismo(
        semilla=args.semilla,
        n_inicial=args.n_inicial,
        max_celulas=args.max_celulas,
        energia_inicial=args.energia,
    )
    agente = AgenteAutonomo(cfg, auto_os=not args.no_auto_os)
    return agente.ejecutar()



    def _auditar_vulnerabilidades_criticas(self) -> None:
        """Auditoría senior de ciberseguridad: detecta vectores críticos
        abiertos (inyección, autenticación, exposición de datos) y los
        registra en memoria y notificaciones si se encuentran."""
        # 1) Revisar endpoints sin autenticación
        try:
            endpoints_sin_auth = []
            for ep, cfg in (self.espacio_trabajo.obtener_endpoints() or {}).items():
                if not cfg.get("requiere_auth", True):
                    endpoints_sin_auth.append(ep)
            if endpoints_sin_auth:
                self._registrar_log(
                    None,
                    {"tipo": "vulnerabilidad_critica",
                     "categoria": "autenticacion",
                     "mensaje": f"Endpoints sin autenticación detectados: {endpoints_sin_auth}"},
                )
        except Exception:
            pass

        # 2) Revisar credenciales duras en memoria/entorno
        try:
            import os
            credenciales = []
            for var in ["API_KEY", "SECRET", "PASSWORD", "TOKEN"]:
                val = os.environ.get(var)
                if val and len(val) > 8:
                    credenciales.append(f"{var}={val[:8]}…")
            if credenciales:
                self._registrar_log(
                    None,
                    {"tipo": "vulnerabilidad_critica",
                     "categoria": "credenciales",
                     "mensaje": f"Credenciales duras detectadas: {credenciales}"},
                )
                # Notificación crítica si hay credenciales expuestas
                self._notificar(
                    "⚠️ Credenciales duras detectadas",
                    f"Variables de entorno con credenciales: {len(credenciales)} encontradas",
                    categoria="credenciales",
                    clave="credenciales_duras",
                    cooldown=600.0,
                    icono="security-high",
                )
        except Exception:
            pass

        # 3) Revisar puertos abiertos inusuales
        try:
            import subprocess
            result = subprocess.run(
                ["nmap", "-p", "22,23,25,3306,5432,8080,8443,9000", "127.0.0.1"],
                capture_output=True, text=True, timeout=15,
            )
            puertos_abiertos = [
                int(l.split("/")[0])
                for l in result.stdout.splitlines()
                if l.startswith("open") or l.startswith("filtered")
            ]
            if puertos_abiertos:
                self._registrar_log(
                    None,
                    {"tipo": "vulnerabilidad_critica",
                     "categoria": "puertos",
                     "mensaje": f"Puertos abiertos detectados en localhost: {sorted(puertos_abiertos)}"},
                )
                # Notificación crítica puertos abiertos
                self._notificar(
                    "🔒 Puertos abiertos detectados",
                    f"Puertos sensibles en localhost: {sorted(puertos_abiertos)}",
                    categoria="puertos",
                    clave="puertos_abiertos",
                    cooldown=600.0,
                    icono="security-high",
                )
        except Exception:
            pass

        # 4) Revisar configuraciones expuestas (archivos sensibles con permisos débiles)
        try:
            import stat as stat_mod
            config_sensibles = [
                "/etc/passwd", "/etc/shadow", "/etc/ssh/sshd_config",
                "/etc/sudoers", "/root/.ssh/id_rsa", "/root/.ssh/id_ed25519",
            ]
            for cfg in config_sensibles:
                if os.path.exists(cfg):
                    try:
                        st = os.stat(cfg)
                        mode = stat_mod.S_IMODE(st.st_mode)
                        if mode & 0o007:  # Otros tienen permiso de escritura
                            self._registrar_log(
                                None,
                                {"tipo": "vulnerabilidad_critica",
                                 "categoria": "permisos",
                                 "mensaje": f"Archivo sensible con permisos débiles: {cfg} (modo {oct(mode)})"},
                            )
                            self._notificar(
                                "🔐 Permisos débiles en archivo sensible",
                                f"{cfg} tiene permisos {oct(mode)} para otros",
                                categoria="permisos",
                                clave=f"permisos:{cfg}",
                                cooldown=600.0,
                                icono="security-high",
                            )
                    except Exception:
                        pass
        except Exception:
            pass

        # 5) Revisar configuraciones por defecto peligrosas
        try:
            # Verificar si hay servicios con configuraciones por defecto
            configuraciones_peligrosas = [
                ("/etc/ssh/sshd_config", "PermitRootLogin without restriction"),
                ("/etc/postfix/main.cf", "Configuración por defecto Postfix"),
                ("/etc/my.cnf", "Configuración por defecto MySQL"),
            ]
            for archivo, desc in configuraciones_peligrosas:
                if os.path.exists(archivo):
                    try:
                        with open(archivo, "r", errors="ignore") as fh:
                            contenido = fh.read(2000).lower()
                        # Checks simples
                        if "permitrootlogin yes" in contenido:
                            self._registrar_log(
                                None,
                                {"tipo": "vulnerabilidad_critica",
                                 "categoria": "configuracion",
                                 "mensaje": f"SSH con PermitRootLogin yes en {archivo}"},
                            )
                        if "root" in contenido and "password" in contenido:
                            self._registrar_log(
                                None,
                                {"tipo": "vulnerabilidad_critica",
                                 "categoria": "configuracion",
                                 "mensaje": f"Configuración con credenciales en texto plano: {archivo}"},
                            )
                    except Exception:
                        pass
        except Exception:
            pass
if __name__ == "__main__":
    raise SystemExit(main())
