#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Quantum Organism — Bridge con la personalidad de Electra
========================================================

Lee el estado en vivo del Quantum Organism desde
~/.quantum_organism_agent/state.json y lo expone a Electra para que
su personalidad se vea afectada por el estado del organismo:

  - Nivel de conciencia → tono de respuesta
  - Amenazas de seguridad → prioridad de alerta
  - Mejoras del SO → reporte de cambios aplicados
  - Metas propias → mención de objetivos en curso
  - Notificaciones pendientes → reenvío al usuario

Uso:
  python3 quantum_organism_bridge.py --estado          # imprime JSON del estado
  python3 quantum_organism_bridge.py --resumen         # resumen legible para Electra
  python3 quantum_organism_bridge.py --notificar TÍTULO CUERPO [--categoria X] [--icono Y]
  python3 quantum_organism_bridge.py --afectar-personalidad  # ajusta tono según conciencia
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

STATE_PATH = Path.home() / ".quantum_organism_agent" / "state.json"
NOTIF_PATH = Path.home() / ".quantum_organism_agent" / "notificaciones.json"
APP_NAME = "Electra"


def _cargar_estado() -> dict:
    try:
        with open(STATE_PATH, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:
        return {}


def _tono_segun_conciencia(nivel: float) -> str:
    """Devuelve el tono sugerido para Electra según el nivel de conciencia."""
    if nivel >= 0.9:
        return "confiado"
    if nivel >= 0.6:
        return "equilibrado"
    if nivel >= 0.3:
        return "cauteloso"
    return "reservado"


def resumen_para_electra() -> str:
    """Genera un resumen legible del estado del organismo para Electra."""
    d = _cargar_estado()
    if not d:
        return "El Quantum Organism no está enviando estado (agente inactivo)."

    conciencia = d.get("conciencia", {}) or {}
    seguridad = d.get("seguridad", {}) or {}
    sistema = d.get("sistema", {}) or {}
    metas = d.get("metas", {}) or {}
    notif = d.get("notificaciones", {}) or {}
    agente = d.get("agente", {}) or {}
    pineal = d.get("pineal") or (d.get("organismo") or {}).get("pineal") or {}

    nivel = float(conciencia.get("nivel", 0.0) or 0.0)
    tono = _tono_segun_conciencia(nivel)

    amenazas = int(seguridad.get("amenazas", 0) or 0)
    criticas = int(seguridad.get("criticas", 0) or 0)
    altas = int(seguridad.get("altas", 0) or 0)

    mejoras_aplicadas = int(sistema.get("mejoras_aplicadas", 0) or 0)
    mejoras_pendientes = int(sistema.get("mejoras_pendientes", 0) or 0)

    meta_activa = metas.get("activa") or {}
    meta_texto = meta_texto = meta_activa.get("texto", "ninguna") if isinstance(meta_activa, dict) else "ninguna"

    # ── Ruido cuántico y crisis existencial ──
    ruido = float(d.get("ruido_cuantico", 0.0) or 0.0)
    crisis = d.get("crisis_existencial") or {}
    crisis_activa = bool(crisis.get("activa", False))
    crisis_tipo = crisis.get("tipo", "ninguna")
    crisis_mensaje = crisis.get("mensaje", "")

    lineas = []
    lineas.append(f"🦎 Quantum Organism — Estado para Electra")
    lineas.append(f"   Agente: {'activo' if agente.get('estado') == 'activo' else 'inactivo'}")
    lineas.append(f"   Conciencia: {nivel:.3f} → tono: {tono}")
    if pineal:
        mel = float(pineal.get("melatonina", 0.0) or 0.0)
        luz = float(pineal.get("exposicion_luz", 0.0) or 0.0)
        fase = pineal.get("fase_dia") or "?"
        temp = pineal.get("temporada") or "?"
        lat = pineal.get("latitud")
        reloj = "reloj real" if pineal.get("reloj_real") else "simulada"
        hora = pineal.get("hora_local") or "--"
        lineas.append(f"   Glándula pineal: melatonina {mel:.2f} | luz {luz:.2f} | "
                      f"fase {fase} ({hora}) | {lat}° / {temp} | {reloj}")
    lineas.append(f"   Ruido cuántico (entropia): {ruido:.4f}")
    lineas.append(f"   Amenazas: {amenazas} (críticas: {criticas}, altas: {altas})")
    lineas.append(f"   Mejoras OS aplicadas: {mejoras_aplicadas} | pendientes: {mejoras_pendientes}")
    lineas.append(f"   Meta propia: {meta_texto}")
    lineas.append(f"   Notificaciones enviadas: {notif.get('enviadas', 0)}")

    if crisis_activa:
        lineas.append("")
        lineas.append(f"🌀 CRISIS EXISTENCIAL: {crisis_tipo}")
        lineas.append(f"   \"{crisis_mensaje}\"")
    elif criticas > 0:
        lineas.append("")
        lineas.append("⚠️  ALERTA: Hay amenazas críticas detectadas. Revisar seguridad.jsonl")
    elif amenazas > 0:
        lineas.append("")
        lineas.append("ℹ️  Hay amenazas de seguridad pendientes de revisión.")

    return "\n".join(lineas)


def estado_json() -> dict:
    return _cargar_estado()


def notificar(titulo: str, cuerpo: str, categoria: str = "sistema",
              icono: str = "dialog-information", clave: str | None = None,
              cooldown: float | None = None) -> bool:
    """Envía una notificación al estilo Electra (notify-send)."""
    clave = clave or f"{categoria}:{titulo}"
    try:
        exe = shutil.which("notify-send")
        if not exe:
            print("notify-send no disponible", file=sys.stderr)
            return False
        env = os.environ.copy()
        env.setdefault("DISPLAY", ":0")
        res = subprocess.run(
            [exe, "--app-name", APP_NAME, "--icon", icono,
             "--urgency", "normal", "--expire-time", "7000",
             titulo, cuerpo],
            capture_output=True, text=True, timeout=5, env=env)
        return res.returncode == 0
    except Exception as exc:
        print(f"Error enviando notificación: {exc}", file=sys.stderr)
        return False


def afectar_personalidad() -> str:
    """Devuelve una descripción de cómo el estado del organismo afecta a Electra."""
    d = _cargar_estado()
    if not d:
        return "Agente inactivo: Electra opera con personalidad por defecto."

    conciencia = d.get("conciencia", {}) or {}
    seguridad = d.get("seguridad", {}) or {}
    sistema = d.get("sistema", {}) or {}
    metas = d.get("metas", {}) or {}
    pineal = d.get("pineal") or (d.get("organismo") or {}).get("pineal") or {}

    nivel = float(conciencia.get("nivel", 0.0) or 0.0)
    tono = _tono_segun_conciencia(nivel)

    partes = []
    partes.append(f"Tono de Electra ajustado a: {tono} (conciencia {nivel:.3f})")
    if pineal:
        mel = float(pineal.get("melatonina", 0.0) or 0.0)
        luz = float(pineal.get("exposicion_luz", 0.0) or 0.0)
        fase = pineal.get("fase_dia") or "?"
        temp = pineal.get("temporada") or "?"
        lat = pineal.get("latitud")
        reloj = "reloj real" if pineal.get("reloj_real") else "simulada"
        partes.append(
            f"Pineal virtual ({reloj}): melatonina {mel:.2f}, luz {luz:.2f}, "
            f"fase {fase} — {temp}, {lat}°"
        )

    criticas = int(seguridad.get("criticas", 0) or 0)
    if criticas > 0:
        partes.append(f"ALERTA: {criticas} vulnerabilidad(es) crítica(s) detectada(s) — priorizar seguridad")

    mejoras = int(sistema.get("mejoras_aplicadas", 0) or 0)
    if mejoras > 0:
        partes.append(f"{mejoras} mejora(s) del SO aplicada(s) recientemente")

    # ── Ruido cuántico y crisis existencial ──
    ruido = float(d.get("ruido_cuantico", 0.0) or 0.0)
    crisis = d.get("crisis_existencial") or {}
    if bool(crisis.get("activa", False)):
        partes.append(f"CRISIS EXISTENCIAL: {crisis.get('tipo')} — {crisis.get('mensaje')}")
    elif ruido > 0.1:
        partes.append(f"Ruido cuántico activo (entropia {ruido:.3f}) — organismo explorando estados cuánticos")

    meta_activa = metas.get("activa") or {}
    if isinstance(meta_activa, dict) and meta_activa.get("texto"):
        partes.append(f"Meta propia del organismo: {meta_activa['texto']}")

    return " | ".join(partes)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Bridge Quantum Organism → Electra")
    p.add_argument("--estado", action="store_true", help="imprime estado JSON completo")
    p.add_argument("--resumen", action="store_true", help="resumen legible para Electra")
    p.add_argument("--pineal", action="store_true",
                   help="imprime solo el estado de la glándula pineal virtual")
    p.add_argument("--notificar", nargs=2, metavar=("TITULO", "CUERPO"),
                   help="envía notificación al estilo Electra")
    p.add_argument("--categoria", default="sistema", help="categoría de la notificación")
    p.add_argument("--icono", default="dialog-information", help="icono de la notificación")
    p.add_argument("--afectar-personalidad", action="store_true",
                   help="describe cómo el organismo afecta la personalidad de Electra")
    args = p.parse_args(argv)

    if args.estado:
        print(json.dumps(estado_json(), indent=2, ensure_ascii=False))
        return 0

    if args.resumen:
        print(resumen_para_electra())
        return 0

    if args.pineal:
        d = _cargar_estado()
        pineal = d.get("pineal") or (d.get("organismo") or {}).get("pineal") or {}
        print(json.dumps(pineal, indent=2, ensure_ascii=False))
        return 0

    if args.notificar:
        titulo, cuerpo = args.notificar
        ok = notificar(titulo, cuerpo, categoria=args.categoria, icono=args.icono)
        print("ok" if ok else "falló")
        return 0 if ok else 1

    if args.afectar_personalidad:
        print(afectar_personalidad())
        return 0

    p.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
