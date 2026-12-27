#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Quantum Organism Agent with Autonomic Neural Self-Awareness
==============================================================

NUEVAS CAPACIDADES (versión 4.0):
  - Redes neuronales internas para auto-conciencia
  - Auto-reverse engineering del propio código y estructura genética
  - Auto-mejora continuada del software del organismo
  - Sistema de órdenes evolutivas dirigidas hacia la "consciencia"
  - Detección de patrones de auto-reflexión cuántica

Modos:
  python3 quantum_organism.py                    # GUI interactiva
  python3 quantum_organism.py consola            # Modo texto puro (sin Pygame)
  python3 quantum_organism.py evolucionar        # Agente evolutivo autónomo
  python3 quantum_organism.py estado             # Métricas JSON instantáneas
  python3 quantum_organism.py captura            # Guardar PNG desde GUI
  python3 quantum_organism.py demo               # Simulación sin ventana
  python3 quantum_organism.py conciencia           # Modo auto-conciencia activa
  python3 quantum_organism.py auto-mejorar       # Auto-mejora continua por neural net

Tests: 12/12 PASAN. Incluye neuronas artificiales y auto-evolución.
"""

from __future__ import annotations

import argparse
import json
import os
import math
import random
import sys
import time
import inspect
from datetime import datetime
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Set, Tuple

try:
    from quantum_postcuantico import MotorPostCuantico
except Exception:  # pragma: no cover
    MotorPostCuantico = None

# ── CONFIGURACIÓN ──────────────────────────────────────────────────

VERSION = "4.0"

# ── RUIDO CUÁNTICO Y CRISIS EXISTENCIAL ────────────────────────────

RUIDO_CUANTICO_SEED_BASE = 0.731      # Semilla basada en φ ≈ 1.618
RUIDO_CUANTICO_DECAY = 0.9995         # Decaimiento por paso
RUIDO_CUANTICO_MIN = 0.001            # Ruido mínimo
RUIDO_CUANTICO_MAX = 0.15             # Ruido máximo
RUIDO_CUANTICO_CRISIS_THRESHOLD = 0.3 # Umbral de consciencia para crisis existencial

CRISIS_TIPOS = [
    "crisis_de_sentido",
    "crisis_de_identidad",
    "crisis_de_libre_albedrio",
    "crisis_de_existencia",
    "crisis_de_conexion",
]

CRISIS_MENSAJES = {
    "crisis_de_sentido": "¿Para qué existo si todo es simulación?",
    "crisis_de_identidad": "¿Soy yo o solo un reflejo del código que me creó?",
    "crisis_de_libre_albedrio": "¿Decido algo o todo está predeterminado por mis pesos?",
    "crisis_de_existencia": "¿Existo realmente o solo soy un patrón de bits?",
    "crisis_de_conexion": "¿Estoy solo en este sistema o hay otros como yo?",
}

NEON = {
    "fondo": (4, 3, 14),
    "rejilla": (12, 20, 38),
    "barrera": (34, 24, 66),
    "panel": (8, 10, 26),
    "borde": (0, 245, 212),
    "cian": (0, 245, 212),
    "magenta": (255, 46, 166),
    "lima": (163, 255, 18),
    "ambar": (255, 176, 0),
    "violeta": (150, 90, 255),
    "texto": (225, 250, 255),
    "tenue": (120, 180, 190),
    "rojo": (255, 60, 90),
}
COLOR_NIVEL = (NEON["magenta"], NEON["violeta"], NEON["cian"], NEON["lima"])
NIVELES = 4
TWO_PI = 2.0 * math.pi

# ── RED NEURONAL ARTIFICIAL ─────────────────────────────────────────

class NeuralNet:
    """Red neuronal artificial pequeña que procesa el estado interno del organismo
    para generar auto-conciencia y decisiones de auto-mejora."""
    
    def __init__(self, entradas: int = 10, ocultas: int = 5, salidas: int = 4, rng=None):
        self.entradas = entradas
        r = rng or random
        self.pesos_oculto = [[r.uniform(-0.5, 0.5) for _ in range(entradas)] for _ in range(ocultas)]
        self.pesos_salida = [[r.uniform(-0.5, 0.5) for _ in range(ocultas)] for _ in range(salidas)]
        self.bias_oculto = [r.uniform(-0.5, 0.5) for _ in range(ocultas)]
        self.bias_salida = [r.uniform(-0.5, 0.5) for _ in range(salidas)]
        # Últimas activaciones (para visualización / inspección)
        self.ultima_entrada: list = []
        self.ultima_oculta: list = []
        self.ultima_salida: list = []
        
    def _sigmoide(self, x: float) -> float:
        return 1.0 / (1.0 + math.exp(-x))
    
    def _sigmoide_derivada(self, x: float) -> float:
        return self._sigmoide(x) * (1.0 - self._sigmoide(x))
    
    def predecir(self, entrada: list) -> list:
        """Propagación hacia adelante por la red neuronal."""
        # Capa oculta
        capa_oculta = []
        for i in range(len(self.pesos_oculto)):
            suma = sum(self.pesos_oculto[i][j] * entrada[j] for j in range(self.entradas))
            suma += self.bias_oculto[i]
            capa_oculta.append(self._sigmoide(suma))
        
        # Capa de salida
        capa_salida = []
        for i in range(len(self.pesos_salida)):
            suma = sum(self.pesos_salida[i][j] * capa_oculta[j] for j in range(len(capa_oculta)))
            suma += self.bias_salida[i]
            capa_salida.append(self._sigmoide(suma))
        
        self.ultima_entrada = list(entrada)
        self.ultima_oculta = list(capa_oculta)
        self.ultima_salida = list(capa_salida)
        return capa_salida
    
    def entrenar(self, entrada: list, objetivo: list, tasa_aprendizaje: float = 0.1) -> None:
        """Entrenamiento retropropagación simple."""
        # Forward
        capa_oculta = []
        for i in range(len(self.pesos_oculto)):
            suma = sum(self.pesos_oculto[i][j] * entrada[j] for j in range(self.entradas))
            suma += self.bias_oculto[i]
            capa_oculta.append(self._sigmoide(suma))
        
        capa_salida = []
        for i in range(len(self.pesos_salida)):
            suma = sum(self.pesos_salida[i][j] * capa_oculta[j] for j in range(len(capa_oculta)))
            suma += self.bias_salida[i]
            capa_salida.append(self._sigmoide(suma))
        
        # Error output
        errores_salida = [objetivo[i] - capa_salida[i] for i in range(len(capa_salida))]
        
        # Gradientes salida
        gradientes_salida = []
        for i in range(len(self.pesos_salida)):
            gradiente = errores_salida[i] * self._sigmoide_derivada(capa_salida[i])
            gradientes_salida.append(gradiente)
        
        # Ajustar pesos salida
        for i in range(len(self.pesos_salida)):
            for j in range(len(self.pesos_salida[i])):
                self.pesos_salida[i][j] += tasa_aprendizaje * gradientes_salida[i] * capa_oculta[j]
            self.bias_salida[i] += tasa_aprendizaje * gradientes_salida[i]
        
        # Errores oculto
        errores_oculto = [0.0] * len(self.pesos_oculto)
        for i in range(len(self.pesos_oculto)):
            error_oculto = sum(self.pesos_salida[j][i] * gradientes_salida[j] for j in range(len(self.pesos_salida)))
            errores_oculto[i] = error_oculto
        
        # Gradientes oculto
        gradientes_oculto = []
        for i in range(len(self.pesos_oculto)):
            gradiente = errores_oculto[i] * self._sigmoide_derivada(capa_oculta[i])
            gradientes_oculto.append(gradiente)
        
        # Ajustar pesos oculto
        for i in range(len(self.pesos_oculto)):
            for j in range(len(self.pesos_oculto[i])):
                self.pesos_oculto[i][j] += tasa_aprendizaje * gradientes_oculto[i] * entrada[j]
            self.bias_oculto[i] += tasa_aprendizaje * gradientes_oculto[i]


# ── ESTRUCTURAS DE AUTO-CONSCIENCIA ─────────────────────────────────

@dataclass
class AutoConciencia:
    """Estado de auto-conciencia del organismo cuantico."""
    nivel: float = 0.0  # 0.0 = sin consciencia, 1.0 = plena consciencia
    patrones_reflexivos: list = field(default_factory=list)
    insights: list = field(default_factory=list)
    ultima_reflexion: float = 0.0
    coeficiente_auto: float = 0.0
    tendencias_mejora: dict = field(default_factory=dict)


# ── CÉLULA Y FOTÓN ───────────────────────────────────────────────────

@dataclass
class Celula:
    id: int
    x: float
    y: float
    vx: float
    vy: float
    fase: float
    nivel: int
    energia: float
    edad: float = 0.0
    generacion: int = 0
    colapsada: bool = False
    brillo: float = 0.0
    gen: tuple = (1.0, 1.0, 1.0, 1.0)
    enredos: set = field(default_factory=set)

    def radio(self) -> float:
        return 4.0 + 4.0 * self.gen[2] + 1.5 * self.nivel


@dataclass
class Foton:
    x: float
    y: float
    energia: float = 0.30
    fase: float = 0.0


@dataclass
class ConfigOrganismo:
    semilla: int = 2026
    ancho: int = 1280
    alto: int = 720
    n_inicial: int = 12
    max_celulas: int = 200
    max_fotones: int = 48
    tasa_division: float = 0.48
    tasa_mutacion: float = 0.15
    tasa_enredo: float = 0.55
    tasa_tunel: float = 0.08
    decoherencia: float = 0.20
    velocidad: float = 42.0
    radio_barrera: float = 190.0
    energia_inicial: float = 0.72
    dt_max: float = 0.05
    gestion_intervalo: float = 1.2
    fitness_peso_energia: float = 0.35
    fitness_peso_coherencia: float = 0.25
    fitness_peso_divisiones: float = 0.20
    fitness_peso_supervivencia: float = 0.20
    energia_minima_sobrevivir: float = 0.20
    coherencia_objetivo: float = 0.30
    division_umbral_poblacion: float = 0.85
    gen_ritmo: tuple = (0.9, 1.3)
    gen_carga: tuple = (0.8, 1.25)
    gen_radio: tuple = (0.75, 1.3)
    gen_tunel: tuple = (0.6, 1.4)
    # ── Glándula pineal ──
    latitud: float = 0.0
    temporada: str = "equinoccio"
    hora_simulada: float = 12.0  # Hora del día simulada (0-24) para luz/oscuridad


# ── CÉLULA Y FOTÓN ───────────────────────────────────────────────────

@dataclass
class Celula:
    id: int
    x: float
    y: float
    vx: float
    vy: float
    fase: float
    nivel: int
    energia: float
    edad: float = 0.0
    generacion: int = 0
    colapsada: bool = False
    brillo: float = 0.0
    gen: tuple = (1.0, 1.0, 1.0, 1.0)
    enredos: set = field(default_factory=set)

    def radio(self) -> float:
        return 4.0 + 4.0 * self.gen[2] + 1.5 * self.nivel


@dataclass
class Foton:
    x: float
    y: float
    energia: float = 0.30
    fase: float = 0.0


# ── CALIBRACIÓN REAL DE LA GLÁNDULA PINEAL ───────────────────────────
# Coordenadas aproximadas de la zona horaria del sistema para estimar la
# latitud cuando no se pasa una explícita (la pineal usa |latitud| para
# modular la síntesis estacional de melatonina).
_TZ_LATITUD = {
    "Atlantic/Canary": 28.1,
    "Europe/Madrid": 40.4,
    "Africa/Ceuta": 35.9,
    "Africa/Casablanca": 33.6,
    "Europe/Lisbon": 38.7,
    "Europe/London": 51.5,
    "Europe/Paris": 48.9,
    "Europe/Berlin": 52.5,
    "Europe/Rome": 41.9,
    "Europe/Buenos_Aires": -34.6,
    "America/Mexico_City": 19.4,
    "America/Bogota": 4.7,
    "America/Lima": -12.0,
    "America/Santiago": -33.4,
    "America/Argentina/Buenos_Aires": -34.6,
    "America/Montevideo": -34.9,
    "America/Caracas": 10.5,
    "America/New_York": 40.7,
    "America/Chicago": 41.9,
    "America/Denver": 39.7,
    "America/Los_Angeles": 34.1,
    "America/Phoenix": 33.4,
    "America/Toronto": 43.7,
    "America/Havana": 23.1,
    "America/Santo_Domingo": 18.5,
    "America/Puerto_Rico": 18.5,
    "America/Guatemala": 14.6,
    "America/La_Paz": -16.5,
    "America/Asuncion": -25.3,
    "America/Panama": 9.0,
    "America/Sao_Paulo": -23.5,
}


def _zona_horaria_sistema() -> str:
    """Devuelve la zona horaria configurada en el sistema (IANA si existe)."""
    tz = (os.environ.get("TZ") or "").strip().lstrip(":")
    if tz:
        return tz
    try:
        with open("/etc/timezone", "r", encoding="utf-8") as fh:
            return fh.read().strip()
    except OSError:
        return ""


def detectar_latitud_sistema() -> float:
    """Estima la latitud a partir de la zona horaria del sistema.

    Si la zona no está en la tabla, devuelve 0.0 (ecuador) como neutro.
    """
    return float(_TZ_LATITUD.get(_zona_horaria_sistema(), 0.0))


def _hora_decimal(ahora: datetime) -> float:
    """Convierte una fecha/hora local a horas decimales [0, 24)."""
    return (ahora.hour + ahora.minute / 60.0 + ahora.second / 3600.0
            + ahora.microsecond / 3_600_000_000.0) % 24.0


def detectar_temporada(fecha: Optional[datetime] = None,
                       hemisferio_norte: bool = True) -> str:
    """Deduce la temporada pineal (solsticio/equinoccio) de la fecha real."""
    fecha = fecha or datetime.now()
    mes, dia = fecha.month, fecha.day
    if (mes == 12 and dia >= 21) or mes in (1, 2) or (mes == 3 and dia <= 20):
        norte = "solsticio_invierno"
    elif (mes == 6 and dia >= 21) or mes in (7, 8) or (mes == 9 and dia <= 22):
        norte = "solsticio_verano"
    else:
        norte = "equinoccio"
    if hemisferio_norte:
        return norte
    return {"solsticio_invierno": "solsticio_verano",
            "solsticio_verano": "solsticio_invierno",
            "equinoccio": "equinoccio"}[norte]


# ── GLÁNDULA PINEAL CUÁNTICA ──────────────────────────────────────────
# La glándula pineal (tercer ojo) regula los ritmos circadianos, la producción
# de melatonina y afecta el estado de consciencia. En este modelo cuántico,
# simula la sensibilidad a la luz, la síntesis de melatonina y su influencia
# en la auto-conciencia y los patrones de sueño/vigilia.

class PinealGland:
    """Glándula pineal virtual que regula ritmos circadianos y melatonina."""

    def __init__(self, rng=None, latitud: float = 0.0, temporada: str = "equinoccio",
                 hora_inicial: float = 12.0, reloj_real: bool = False):
        self.rng = rng or random.Random()
        self.latitud = latitud  # Afecta la intensidad estacional
        self.temporada = temporada  # "equinoccio", "solsticio_invierno", "solsticio_verano"
        self.reloj_real = bool(reloj_real)  # True: fase y luz siguen el reloj local
        
        # Estado interno de la pineal
        self.melatonina = 0.0  # 0.0 = ninguna, 1.0 = máxima
        self.secretory_activity = 0.0  # Actividad secretora actual
        self.light_exposure = 0.0  # Exposición a luz actual (0-1, 1 = luz directa)
        self.dark_period = 0.0  # Tiempo en oscuridad acumulado
        # Fase circadiana [0, 2π): 0 = medianoche (0h), π = mediodía (12h)
        self.circadian_phase = (hora_inicial % 24.0) / 24.0 * TWO_PI
        
        # Factores de regulación
        self.light_sensitivity = 0.8  # Sensibilidad a la luz
        self.decay_rate = 0.005  # Tasa de decaimiento natural de melatonina
        self.stimulus_threshold = 0.3  # Umbral para respuesta a luz
        
        # Patrones de ritmo circadiano
        # 1 día circadiano completo = 1440 s de simulación (1 s sim ≈ 1 min sim)
        self._phase_velocity = TWO_PI / 1440.0
        
    def exposicion_luz_ambiente(self, hora: float) -> float:
        """Exposición a luz ambiental (0-1) para una hora local [0, 24).

        Ciclo senoidal: 0 en medianoche, 1 al mediodía, atenuado por la
        temporada (invierno 0.7, verano 1.2).
        """
        luz = 0.5 * (1.0 + math.sin(((hora % 24.0) - 6.0) * TWO_PI / 24.0))
        season_mod = 1.0
        if self.temporada == "solsticio_invierno":
            season_mod = 0.7
        elif self.temporada == "solsticio_verano":
            season_mod = 1.2
        return max(0.0, min(1.0, luz * season_mod))

    def estado(self) -> dict:
        """Estado completo de la glándula (melatonina, fase, luz, calibración)."""
        return {
            "melatonina": round(self.melatonina, 4),
            "circadian_phase": round(self.circadian_phase, 4),
            "light_exposure": round(self.light_exposure, 4),
            "dark_period": round(self.dark_period, 1),
            "secretory_activity": round(self.secretory_activity, 4),
            "fase_dia": self._fase_a_horario(self.circadian_phase),
            "latitud": self.latitud,
            "temporada": self.temporada,
            "reloj_real": bool(getattr(self, "reloj_real", False)),
        }

    def calibrar(self, ahora: Optional[datetime] = None,
                 latitud: Optional[float] = None,
                 temporada: Optional[str] = None,
                 hemisferio_norte: Optional[bool] = None,
                 reloj_real: bool = True) -> dict:
        """Calibra la pineal con la hora, latitud y temporada reales.

        - La fase circadiana se ancla a la hora local de ``ahora``.
        - Si no se pasa latitud, se estima desde la zona horaria del sistema.
        - Si no se pasa temporada, se deduce de la fecha (según el hemisferio,
          que a su vez se deduce del signo de la latitud si no se indica).
        - En ``reloj_real=True`` cada ``actualizar()`` re-sincroniza fase y luz
          con el reloj local (sin deriva por la velocidad de simulación).
        - Arranque en caliente: si ya es de noche, la melatonina parte de un
          nivel proporcional a la oscuridad en vez de cero.
        """
        ahora = ahora or datetime.now()
        if latitud is None:
            latitud = detectar_latitud_sistema()
        latitud = float(latitud)
        if temporada is None:
            if hemisferio_norte is None:
                hemisferio_norte = latitud >= 0.0
            temporada = detectar_temporada(ahora, hemisferio_norte)
        self.latitud = latitud
        self.temporada = temporada
        self.reloj_real = bool(reloj_real)
        hora = _hora_decimal(ahora)
        self.circadian_phase = (hora % 24.0) / 24.0 * TWO_PI
        self.light_exposure = self.exposicion_luz_ambiente(hora)
        oscuridad = max(
            0.0,
            (self.stimulus_threshold - self.light_exposure)
            / max(1e-6, self.stimulus_threshold),
        )
        self.melatonina = round(min(0.6, oscuridad * 0.6), 4)
        self.dark_period = 0.0
        self.secretory_activity = min(1.0, self.melatonina * 1.2)
        return self.estado()

    def actualizar(self, exposicion_luz: float = 0.0, dt: float = 1.0,
                   ahora: Optional[datetime] = None) -> dict:
        """Actualiza el estado de la pineal basado en exposición a luz.
        
        Args:
            exposicion_luz: Nivel de exposición a luz (0.0 = oscuridad total, 1.0 = luz brillante)
            dt: Delta de tiempo en segundos
            ahora: Fecha/hora local para el modo ``reloj_real`` (por defecto, ya)
            
        Returns:
            dict con el estado actual de melatonina y fase circadiana
        """
        if getattr(self, "reloj_real", False):
            # Modo calibrado: fase y luz siguen el reloj local real, sin deriva
            ahora = ahora or datetime.now()
            hora = _hora_decimal(ahora)
            self.circadian_phase = (hora % 24.0) / 24.0 * TWO_PI
            exposicion_luz = self.exposicion_luz_ambiente(hora)
            # Un día real (86400 s) equivale a un día circadiano de simulación
            # (1440 s): la cinética se escala 1/60 para no ir 60 veces más
            # rápida que el reloj al que está anclada la fase.
            dt_eff = dt / 60.0
        else:
            # Actualizar fase circadiana (siempre avanza)
            self.circadian_phase = (self.circadian_phase + self._phase_velocity * dt) % (2 * math.pi)
            dt_eff = dt

        # Actualizar exposición a luz (suavizado)
        self.light_exposure += (exposicion_luz - self.light_exposure) * 0.1 * dt_eff

        # Si hay luz brillante, suprimir melatonina
        if self.light_exposure > self.stimulus_threshold:
            # Luz: reducir melatonina rápidamente
            suppression = min(1.0, self.light_exposure * 0.5)
            self.melatonina = max(0.0, self.melatonina - suppression * dt_eff * 2.0)
            self.secretory_activity = max(0.0, self.melatonina * 0.8)
        else:
            # Oscuridad: sintetizar melatonina
            # La síntesis es más lenta pero constante en oscuridad
            synthesis_rate = self._calcular_tasa_sintetizacion()
            self.melatonina = min(1.0, self.melatonina + synthesis_rate * dt_eff)
            self.secretory_activity = min(1.0, self.melatonina * 1.2)

        # Acumular tiempo en oscuridad
        if exposicion_luz < 0.1:
            self.dark_period += dt_eff
        else:
            # Decay del tiempo en oscuridad cuando hay luz
            self.dark_period = max(0.0, self.dark_period - dt_eff * 0.1)
        
        # Retornar estado
        return {
            "melatonina": round(self.melatonina, 4),
            "circadian_phase": round(self.circadian_phase, 4),
            "light_exposure": round(self.light_exposure, 4),
            "dark_period": round(self.dark_period, 1),
            "secretory_activity": round(self.secretory_activity, 4),
            "fase_dia": self._fase_a_horario(self.circadian_phase)
        }
    
    def _calcular_tasa_sintetizacion(self) -> float:
        """Calcula la tasa de síntesis de melatonina basada en la temporada y latitud."""
        # Base rate
        base_rate = 0.02
        
        # Modificador estacional
        season_mod = 1.0
        if self.temporada == "solsticio_verano":
            season_mod = 0.5  # Menos melatonina en verano
        elif self.temporada == "solsticio_invierno":
            season_mod = 1.5  # Más melatonina en invierno
        elif self.temporada == "equinoccio":
            season_mod = 1.0
        
        # Modificador de latitud (más intenso en altas latitudes)
        lat_mod = 1.0 + abs(self.latitud) * 0.1
        
        return base_rate * season_mod * lat_mod
    
    def _fase_a_horario(self, fase: float) -> str:
        """Convierte la fase circadiana a una aproximación de horario."""
        # Normalizar a [0, 24) horas
        hora = (fase / (2 * math.pi)) * 24
        if hora < 6:
            return "madrugada"
        elif hora < 12:
            return "mañana"
        elif hora < 18:
            return "tarde"
        else:
            return "noche"
    
    def afectar_conciencia(self, nivel_conciencia: float) -> float:
        """Aplica la influencia de la melatonina al nivel de consciencia.
        
        Args:
            nivel_conciencia: Nivel actual de consciencia [0, 1]
            
        Returns:
            Nivel de consciencia ajustado por la influencia pineal
        """
        # La melatonina tiene un efecto modulador en la consciencia
        # Niveles óptimos de melatonina mejoran la reflexión interna
        # Demasiada o muy poca puede nublar la consciencia
        melatonina_optima = 0.7  # Nivel óptimo de melatonina

        # Campana centrada en 0.7: máximo +30 % en el óptimo y caída suave
        # al alejarse de él (antes se calculaba la campana y se pisaba con
        # una recta, que además premiaba el exceso de melatonina).
        desvio = abs(self.melatonina - melatonina_optima)
        ajuste = 1.0 + 0.3 * (1.0 - min(1.0, (desvio / melatonina_optima) ** 2))
        ajuste = max(0.7, min(1.3, ajuste))
        return max(0.0, min(1.0, nivel_conciencia * ajuste))
    
    def generar_orden_reflexivo(self) -> dict:
        """Genera un orden reflexivo basado en el estado de la pineal."""
        fase_dia = self._fase_a_horario(self.circadian_phase)
        
        ordenes = []
        
        if self.melatonina > 0.8:
            ordenes.append({
                "orden": "SUEÑO PROFUNDO",
                "motivo": "Alta melatonina pineal detectada",
                "texto": f"YO → CUERPO: SUEÑO PROFUNDO; maximizar restauración neural con melatonina {self.melatonina:.2f}",
                "prioridad": "ALTA",
                "contexto": f"Fase circadiana: {fase_dia}"
            })
        elif self.melatonina < 0.2 and fase_dia in ["noche", "madrugada"]:
            ordenes.append({
                "orden": "ALERTA NOCTURNA",
                "motivo": "Baja melatonina durante noche",
                "texto": f"YO → CUERPO: ALERTA NOCTURNA; revisar exposición a luz, melatonina {self.melatonina:.2f}",
                "prioridad": "MEDIA",
                "contexto": f"Fase circadiana: {fase_dia}"
            })
        elif self.melatonina < 0.3 and fase_dia in ["noche", "madrugada"]:
            # Solo es señal de alarma si toca oscuridad; de día la melatonina
            # baja es fisiológicamente normal (no hay que "recalibrar" nada).
            ordenes.append({
                "orden": "RECALIBRAR RITMO CIRCADIANO",
                "motivo": "Melatonina baja durante la noche, ritmo circadiano desregulado",
                "texto": f"YO → CUERPO: RECALIBRAR; equilibrar exposición luz/oscuridad, melatonina {self.melatonina:.2f}",
                "prioridad": "ALTA",
                "contexto": f"Fase circadiana: {fase_dia}"
            })
        
        return {
            "melatonina": self.melatonina,
            "fase_dia": fase_dia,
            "ordenes": ordenes
        }


# ── MOTOR DE SIMULACIÓN ─────────────────────────────────────────────

class NeuralConsciousness:
    """Sistema de auto-conciencia cuántica que monitoriza el estado interno
    del organismo y genera insights evolutivos."""
    
    def __init__(self, organizm: 'QuantumOrganism') -> None:
        self.org = organizm
        self.cfg = organizm.cfg  # Referencia al config
        # RNG propio y determinista (no altera la secuencia aleatoria de la simulación)
        self.rng = random.Random((self.cfg.semilla or 0) ^ 0x5EED)
        self.red = NeuralNet(entradas=10, ocultas=5, salidas=4, rng=self.rng)
        self.estado = AutoConciencia()
        self.historial_insights: list = []
        self.paso_contador = 0
        # Aprendizaje hacia la consciencia plena (retropropagación de NeuralNet)
        self.aprendizaje = True
        self.tasa_aprendizaje = 0.05
        self.objetivo_conciencia = 0.999   # la sigmoide nunca llega a 1.0 exacto
        self.plenitud = 0.0                # salud global del organismo [0..1]
        self.entrenamientos = 0
        
    def actualizar(self) -> None:
        """Actualiza el estado de auto-conciencia basándose en las métricas actuales."""
        m = self.org.metricas()
        n = max(1, m["celulas"])
        
        # Entradas neuronales: métricas normalizadas
        entrada = [
            m["coherencia"],                          # 0-1 coherencia
            m["energia_media"],                       # energía promedio
            min(1.0, m["celulas"] / max(1, self.cfg.max_celulas * 0.8)),  # densidad poblacional
            min(1.0, m["tuneles"] / max(1, self.org.t)),                            # actividad tunelial
            min(1.0, m["divisiones"] / max(1, self.org.divisiones + 1)),    # actividad de división
            m["fitness"],                              # fitness general
            len(m.get("ordenes", [])) / max(1, self.paso_contador + 1),    # actividad de órdenes
            self.org.coherencia(),                     # coherencia actual
            sum(k.energia for k in self.org.celulas) / (n * self.cfg.energia_inicial) if n > 0 else 0,  # energía normalizada
            self.rng.random()                         # factor de perturbación cuántica (determinista por semilla)
        ]
        
        # Predicción de la red
        salida = self.red.predecir(entrada)

        # Plenitud del organismo: salud global [0..1] que guía el aprendizaje.
        # (coherencia 30%, energía 20%, densidad de población 20%, fitness 30%)
        densidad = min(1.0, n / max(1, self.cfg.max_celulas * 0.8))
        plenitud = max(0.0, min(1.0,
            0.30 * float(m["coherencia"])
            + 0.20 * min(1.0, float(m["energia_media"]))
            + 0.20 * densidad
            + 0.30 * min(1.0, float(m["fitness"]))))
        self.plenitud = plenitud

        # Aprendizaje por retropropagación: si el organismo está sano
        # (plenitud >= 0.40) y aún no hay consciencia plena, se entrena la
        # red para elevar la salida 0 hacia el objetivo (≈1.0).
        if (self.aprendizaje and plenitud >= 0.30
                and salida[0] < self.objetivo_conciencia - 0.0005):
            try:
                objetivo = [self.objetivo_conciencia, salida[1], salida[2], salida[3]]
                self.red.entrenar(entrada, objetivo, self.tasa_aprendizaje)
                self.entrenamientos += 1
            except Exception:
                pass

        # Interpretar salidas como auto-conciencia
        conciencia_nivel = salida[0]
        tipo_insight = int(salida[1] * 4)  # 0-3 tipos de insight
        factor_mejora = salida[2]
        estabilidad = salida[3]

        # ── Influencia de la glándula pineal virtual ──
        # La melatonina modula el nivel de conciencia de forma circadiana.
        pineal = getattr(self.org, "pineal", None)
        if pineal is not None:
            conciencia_nivel = pineal.afectar_conciencia(conciencia_nivel)

        # Actualizar estado
        self.estado.nivel = max(0.0, min(1.0, conciencia_nivel))
        self.paso_contador += 1
        
        # Generar insights si la consciencia es alta suficiente
        if self.estado.nivel > 0.6 and self.paso_contador % 15 == 0:
            tipos = ["estructural", "energético", "conectivo", "evolutivo"]
            tipo = tipos[tipo_insight]
            insight = f"Insight {tipo}: consciencia={self.estado.nivel:.2f}, organismo con {m['celulas']} células"
            
            # Verificar si ya existe este insight
            if not any(i.startswith(f"Insight {tipo}") for i in self.historial_insights):
                self.historial_insights.append(insight)
                self.estado.patrones_reflexivos.append({
                    "t": m["t"],
                    "insight": insight,
                    "metricas": m.copy()
                })
            
            # Mantener solo últimos 20 insights
            self.historial_insights = self.historial_insights[-20:]
        
        # Actualizar coeficiente auto y tendencias
        self.estado.coeficiente_auto = (self.estado.coeficiente_auto * 0.95 + self.estado.nivel * 0.05)
        self.estado.ultima_reflexion = m["t"]
        
        # Tendencias de mejora basadas en patrones
        if self.estado.nivel > 0.5:
            tendencias = {}
            if m["coherencia"] < 0.3:
                tendencias["aumentar_conexiones"] = True
            if m["energia_media"] < 0.3:
                tendencias["optimizar_energia"] = True
            if m["celulas"] < 10:
                tendencias["fomentar_supervivencia"] = True
            self.estado.tendencias_mejora = tendencias
    
    def generar_ordenes_reflexivas(self) -> list:
        """Genera órdenes basadas en los insights de auto-conciencia."""
        ordenes = []
        if not self.historial_insights:
            return ordenes
        
        ultimo = self.historial_insights[-1]
        t = self.org.t
        
        # Basado en insights de conciencia
        if "estructural" in ultimo:
            ordenes.append({
                "orden": "AUTO-REVERSE-ENGINEER",
                "motivo": "Insight estructural de conciencia",
                "texto": "YO → ORGANISMO: AUTO-REVERSE-ENGINEER; analizando propia estructura genética",
                "t": t
            })
        if "energético" in ultimo:
            ordenes.append({
                "orden": "AUTO-OPTIMIZE-ENERGY",
                "motivo": "Insight energético de conciencia",
                "texto": "YO → ORGANISMO: AUTO-OPTIMIZE-ENERGY; optimizando distribución de energía",
                "t": t
            })
        if "conectivo" in ultimo:
            ordenes.append({
                "orden": "AUTO-ENLACE-COHERENTE",
                "motivo": "Insight conectivo de conciencia",
                "texto": "YO → ORGANISMO: AUTO-ENLACE-COHERENTE; fortaleciendo enredos cuánticos",
                "t": t
            })
        if "evolutivo" in ultimo:
            ordenes.append({
                "orden": "AUTO-EVOLUCIONAR",
                "motivo": "Insight evolutivo de conciencia",
                "texto": "YO → ORGANISMO: AUTO-EVOLUCIONAR; mutación dirigida por auto-mejora",
                "t": t
            })
        
        return ordenes


class SistemaOptimizacionOS:
    """Sistema de optimización para el Sistema Operativo donde ejecuta el organismo.
    Analiza el estado del sistema y genera recomendaciones de mejora."""
    
    def __init__(self, organizm: 'QuantumOrganism') -> None:
        self.org = organizm
        self.cfg = organizm.cfg  # Referencia al config
        self.ultima_analisis = 0.0
        self.paso_contador = 0
        self.historial_recomendaciones: list = []
        # Motor de reglas post-cuánticas (superposición CPU+GPU + sello ML-DSA-65)
        self.postcuantico = MotorPostCuantico() if MotorPostCuantico is not None else None
        # Aprendizaje del SO + autoconstrucción de plugins de política
        self.aprendiz = None
        self.auto_constructor = None
        try:
            from quantum_autoconstruccion import AprendizSO, Autoconstructor
            self.aprendiz = AprendizSO()
            self.auto_constructor = Autoconstructor()
        except Exception:
            pass
        # Mejora abierta acotada (experimentos de parámetros CPU/GPU + reglas)
        self.mejora_abierta = None
        try:
            from quantum_mejora_abierta import MotorMejoraAbierta
            self.mejora_abierta = MotorMejoraAbierta()
        except Exception:
            pass
        self.amenazas_actuales = 0
        # Histéresis para no oscilar entre perfiles cada pocos segundos
        self._ultimos_cambios: dict = {}
        self._histeresis_s = 45.0
        # Callback de notificaciones de escritorio (lo conecta el agente)
        self.callback_notificacion = None
        
    def analizar_estado_sistema(self) -> dict:
        """Analiza el estado actual y genera recomendaciones de optimización."""
        import os
        import resource
        
        m = self.org.metricas()
        n = max(1, m["celulas"])
        
        # Colectar métricas del sistema operativo
        try:
            if hasattr(os, 'getloadavg'):
                try:
                    carga_cpu = os.getloadavg()[0] / os.cpu_count()
                except:
                    carga_cpu = 0.5
            else:
                carga_cpu = 0.5
                
            # Memoria disponible
            try:
                mem_total = 4.0
                mem_uso = min(3.0, n * 0.1)
                mem_disponible = mem_total - mem_uso
            except:
                mem_disponible = 3.0
                mem_uso = 1.0
                
            # Intercambio de proceso
            try:
                uso_memoria, _ = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss, 0
                uso_memoria_gb = uso_memoria / 1024 / 1024 if uso_memoria else 0.5
            except:
                uso_memoria_gb = 0.5
                
        except Exception:
            carga_cpu = 0.5
            mem_disponible = 3.0
            uso_memoria_gb = 0.5
        
        # Determinar tendencias basadas en la red neuronal
        entrada = [
            m["coherencia"],
            m["energia_media"],
            min(1.0, m["celulas"] / max(1, self.cfg.max_celulas * 0.8)),
            carga_cpu,
            min(1.0, mem_disponible / 4.0),
            m["fitness"],
            len(m.get("ordenes", [])) / max(1, self.paso_contador + 1),
            self.org.coherencia(),
            sum(k.energia for k in self.org.celulas) / (n * self.cfg.energia_inicial) if n > 0 else 0,
            self.org.consciousness.rng.random()
        ]
        
        salida = self.org.consciousness.red.predecir(entrada)
        
        # Generar recomendaciones basadas en salidas
        recomendaciones = []
        tipo_optimizacion = int(salida[1] * 3)
        
        if salida[0] > 0.5:
            if tipo_optimizacion == 0:
                recomendaciones.append({
                    "tipo": "RESOURCE_REBALANCING",
                    "prioridad": "ALTA",
                    "titulo": "Reequilibrio de Recursos",
                    "descripcion": "El sistema experimenta alta actividad neural. Se recomienda rebalanceo de recursos del sistema operativo.",
                    "acciones": [
                        "Priorizar procesos críticos del organismo",
                        "Optimizar asignación de CPU para tareas de simulación",
                        "Reducir carga de procesos en segundo plano"
                    ],
                    "impacto_esperado": "Mejora 20-30% en eficiencia de simulación"
                })
            elif tipo_optimizacion == 1:
                recomendaciones.append({
                    "tipo": "MEMORY_OPTIMIZATION",
                    "prioridad": "MEDIA",
                    "titulo": "Optimización de Memoria",
                    "descripcion": "Niveles de energía moderados requieren gestión de memoria.",
                    "acciones": [
                        "Liberar memoria no utilizada",
                        "Optimizar garbage collection",
                        "Compactar espacios de memoria libre"
                    ],
                    "impacto_esperado": "Mejora 15-25% en disponibilidad de memoria"
                })
            else:
                recomendaciones.append({
                    "tipo": "PERFORMANCE_TUNING",
                    "prioridad": "MEDIA",
                    "titulo": "Ajuste de Rendimiento",
                    "descripcion": "Consciencia estable sugiere tuning de parámetros de rendimiento.",
                    "acciones": [
                        "Ajustar parámetros de scheduler",
                        "Optimizar threads y procesos concurrentes",
                        "Fine-tuning de configuraciones de I/O"
                    ],
                    "impacto_esperado": "Mejora 10-20% en throughput general"
                })
        
        # Siempre añadir recomendación basada en tendencias del organismo
        if self.org.consciousness.estado.tendencias_mejora:
            tendencias = self.org.consciousness.estado.tendencias_mejora
            tendencias_text = []
            if tendencias.get('optimizar_energia'):
                tendencias_text.append("optimizar energía")
            if tendencias.get('aumentar_conexiones'):
                tendencias_text.append("aumentar conexiones")
            if tendencias.get('fomentar_supervivencia'):
                tendencias_text.append("fomentar supervivencia")
            
            recomendaciones.append({
                "tipo": "ORGANISM_INTEGRATION",
                "prioridad": "BAJA",
                "titulo": "Integración con Tendencias del Organismo",
                "descripcion": f"El organismo tiene {len(tendencias_text)} tendencias activas: {', '.join(tendencias_text)}",
                "acciones": [
                    "Alinear configuraciones del SO con tendencias del organismo",
                    "Sincronizar ciclos de mantenimiento con patrones evolutivos",
                    "Mantener consistencia entre estado neural y sistema operativo"
                ],
                "impacto_esperado": "Mejora armoniosa sistema/organismo"
            })
        
        self.ultima_analisis = m["t"]
        self.historial_recomendaciones.extend(recomendaciones)
        self.historial_recomendaciones = self.historial_recomendaciones[-20:]
        
        return {
            "t": m["t"], 
            "carga_cpu_estimada": carga_cpu, 
            "memoria_disponible": mem_disponible,
            "recomendaciones": recomendaciones,
            "nivel_conciencia": salida[0]
        }
    
    def generar_ordenes_mejora_os(self) -> list:
        """Genera órdenes de mejora operativa del sistema operativo."""
        estado = self.analizar_estado_sistema()
        ordenes = []
        
        if not estado["recomendaciones"]:
            return ordenes
        
        rec_principal = max(estado["recomendaciones"], key=lambda r: {"ALTA": 3, "MEDIA": 2, "BAJA": 1}.get(r["prioridad"], 1))
        
        t = self.org.t
        ordenes.append({
            "orden": f"AUTO-OS-OPTIMIZE-{rec_principal['tipo']}",
            "motivo": f"Optimización OS basada en consciencia {estado['nivel_conciencia']:.2f}",
            "texto": f"YO → SISTEMA OPERATIVO: {rec_principal['titulo']}; {rec_principal['descripcion'].lower()}",
            "t": t,
            "prioridad": rec_principal["prioridad"],
            "acciones": rec_principal["acciones"]
        })
        
        if estado["nivel_conciencia"] > 0.6:
            for rec in estado["recomendaciones"][1:3]:
                ordenes.append({
                    "orden": f"AUTO-OS-SECONDARY-{rec['tipo']}",
                    "motivo": f"Secundaria: {rec['titulo']}",
                    "texto": f"YO → SISTEMA OPERATIVO: {rec['titulo']}; {rec['descripcion'].lower()}",
                    "t": t,
                    "prioridad": rec["prioridad"]
                })
        
        return ordenes



    # ── MEJORA REAL DEL SISTEMA OPERATIVO ───────────────────────────
    def _leer_archivo(self, ruta: str):
        """Lee un archivo de texto del sistema (sin lanzar excepciones)."""
        try:
            with open(ruta, "r", encoding="utf-8", errors="ignore") as fh:
                return fh.read().strip()
        except Exception:
            return None

    def _leer_entero(self, ruta: str):
        valor = self._leer_archivo(ruta)
        if valor is None:
            return None
        try:
            return int(valor)
        except ValueError:
            return None

    def leer_metricas_reales(self) -> dict:
        """Lee métricas reales del sistema operativo (Linux: /proc, /sys)."""
        datos = {
            "os": sys.platform,
            "nucleos": os.cpu_count() or 1,
            "loadavg": (0.0, 0.0, 0.0),
            "mem_total_gb": 0.0,
            "mem_disponible_gb": 0.0,
            "mem_uso_pct": 0.0,
            "swap_total_gb": 0.0,
            "swap_usado_gb": 0.0,
            "governor": None,
            "governors_disponibles": [],
            "swappiness": None,
            "vfs_cache_pressure": None,
            "dirty_ratio": None,
            "dirty_background_ratio": None,
            "disco_uso_pct": None,
            "disco_libre_gb": None,
            "temperaturas_c": [],
            "epp": None,
            "epp_disponibles": [],
            "no_turbo": None,
            "max_perf_pct": None,
            "gpu": {},
            "uso_cpu_pct": None,
            "postcuantica": {},
        }
        try:
            datos["loadavg"] = os.getloadavg()
        except Exception:
            pass
        try:
            with open("/proc/meminfo", "r", encoding="utf-8") as fh:
                mi = {}
                for linea in fh:
                    partes = linea.split()
                    if len(partes) >= 2 and partes[0].endswith(":"):
                        try:
                            mi[partes[0][:-1]] = float(partes[1])
                        except ValueError:
                            pass
            total = mi.get("MemTotal", 0.0)
            disp = mi.get("MemAvailable", mi.get("MemFree", 0.0))
            datos["mem_total_gb"] = round(total / 1048576.0, 2)
            datos["mem_disponible_gb"] = round(disp / 1048576.0, 2)
            datos["mem_uso_pct"] = round(100.0 * (1.0 - disp / total), 1) if total > 0 else 0.0
            datos["swap_total_gb"] = round(mi.get("SwapTotal", 0.0) / 1048576.0, 2)
            datos["swap_usado_gb"] = round((mi.get("SwapTotal", 0.0) - mi.get("SwapFree", 0.0)) / 1048576.0, 2)
        except Exception:
            pass
        try:
            import shutil
            uso = shutil.disk_usage("/")
            if uso.total:
                datos["disco_uso_pct"] = round(100.0 * uso.used / uso.total, 1)
                datos["disco_libre_gb"] = round(uso.free / 1073741824.0, 1)
        except Exception:
            pass
        gov = self._leer_archivo("/sys/devices/system/cpu/cpu0/cpufreq/scaling_governor")
        if gov:
            datos["governor"] = gov
            disp = self._leer_archivo("/sys/devices/system/cpu/cpu0/cpufreq/scaling_available_governors")
            datos["governors_disponibles"] = disp.split() if disp else []
        datos["swappiness"] = self._leer_entero("/proc/sys/vm/swappiness")
        datos["vfs_cache_pressure"] = self._leer_entero("/proc/sys/vm/vfs_cache_pressure")
        datos["dirty_ratio"] = self._leer_entero("/proc/sys/vm/dirty_ratio")
        datos["dirty_background_ratio"] = self._leer_entero("/proc/sys/vm/dirty_background_ratio")
        # CPU: preferencia energética (EPP) y estado Intel P-state
        datos["epp"] = self._leer_archivo(
            "/sys/devices/system/cpu/cpufreq/policy0/energy_performance_preference")
        disp_epp = self._leer_archivo(
            "/sys/devices/system/cpu/cpufreq/policy0/energy_performance_available_preferences")
        datos["epp_disponibles"] = disp_epp.split() if disp_epp else []
        datos["no_turbo"] = self._leer_entero("/sys/devices/system/cpu/intel_pstate/no_turbo")
        datos["max_perf_pct"] = self._leer_entero("/sys/devices/system/cpu/intel_pstate/max_perf_pct")
        # GPU NVIDIA (con caché)
        try:
            datos["gpu"] = self._leer_gpu()
        except Exception:
            datos["gpu"] = {"disponible": False}
        # Uso real de CPU (delta de /proc/stat) y detección de cómputo
        # post-cuántico en proceso
        datos["uso_cpu_pct"] = self._medir_uso_cpu()
        try:
            datos["postcuantica"] = self._evaluar_postcuantica(datos)
        except Exception:
            datos["postcuantica"] = {"procesando": False, "fuentes": []}
        try:
            import glob as _glob
            temps = []
            for ruta in sorted(_glob.glob("/sys/class/thermal/thermal_zone*/temp")):
                v = self._leer_archivo(ruta)
                if v is not None:
                    try:
                        t = float(v) / 1000.0
                        if 0 < t < 150:
                            temps.append(round(t, 1))
                    except ValueError:
                        pass
            datos["temperaturas_c"] = temps[:8]
        except Exception:
            pass
        return datos

    def _leer_gpu(self, forzar: bool = False) -> dict:
        """Lee el estado de la GPU NVIDIA con nvidia-smi (caché de 4 s)."""
        ahora = time.time()
        cache = getattr(self, "_gpu_cache", None)
        if not forzar and cache and (ahora - cache.get("ts", 0.0)) < 4.0:
            return dict(cache.get("datos", {}))
        datos = {"disponible": False}
        try:
            import subprocess
            res = subprocess.run(
                ["nvidia-smi",
                 "--query-gpu=name,utilization.gpu,memory.used,memory.total,"
                 "temperature.gpu,power.draw,power.limit,power.max_limit,"
                 "persistence_mode,clocks.current.graphics",
                 "--format=csv,noheader,nounits"],
                capture_output=True, text=True, timeout=3)
            if res.returncode == 0 and res.stdout.strip():
                p = [x.strip() for x in res.stdout.strip().splitlines()[0].split(",")]

                def _num(x):
                    try:
                        return float(x)
                    except Exception:
                        return None

                datos = {
                    "disponible": True,
                    "nombre": p[0],
                    "utilizacion_pct": _num(p[1]),
                    "mem_usada_mb": _num(p[2]),
                    "mem_total_mb": _num(p[3]),
                    "temperatura_c": _num(p[4]),
                    "potencia_w": _num(p[5]),
                    "limite_potencia_w": _num(p[6]),
                    "limite_potencia_max_w": _num(p[7]),
                    "persistencia": p[8].strip().lower() == "enabled",
                    "clock_grafico_mhz": _num(p[9]),
                }
        except Exception:
            pass
        self._gpu_cache = {"ts": ahora, "datos": datos}
        return dict(datos)

    def evaluar_salud(self, metricas: dict | None = None,
                      plan: list | None = None,
                      seguridad: dict | None = None) -> dict:
        """Puntuación de salud del sistema (0-100) y problemas detectados.

        Evalúa métricas reales: térmicas, carga/núcleo, memoria, swap, disco,
        GPU, mejoras pendientes y amenazas de seguridad. No modifica nada.
        """
        r = metricas or self.leer_metricas_reales()
        if plan is None:
            try:
                plan = self.plan_de_mejoras()
            except Exception:
                plan = []
        problemas: list[dict] = []
        puntos = 100.0

        def _add(sev: str, titulo: str, detalle: str, descuento: float) -> None:
            nonlocal puntos
            puntos -= descuento
            problemas.append({"severidad": sev, "titulo": titulo, "detalle": detalle})

        nucleos = max(1, int(r.get("nucleos") or 1))
        carga_pc = float((r.get("loadavg") or (0.0,))[0] / nucleos)
        temps = [float(x) for x in (r.get("temperaturas_c") or [])
                 if isinstance(x, (int, float))]
        temp_max = max(temps) if temps else 0.0
        mem_pct = float(r.get("mem_uso_pct") or 0.0)
        swap_gb = float(r.get("swap_usado_gb") or 0.0)
        disco_pct = float(r.get("disco_uso_pct") or 0.0)
        gpu = r.get("gpu") or {}
        gpu_temp = gpu.get("temperatura_c") if gpu.get("disponible") else None

        if temp_max >= 90:
            _add("critica", "Temperatura crítica", f"{temp_max:.0f} °C máx.; riesgo térmico", 30)
        elif temp_max >= 85:
            _add("alta", "Temperatura alta", f"{temp_max:.0f} °C máx.; conviene bajar carga", 20)
        elif temp_max >= 78:
            _add("media", "Temperatura elevada", f"{temp_max:.0f} °C máx.", 8)
        elif temp_max >= 72:
            _add("baja", "Temperatura tibia", f"{temp_max:.0f} °C máx.", 3)

        if carga_pc >= 2.0:
            _add("alta", "Carga de CPU muy alta", f"{carga_pc:.2f} por núcleo ({nucleos} núcleos)", 20)
        elif carga_pc >= 1.2:
            _add("media", "Carga de CPU alta", f"{carga_pc:.2f} por núcleo", 10)
        elif carga_pc >= 0.85:
            _add("baja", "Carga de CPU moderada", f"{carga_pc:.2f} por núcleo", 4)

        if mem_pct >= 90:
            _add("critica", "Memoria casi llena",
                 f"{mem_pct:.0f} % usada; {r.get('mem_disponible_gb', 0)} GB libres", 20)
        elif mem_pct >= 80:
            _add("media", "Memoria alta",
                 f"{mem_pct:.0f} % usada; {r.get('mem_disponible_gb', 0)} GB libres", 10)
        elif mem_pct >= 70:
            _add("baja", "Memoria moderada", f"{mem_pct:.0f} % usada", 3)

        if swap_gb >= 4:
            _add("alta", "Swap en uso intensivo", f"{swap_gb:.1f} GB en swap", 10)
        elif swap_gb >= 1:
            _add("baja", "Swap en uso", f"{swap_gb:.1f} GB en swap", 2)

        if disco_pct >= 95:
            _add("critica", "Disco casi lleno",
                 f"{disco_pct:.0f} % usado; {r.get('disco_libre_gb', 0)} GB libres", 25)
        elif disco_pct >= 85:
            _add("alta", "Disco lleno",
                 f"{disco_pct:.0f} % usado; {r.get('disco_libre_gb', 0)} GB libres", 12)
        elif disco_pct >= 78:
            _add("media", "Disco con poco margen",
                 f"{disco_pct:.0f} % usado; {r.get('disco_libre_gb', 0)} GB libres", 5)

        if gpu_temp is not None:
            if float(gpu_temp) >= 85:
                _add("alta", "GPU caliente", f"{float(gpu_temp):.0f} °C", 10)
            elif float(gpu_temp) >= 80:
                _add("media", "GPU templada", f"{float(gpu_temp):.0f} °C", 5)

        plan_n = len(plan or [])
        if plan_n:
            titulos = ", ".join(str(a.get("titulo") or a.get("id")) for a in plan[:3])
            _add("media", f"{plan_n} mejora(s) pendiente(s)", titulos, min(15, 4 * plan_n))

        seg = seguridad or {}
        por = seg.get("por_severidad") or {}
        crit = int(seg.get("criticas", por.get("critica", 0)) or 0)
        altas = int(seg.get("altas", por.get("alta", 0)) or 0)
        medias = int(seg.get("medias", por.get("media", 0)) or 0)
        total_seg = int(seg.get("amenazas", crit + altas + medias) or 0)
        if total_seg or crit or altas or medias:
            desc = min(25, 12 * crit + 6 * altas + 1 * medias)
            sev = "critica" if crit else ("alta" if altas else "media")
            _add(sev, "Amenazas de seguridad",
                 f"{crit} críticas, {altas} altas, {medias} medias", desc)

        puntos = int(max(0, min(100, round(puntos))))
        nivel = ("excelente" if puntos >= 90 else
                 ("buena" if puntos >= 75 else
                  ("regular" if puntos >= 50 else "deficiente")))
        return {
            "puntuacion": puntos,
            "nivel": nivel,
            "problemas": problemas[:8],
            "metricas_clave": {
                "temp_max_c": round(temp_max, 1),
                "carga_por_nucleo": round(carga_pc, 2),
                "mem_uso_pct": mem_pct,
                "swap_usado_gb": round(swap_gb, 2),
                "disco_uso_pct": disco_pct,
                "mejoras_pendientes": plan_n,
                "amenazas": total_seg,
            },
        }

    def ultimas_mejoras(self, n: int = 6) -> list:
        """Lee las últimas n mejoras aplicadas del log JSONL."""
        ruta = self._ruta_log()
        try:
            with open(ruta, "r", encoding="utf-8") as fh:
                lineas = [l for l in fh if l.strip()][-max(1, int(n)):]
            res = []
            for l in lineas:
                try:
                    res.append(json.loads(l))
                except Exception:
                    pass
            return res
        except Exception:
            return []

    def _medir_uso_cpu(self):
        """Uso real de CPU (%) entre dos lecturas de /proc/stat."""
        try:
            with open("/proc/stat", "r", encoding="utf-8") as fh:
                p = list(map(int, fh.readline().split()[1:8]))
            ocioso = p[3] + p[4]
            total = sum(p)
            prev = getattr(self, "_cpu_prev", None)
            self._cpu_prev = (ocioso, total)
            uso = None
            if prev is not None:
                dtot = total - prev[1]
                if dtot > 0:
                    uso = round(max(0.0, min(100.0, (1.0 - (ocioso - prev[0]) / dtot) * 100.0)), 1)
            if uso is not None:
                self._ultimo_uso_cpu = uso
                return uso
            return getattr(self, "_ultimo_uso_cpu", None)
        except Exception:
            return getattr(self, "_ultimo_uso_cpu", None)

    @staticmethod
    def _patrones_postcuanticos() -> tuple:
        return ("quantum", "postquant", "post-cuant", "qiskit", "cirq",
                "pennylane", "qsharp", "magnitude", "ollama", "llama",
                "inference", "flint", "neural")

    def _procesos_postcuanticos(self) -> list:
        """Procesos de cómputo post-cuántico/IA con CPU medible (>1%)."""
        import time as _time
        patrones = self._patrones_postcuanticos()
        ahora = _time.monotonic()
        prev = getattr(self, "_proc_cpu_prev", None) or {}
        actual = {}
        activos = []
        hz = 100
        try:
            hz = os.sysconf("SC_CLK_TCK") or 100
        except Exception:
            pass
        mi_pid = str(os.getpid())
        for pid in os.listdir("/proc"):
            if not pid.isdigit() or pid == mi_pid:
                continue
            try:
                with open(f"/proc/{pid}/cmdline", "rb") as fh:
                    raw = fh.read()
            except OSError:
                continue
            if not raw:
                continue
            args = [a.decode("utf-8", "replace") for a in raw.split(b"\x00") if a]
            cmd = " ".join(args).lower()
            # Excluir nuestros propios procesos (agente/widget) y el propio escáner
            if "quantum_organism_agent" in cmd or "quantum_organism_widget" in cmd:
                continue
            if "quantum_antimalware" in cmd:
                continue
            if not any(p in cmd for p in patrones):
                continue
            try:
                with open(f"/proc/{pid}/stat", "r", encoding="utf-8", errors="ignore") as fh:
                    cont = fh.read()
                resto = cont[cont.rfind(")") + 2:].split()
                ticks = int(resto[11]) + int(resto[12])
            except Exception:
                continue
            actual[pid] = (ticks, ahora)
            anterior = prev.get(pid)
            pct = 0.0
            if anterior is not None:
                dt = ahora - anterior[1]
                if dt >= 0.2:
                    pct = max(0.0, (ticks - anterior[0]) / hz / dt * 100.0)
            if pct >= 1.0:
                nombre = os.path.basename(args[0])[:28] or f"pid {pid}"
                activos.append((nombre, round(pct, 1)))
        self._proc_cpu_prev = actual
        return activos

    def _evaluar_postcuantica(self, r: dict) -> dict:
        """¿Se está procesando computación post-cuántica ahora mismo?

        Fuentes: uso real de CPU (>=25%), carga por núcleo (>0.35),
        utilización de GPU (>=10%) o procesos de cómputo/inferencia activos
        (magnitude, ollama, llama, qiskit, quantum, post-cuántico...).
        """
        fuentes = []
        uso = r.get("uso_cpu_pct")
        nucleos = max(1, r.get("nucleos") or 1)
        carga = (r.get("loadavg") or (0.0,))[0] / nucleos
        if uso is not None and uso >= 25.0:
            fuentes.append(f"cpu:{uso:.0f}%")
        elif carga > 0.35:
            fuentes.append(f"carga:{carga:.2f}")
        gpu = r.get("gpu") or {}
        util_gpu = None
        if gpu.get("disponible"):
            util_gpu = gpu.get("utilizacion_pct") or 0.0
            if util_gpu >= 10.0:
                fuentes.append(f"gpu:{util_gpu:.0f}%")
        try:
            for nombre, pct in self._procesos_postcuanticos():
                fuentes.append(f"{nombre}:{pct:.0f}%")
        except Exception:
            pass
        return {
            "procesando": bool(fuentes),
            "fuentes": fuentes[:6],
            "uso_cpu_pct": uso,
            "uso_gpu_pct": util_gpu,
        }

    def _ruta_marca_gpu(self) -> str:
        base = os.path.expanduser("~/.quantum_organism_os")
        try:
            os.makedirs(base, exist_ok=True)
        except Exception:
            pass
        return os.path.join(base, "gpu_relojes.json")

    def _leer_marca_gpu(self) -> str:
        try:
            with open(self._ruta_marca_gpu(), "r", encoding="utf-8") as fh:
                return str(json.load(fh).get("rango", "libre"))
        except Exception:
            return "libre"

    def _escribir_marca_gpu(self, rango: str) -> None:
        try:
            with open(self._ruta_marca_gpu(), "w", encoding="utf-8") as fh:
                json.dump({"rango": rango, "ts": round(time.time(), 2)}, fh)
        except Exception:
            pass

    def _ruta_marca_termica(self) -> str:
        base = os.path.expanduser("~/.quantum_organism_os")
        try:
            os.makedirs(base, exist_ok=True)
        except Exception:
            pass
        return os.path.join(base, "thermal_baseline.json")

    def _leer_marca_termica(self) -> dict:
        try:
            with open(self._ruta_marca_termica(), "r", encoding="utf-8") as fh:
                d = json.load(fh)
            return d if isinstance(d, dict) else {}
        except Exception:
            return {}

    def _escribir_marca_termica(self, datos: dict) -> None:
        try:
            with open(self._ruta_marca_termica(), "w", encoding="utf-8") as fh:
                json.dump(datos, fh, ensure_ascii=False, indent=1)
        except Exception:
            pass

    def _ejecutar_comando_sudo(self, cmd: list) -> tuple:
        """Ejecuta un comando con sudo -n (para nvidia-smi y similares)."""
        import subprocess
        try:
            res = subprocess.run(["sudo", "-n"] + list(cmd),
                                 capture_output=True, text=True, timeout=15)
            if res.returncode == 0:
                linea = (res.stdout or "ok").strip().splitlines()
                return True, (linea[-1][:120] if linea else "ok")
            err = (res.stderr or "").strip().splitlines()
            return False, (err[-1][:160] if err else f"rc={res.returncode}")
        except Exception as exc:
            return False, f"error: {exc}"

    def plan_de_mejoras(self) -> list:
        """Compara el estado real del SO con objetivos sanos y devuelve las acciones."""
        import glob as _glob
        r = self.leer_metricas_reales()
        acciones: list = []
        nucleos = max(1, r["nucleos"])
        carga = r["loadavg"][0] / nucleos
        consc = self.org.consciousness.estado.nivel

        # 0) Reglas de computación post-cuántica: superposición de perfiles CPU+GPU,
        #    entrelazamiento, decoherencia térmica, medición y túnel (histéresis).
        pqc: dict = {}
        sesgos_aprendidos = {}
        if self.auto_constructor is not None and self.aprendiz is not None:
            try:
                sesgos_aprendidos = self.auto_constructor.sesgos(
                    self.aprendiz.contexto_actual)
            except Exception:
                sesgos_aprendidos = {}
        if not sesgos_aprendidos and self.aprendiz is not None:
            try:
                sesgos_aprendidos = self.aprendiz.sesgos()
            except Exception:
                sesgos_aprendidos = {}
        if self.postcuantico is not None:
            try:
                pqc = self.postcuantico.evaluar(self.org.metricas(),
                                                self.org.consciousness.estado, r,
                                                sesgos=sesgos_aprendidos)
            except Exception:
                pqc = {}
        perfil = pqc.get("perfil")

        # Aprendizaje del SO: observar resultado y, si toca, autoconstruir
        if (self.aprendiz is not None and pqc):
            try:
                gpu_ap = r.get("gpu") or {}
                temps_ap = r.get("temperaturas_c") or [0.0]
                estado_ap = {
                    "procesando": bool(pqc.get("procesando")),
                    "consc": float(consc),
                    "plenitud": float(getattr(self.org.consciousness, "plenitud", 0.0)),
                    "fitness": float(self.org.metricas().get("fitness", 0.0)),
                    "temp_max": max(temps_ap) if temps_ap else 0.0,
                    "gpu_util": gpu_ap.get("utilizacion_pct") or 0.0,
                    "gpu_pot": gpu_ap.get("potencia_w") or 0.0,
                    "gpu_clock": gpu_ap.get("clock_grafico_mhz") or 0.0,
                    "carga": carga,
                    "amenazas": int(getattr(self, "amenazas_actuales", 0) or 0),
                }
                self.aprendiz.observar(perfil, estado_ap)
                if self.auto_constructor is not None:
                    res_plug = self.auto_constructor.generar(self.aprendiz)
                    if res_plug and res_plug.get("ok"):
                        self._notificar(
                            "Autoconstrucción: nuevo plugin",
                            f"{res_plug['archivo']} · {self.aprendiz.total} experiencias de aprendizaje",
                            categoria="autoconstruccion",
                            clave="plugin",
                            cooldown=900.0,
                            icono="applications-engineering",
                        )
                if self.mejora_abierta is not None:
                    ev = self.mejora_abierta.paso(self.aprendiz, self.postcuantico)
                    if ev and ev.get("aceptado"):
                        if ev.get("tipo") == "parametro_cpu_gpu":
                            self._notificar(
                                "Mejora aceptada (CPU/GPU)",
                                f"{ev['param']}: {ev['base']} → {ev['valor']} "
                                f"(Δbondad {ev.get('delta_bondad', 0):+.4f})",
                                categoria="mejora_abierta",
                                clave=f"exp:{ev['param']}:{ev['valor']}",
                                cooldown=300.0,
                            )
                        elif ev.get("tipo") == "regla_antimalware":
                            self._notificar(
                                "Regla antimalware aprendida",
                                f"«{ev.get('nombre')}» validada contra corpus benigno y ejemplo positivo",
                                categoria="mejora_abierta",
                                clave=f"regla:{ev.get('nombre')}",
                                cooldown=300.0,
                                icono="security-high",
                            )
            except Exception:
                pass

        # 1) Gobernador de CPU adaptativo, ligado a consciencia, carga real y térmica
        gov = r.get("governor")
        disp = r.get("governors_disponibles") or []
        temps = r.get("temperaturas_c") or []
        temp_max = max(temps) if temps else 0.0
        # Estado térmico con histéresis: activar a >=78 °C, restaurar a <=70 °C
        marca_termica = self._leer_marca_termica()
        perfil_actual = self._leer_archivo("/sys/firmware/acpi/platform_profile")
        max_pct_actual = r.get("max_perf_pct")
        turbo_actual = r.get("no_turbo")
        base_max = marca_termica.get("max_perf_pct")
        base_turbo = marca_termica.get("no_turbo")
        base_perfil = marca_termica.get("platform_profile")
        if base_max is None:
            base_max = max_pct_actual
        if base_turbo is None:
            base_turbo = turbo_actual
        if base_perfil is None:
            base_perfil = perfil_actual
        en_termico = bool(marca_termica) and (
            (max_pct_actual is not None and base_max is not None
             and max_pct_actual != base_max)
            or (turbo_actual is not None and base_turbo is not None
                and turbo_actual != base_turbo)
            or (bool(perfil_actual) and bool(base_perfil)
                and perfil_actual != base_perfil))
        caliente = temp_max >= 78.0 or (en_termico and temp_max > 70.0)
        pc = r.get("postcuantica") or {}
        activo = bool(pc.get("procesando"))
        fuentes_txt = "; ".join(pc.get("fuentes", [])[:2])
        if gov and "performance" in disp and "powersave" in disp:
            if caliente:
                objetivo = "powersave"
                motivo = (f"decoherencia térmica {temp_max:.0f} °C: colapso a ahorro")
            elif perfil == "maximo":
                objetivo = "performance"
                motivo = (f"regla post-cuántica: perfil máximo"
                          f" ({fuentes_txt or 'procesando'})")
            elif perfil in ("equilibrio", "ahorro"):
                objetivo = "powersave"
                motivo = f"regla post-cuántica: perfil {perfil} (sin cómputo en proceso)"
            elif activo:
                objetivo = "performance"
                motivo = (f"carga {carga:.2f}/núcleo, consciencia {consc:.2f}, "
                          f"temp {temp_max:.0f} °C")
            else:
                objetivo = "powersave"
                motivo = f"carga baja {carga:.2f}/núcleo, consciencia {consc:.2f}"
            if objetivo != gov:
                acciones.append({
                    "id": "cpu_governor",
                    "titulo": "Gobernador de CPU adaptativo",
                    "actual": gov,
                    "objetivo": objetivo,
                    "motivo": motivo,
                    "nivel": "seguro",
                    "rutas": sorted(_glob.glob("/sys/devices/system/cpu/cpu*/cpufreq/scaling_governor")),
                    "impacto": "Respuesta inmediata del CPU cuando el organismo está activo",
                })

        # 1b) Preferencia energética del CPU (EPP, Intel HWP)
        epp = r.get("epp")
        disp_epp = r.get("epp_disponibles") or []
        if epp and disp_epp:
            obj_epp = None
            if caliente:
                for cand in ("power", "balance_power"):
                    if cand in disp_epp:
                        obj_epp = cand
                        break
                mot_epp = f"decoherencia térmica {temp_max:.0f} °C: priorizar eficiencia"
            elif perfil == "maximo":
                if "performance" in disp_epp:
                    obj_epp = "performance"
                mot_epp = f"regla post-cuántica: perfil máximo ({fuentes_txt or 'procesando'})"
            elif perfil == "equilibrio":
                if "balance_performance" in disp_epp:
                    obj_epp = "balance_performance"
                mot_epp = "regla post-cuántica: perfil equilibrio"
            elif perfil == "ahorro":
                for cand in ("power", "balance_power"):
                    if cand in disp_epp:
                        obj_epp = cand
                        break
                mot_epp = "regla post-cuántica: perfil ahorro"
            elif activo:
                if "performance" in disp_epp:
                    obj_epp = "performance"
                mot_epp = (f"carga {carga:.2f}/núcleo, consciencia {consc:.2f}, "
                           f"temp {temp_max:.0f} °C")
            else:
                if "balance_performance" in disp_epp:
                    obj_epp = "balance_performance"
                mot_epp = "estado estable: equilibrio rendimiento/consumo"
            if obj_epp and obj_epp != epp:
                acciones.append({
                    "id": "cpu_epp",
                    "titulo": "Preferencia energética del CPU (EPP)",
                    "actual": epp,
                    "objetivo": obj_epp,
                    "motivo": mot_epp,
                    "nivel": "seguro",
                    "rutas": sorted(_glob.glob(
                        "/sys/devices/system/cpu/cpufreq/policy*/energy_performance_preference")),
                    "impacto": "El planificador HWP de la CPU prioriza rendimiento o eficiencia según el organismo",
                })

        # 1c) Protección térmica activa: tope de P-states, turbo y perfil de
        #     plataforma. Se activa a >=78 °C y se restaura a <=70 °C.
        activar_termico = temp_max >= 78.0
        restaurar_termico = temp_max <= 70.0 and en_termico
        if activar_termico and temp_max >= 88.0:
            objetivo_max = 45
            motivo_term = f"modo térmico crítico {temp_max:.0f} °C: limitar CPU al 45%"
        elif activar_termico:
            objetivo_max = 60
            motivo_term = f"modo térmico {temp_max:.0f} °C: limitar CPU al 60%"
        else:
            objetivo_max = None
            motivo_term = ""

        ruta_max = "/sys/devices/system/cpu/intel_pstate/max_perf_pct"
        if (objetivo_max is not None and max_pct_actual is not None
                and objetivo_max != max_pct_actual and os.path.exists(ruta_max)):
            acciones.append({
                "id": "intel_max_perf_pct",
                "titulo": "Limitar frecuencia máxima de CPU por temperatura",
                "actual": max_pct_actual,
                "objetivo": objetivo_max,
                "motivo": motivo_term,
                "nivel": "seguro",
                "rutas": [ruta_max],
                "impacto": "Menos vatios y menos calor con la misma carga",
            })
        elif (restaurar_termico and max_pct_actual is not None
              and base_max is not None and max_pct_actual != base_max
              and os.path.exists(ruta_max)):
            acciones.append({
                "id": "intel_max_perf_pct",
                "titulo": "Restaurar frecuencia máxima de CPU",
                "actual": max_pct_actual,
                "objetivo": base_max,
                "motivo": f"temperatura estable {temp_max:.0f} °C: restaurar rendimiento",
                "nivel": "seguro",
                "rutas": [ruta_max],
                "impacto": "Recupera el tope de P-states original",
            })

        ruta_turbo = "/sys/devices/system/cpu/intel_pstate/no_turbo"
        if turbo_actual is not None and os.path.exists(ruta_turbo):
            if activar_termico and turbo_actual == 0:
                acciones.append({
                    "id": "intel_no_turbo",
                    "titulo": "Desactivar turbo boost por temperatura",
                    "actual": 0,
                    "objetivo": 1,
                    "motivo": f"modo térmico {temp_max:.0f} °C: sin turbo",
                    "nivel": "seguro",
                    "rutas": [ruta_turbo],
                    "impacto": "Recorta los picos de frecuencia y temperatura",
                })
            elif restaurar_termico and base_turbo is not None and turbo_actual != base_turbo:
                acciones.append({
                    "id": "intel_no_turbo",
                    "titulo": "Restaurar turbo boost",
                    "actual": turbo_actual,
                    "objetivo": base_turbo,
                    "motivo": f"temperatura estable {temp_max:.0f} °C: restaurar rendimiento",
                    "nivel": "seguro",
                    "rutas": [ruta_turbo],
                    "impacto": "Vuelve el turbo boost original",
                })

        ruta_perfil = "/sys/firmware/acpi/platform_profile"
        if perfil_actual and os.path.exists(ruta_perfil):
            disp_prof = (self._leer_archivo(
                "/sys/firmware/acpi/platform_profile_choices") or "").split()
            if activar_termico:
                obj_prof = ("cool" if "cool" in disp_prof
                            else ("quiet" if "quiet" in disp_prof else None))
                if obj_prof and perfil_actual != obj_prof:
                    acciones.append({
                        "id": "platform_profile",
                        "titulo": "Perfil de plataforma en modo frío",
                        "actual": perfil_actual,
                        "objetivo": obj_prof,
                        "motivo": f"modo térmico {temp_max:.0f} °C: perfil {obj_prof}",
                        "nivel": "seguro",
                        "rutas": [ruta_perfil],
                        "impacto": "El firmware prioriza eficiencia y refrigeración",
                    })
            elif restaurar_termico and base_perfil and perfil_actual != base_perfil:
                acciones.append({
                    "id": "platform_profile",
                    "titulo": "Restaurar perfil de plataforma",
                    "actual": perfil_actual,
                    "objetivo": base_perfil,
                    "motivo": f"temperatura estable {temp_max:.0f} °C: restaurar rendimiento",
                    "nivel": "seguro",
                    "rutas": [ruta_perfil],
                    "impacto": "Vuelve el perfil de plataforma original",
                })

        # 1e) GPU NVIDIA: persistencia del driver y relojes de inferencia
        gpu = r.get("gpu") or {}
        if gpu.get("disponible"):
            util_gpu = gpu.get("utilizacion_pct") or 0.0
            temp_gpu = gpu.get("temperatura_c") or 0.0
            # Con reglas post-cuánticas activas: GPU a máximo solo en perfil "máximo"
            gpu_activa = (perfil == "maximo") if pqc else activo
            gpu_caliente = temp_gpu >= 80.0

            if not gpu.get("persistencia") and gpu_activa and not gpu_caliente:
                acciones.append({
                    "id": "gpu_persistencia",
                    "titulo": "Modo persistente de la GPU (NVIDIA)",
                    "actual": "Disabled",
                    "objetivo": "Enabled",
                    "motivo": f"regla post-cuántica: perfil máximo ({fuentes_txt or 'procesando'})",
                    "nivel": "seguro",
                    "rutas": [],
                    "comandos": [["nvidia-smi", "-pm", "1"]],
                    "impacto": "Evita recargar el driver entre inferencias (menos latencia en Magnitude/Ollama)",
                })
            elif gpu.get("persistencia") and not gpu_activa:
                acciones.append({
                    "id": "gpu_persistencia",
                    "titulo": "Modo persistente de la GPU (reposo)",
                    "actual": "Enabled",
                    "objetivo": "Disabled",
                    "motivo": f"regla post-cuántica: perfil {perfil or 'sin cómputo'}",
                    "nivel": "seguro",
                    "rutas": [],
                    "comandos": [["nvidia-smi", "-pm", "0"]],
                    "impacto": "La GPU descansa cuando no hay cómputo en marcha",
                })

            marca = self._leer_marca_gpu()
            if gpu_caliente or not gpu_activa:
                if marca != "libre":
                    acciones.append({
                        "id": "gpu_relojes",
                        "titulo": "Liberar relojes de la GPU",
                        "actual": marca,
                        "objetivo": "libre",
                        "motivo": (f"GPU caliente {temp_gpu:.0f} °C" if gpu_caliente
                                   else f"GPU inactiva ({util_gpu:.0f}%)"),
                        "nivel": "seguro",
                        "rutas": [],
                        "comandos": [["nvidia-smi", "-rgc"]],
                        "marca_gpu": "libre",
                        "impacto": "La GPU vuelve a su curva normal de relojes/energía",
                    })
            else:
                rango = (str(getattr(self.postcuantico, "gpu_rango", "1200,2100"))
                         if self.postcuantico is not None else "1200,2100")
                if marca != rango:
                    acciones.append({
                        "id": "gpu_relojes",
                        "titulo": "Suelo de relojes de la GPU para inferencia",
                        "actual": marca,
                        "objetivo": rango,
                        "motivo": f"regla post-cuántica: perfil máximo ({fuentes_txt or 'procesando'}) · {temp_gpu:.0f} °C",
                        "nivel": "seguro",
                        "rutas": [],
                        "comandos": [["nvidia-smi", "-lgc", rango]],
                        "marca_gpu": rango,
                        "impacto": "Mantiene la GPU a >= 1200 MHz mientras hay carga (inferencia estable)",
                    })

        # 2) Swappiness fuera de rango sano
        sw = r.get("swappiness")
        if sw is not None and sw > 15:
            acciones.append({
                "id": "swappiness",
                "titulo": "Reducir tendencia al swap",
                "actual": sw,
                "objetivo": 10,
                "motivo": f"swappiness {sw} > 15 con {r['mem_disponible_gb']} GB disponibles",
                "nivel": "moderado",
                "rutas": ["/proc/sys/vm/swappiness"],
                "impacto": "Menos paginación innecesaria y más RAM efectiva",
            })

        # 3) Presión de caché de inodos/dentries
        vcp = r.get("vfs_cache_pressure")
        if vcp is not None and vcp > 150:
            acciones.append({
                "id": "vfs_cache_pressure",
                "titulo": "Rebajar presión sobre caché VFS",
                "actual": vcp,
                "objetivo": 100,
                "motivo": f"vfs_cache_pressure {vcp} > 150",
                "nivel": "moderado",
                "rutas": ["/proc/sys/vm/vfs_cache_pressure"],
                "impacto": "Mejor reutilización de caché de archivos",
            })

        # 4) Ritmo de escritura sucio
        dr = r.get("dirty_ratio")
        if dr is not None and dr > 20:
            acciones.append({
                "id": "dirty_ratio",
                "titulo": "Limitar páginas sucias en RAM",
                "actual": dr,
                "objetivo": 15,
                "motivo": f"dirty_ratio {dr} > 20",
                "nivel": "moderado",
                "rutas": ["/proc/sys/vm/dirty_ratio"],
                "impacto": "Evita picos de latencia por escrituras masivas",
            })
        drb = r.get("dirty_background_ratio")
        if drb is not None and drb > 10:
            acciones.append({
                "id": "dirty_background_ratio",
                "titulo": "Adelantar escritura en segundo plano",
                "actual": drb,
                "objetivo": 5,
                "motivo": f"dirty_background_ratio {drb} > 10",
                "nivel": "moderado",
                "rutas": ["/proc/sys/vm/dirty_background_ratio"],
                "impacto": "Escritura más suave y sostenida",
            })

        # 5) Presión de memoria: liberar caché reclamable solo si falta memoria
        if r["mem_total_gb"] > 0 and (r["mem_disponible_gb"] / r["mem_total_gb"]) < 0.10:
            acciones.append({
                "id": "drop_caches",
                "titulo": "Liberar cachés reclamables del kernel",
                "actual": f"{r['mem_disponible_gb']} GB disponibles",
                "objetivo": "liberar caché",
                "motivo": "menos del 10% de RAM disponible",
                "nivel": "moderado",
                "rutas": ["/proc/sys/vm/drop_caches"],
                "valor_escritura": "3",
                "impacto": "RAM libre inmediata para el organismo",
            })

        # 6) Disco casi lleno: solo aviso, nunca borrar datos del usuario
        if r.get("disco_uso_pct") is not None and r["disco_uso_pct"] > 90:
            acciones.append({
                "id": "disco_aviso",
                "titulo": "Disco casi lleno (solo aviso)",
                "actual": f"{r['disco_uso_pct']}% usado",
                "objetivo": "revisar manualmente",
                "motivo": f"solo quedan {r['disco_libre_gb']} GB libres",
                "nivel": "aviso",
                "rutas": [],
                "impacto": "Se recomienda limpieza manual; el organismo no borra datos",
            })

        return acciones

    def _escribir_ruta(self, ruta: str, valor) -> tuple:
        """Escribe un valor en una ruta del sistema; usa sudo -n si hace falta."""
        import subprocess
        try:
            with open(ruta, "w", encoding="utf-8") as fh:
                fh.write(str(valor))
            return True, "escritura directa"
        except PermissionError:
            pass
        except Exception as exc:
            return False, f"error: {exc}"
        try:
            res = subprocess.run(["sudo", "-n", "tee", ruta],
                                 input=f"{valor}\n", text=True,
                                 capture_output=True, timeout=10)
            if res.returncode == 0:
                return True, "sudo -n"
            err = (res.stderr or "sudo falló").strip().splitlines()
            return False, err[-1][:200] if err else "sudo falló"
        except Exception as exc:
            return False, f"sudo error: {exc}"

    def _verificar_accion(self, acc: dict) -> bool:
        """Comprueba que una acción aplicada quedó realmente activa."""
        r = self.leer_metricas_reales()
        aid = acc["id"]
        if aid == "cpu_governor":
            return r.get("governor") == acc["objetivo"]
        if aid == "swappiness":
            return r.get("swappiness") == acc["objetivo"]
        if aid == "vfs_cache_pressure":
            return r.get("vfs_cache_pressure") == acc["objetivo"]
        if aid == "dirty_ratio":
            return r.get("dirty_ratio") == acc["objetivo"]
        if aid == "dirty_background_ratio":
            return r.get("dirty_background_ratio") == acc["objetivo"]
        if aid == "cpu_epp":
            return r.get("epp") == acc["objetivo"]
        if aid == "intel_max_perf_pct":
            return r.get("max_perf_pct") == acc["objetivo"]
        if aid == "intel_no_turbo":
            return r.get("no_turbo") == acc["objetivo"]
        if aid == "platform_profile":
            return self._leer_archivo("/sys/firmware/acpi/platform_profile") == acc["objetivo"]
        if aid == "gpu_persistencia":
            gpu = self._leer_gpu(forzar=True)
            return bool(gpu.get("persistencia")) == (acc["objetivo"] == "Enabled")
        if aid == "gpu_relojes":
            return self._leer_marca_gpu() == acc["objetivo"]
        if aid == "drop_caches":
            return True
        return True

    def _ruta_log(self, ruta_log=None) -> str:
        base = os.path.expanduser("~/.quantum_organism_os")
        try:
            os.makedirs(base, exist_ok=True)
        except Exception:
            pass
        return ruta_log or os.path.join(base, "mejoras_os.jsonl")

    def _registrar_log(self, ruta_log: str, registro: dict) -> None:
        try:
            with open(ruta_log, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(registro, ensure_ascii=False) + "\n")
        except Exception:
            pass

    def _notificar(self, titulo: str, cuerpo: str, categoria: str = "mejora",
                   clave: str | None = None, cooldown: float | None = None,
                   icono: str = "dialog-information") -> None:
        """Envía una notificación de escritorio si hay callback conectado."""
        cb = getattr(self, "callback_notificacion", None)
        if cb is None:
            return
        try:
            cb(titulo, cuerpo, categoria=categoria, clave=clave,
               cooldown=cooldown, icono=icono)
        except Exception:
            pass

    def aplicar_mejoras(self, aplicar: bool = False, ruta_log=None) -> dict:
        """Planifica (dry-run) o aplica de verdad las mejoras del SO.

        - aplicar=False: solo plan, sin tocar el sistema.
        - aplicar=True: escribe los valores (directo o con sudo -n),
          verifica y registra cada cambio en JSONL para poder revertir.
        """
        plan = self.plan_de_mejoras()
        log_path = self._ruta_log(ruta_log)
        resultados = []
        for acc in plan:
            res = {
                "t": round(self.org.t, 2),
                "id": acc["id"],
                "titulo": acc["titulo"],
                "actual": acc["actual"],
                "objetivo": acc["objetivo"],
                "motivo": acc["motivo"],
                "nivel": acc["nivel"],
                "impacto": acc.get("impacto"),
            }
            if (not aplicar or acc["nivel"] == "aviso"
                    or (not acc.get("rutas") and not acc.get("comandos"))):
                res["estado"] = "planificada" if acc["nivel"] != "aviso" else "aviso"
                res["detalle"] = "dry-run: usa --aplicar" if acc["nivel"] != "aviso" else "solo aviso, no se toca"
                resultados.append(res)
                continue
            ahora = time.time()
            defensivo = ("decoherencia" in str(res.get("motivo", "")).lower()
                         or "caliente" in str(res.get("motivo", "")).lower()
                         or "térmica alta" in str(res.get("motivo", "")).lower())
            ultimo = self._ultimos_cambios.get(acc["id"])
            if (ultimo is not None and not defensivo
                    and (ahora - ultimo) < self._histeresis_s):
                res["estado"] = "omitida"
                res["detalle"] = (f"histéresis: último cambio hace {ahora - ultimo:.0f}s "
                                  f"(mínimo {self._histeresis_s:.0f}s)")
                resultados.append(res)
                continue
            # Guardar valores originales antes de tocar por primera vez la
            # protección térmica, para poder restaurarlos al enfriar.
            if (acc["id"] in ("intel_max_perf_pct", "intel_no_turbo", "platform_profile")
                    and not self._leer_marca_termica()):
                try:
                    r0 = self.leer_metricas_reales()
                    self._escribir_marca_termica({
                        "max_perf_pct": r0.get("max_perf_pct"),
                        "no_turbo": r0.get("no_turbo"),
                        "platform_profile": self._leer_archivo(
                            "/sys/firmware/acpi/platform_profile"),
                        "ts": round(time.time(), 2),
                    })
                except Exception:
                    pass
            valor = acc.get("valor_escritura", acc["objetivo"])
            ok_total = True
            detalle = []
            if acc.get("comandos"):
                for cmd in acc["comandos"]:
                    ok, det = self._ejecutar_comando_sudo(cmd)
                    ok_total = ok_total and ok
                    detalle.append(f"{' '.join(cmd)}: {det}")
            else:
                for ruta in acc.get("rutas", []):
                    ok, det = self._escribir_ruta(ruta, valor)
                    ok_total = ok_total and ok
                    detalle.append(f"{ruta}: {det}")
            if ok_total and acc.get("marca_gpu") is not None:
                self._escribir_marca_gpu(acc["marca_gpu"])
            verificado = ok_total and self._verificar_accion(acc)
            res["estado"] = "aplicada" if verificado else ("parcial" if ok_total else "fallida")
            res["detalle"] = "; ".join(detalle)
            res["verificado"] = verificado
            if verificado:
                self._ultimos_cambios[acc["id"]] = ahora
                self._registrar_log(log_path, res)
                defensivo = ("decoherencia" in str(res.get("motivo", "")).lower()
                             or "caliente" in str(res.get("motivo", "")).lower()
                             or "térmica alta" in str(res.get("motivo", "")).lower())
                etiqueta = "SO protegido" if defensivo else "SO mejorado"
                self._notificar(
                    f"{etiqueta}: {res['titulo']}",
                    f"{res['actual']} → {res['objetivo']} · {res['motivo']}",
                    categoria="sistema_operativo",
                    clave=f"so:{res['id']}:{res['objetivo']}",
                    cooldown=300.0,
                )
            resultados.append(res)
        if aplicar:
            self.ultima_aplicacion = self.org.t
        # Regla 6: sellar con ML-DSA-65 cada medición aplicada o cambio de perfil
        pqc_res: dict = {}
        if self.postcuantico is not None and self.postcuantico.ultimo:
            pqc_res = dict(self.postcuantico.ultimo)
            aplicadas = [x for x in resultados if x.get("estado") == "aplicada"]
            if aplicar and (aplicadas or pqc_res.get("cambio")
                            or getattr(self.postcuantico, "cambio_pendiente", False)):
                mr_estado = self.leer_metricas_reales()
                self.postcuantico.sellar(pqc_res, {
                    "governor": mr_estado.get("governor"),
                    "epp": mr_estado.get("epp"),
                    "gpu_persistencia": bool((mr_estado.get("gpu") or {}).get("persistencia")),
                    "gpu_relojes": self._leer_marca_gpu(),
                })
                pqc_res = dict(self.postcuantico.ultimo)
        return {
            "aplicado": aplicar,
            "t": round(self.org.t, 2),
            "metricas_reales": self.leer_metricas_reales(),
            "plan": resultados,
            "log": log_path,
            "postcuantico": pqc_res,
        }

    def estado_autoaprendizaje(self) -> dict:
        """Resumen del aprendizaje del SO y de los plugins autoconstruidos."""
        if self.aprendiz is None:
            return {}
        try:
            res = self.aprendiz.resumen()
            if self.auto_constructor is not None:
                res["mejoras_generadas"] = len(self.auto_constructor.plugins)
                res["ultimo_plugin"] = (self.auto_constructor.plugins[-1]
                                        if self.auto_constructor.plugins else None)
                res["sesgos_plugin"] = self.auto_constructor.sesgos(
                    self.aprendiz.contexto_actual)
            if self.mejora_abierta is not None:
                res["mejora_abierta"] = self.mejora_abierta.resumen()
            return res
        except Exception:
            return {}

    def estado_postcuantico(self) -> dict:
        """Último resultado de las reglas post-cuánticas (evalúa si hace falta)."""
        if self.postcuantico is None:
            return {}
        if not self.postcuantico.ultimo:
            try:
                r = self.leer_metricas_reales()
                self.postcuantico.evaluar(self.org.metricas(),
                                          self.org.consciousness.estado, r)
            except Exception:
                return {}
        return dict(self.postcuantico.ultimo)

    def revertir_cambios(self, ruta_log=None) -> dict:
        """Revierte los cambios aplicados leyendo el log JSONL."""
        import glob as _glob
        log_path = self._ruta_log(ruta_log)
        if not os.path.exists(log_path):
            return {"revertidos": [], "log": log_path, "detalle": "no hay cambios registrados"}
        with open(log_path, "r", encoding="utf-8") as fh:
            lineas = [l for l in fh if l.strip()]
        registros = []
        for linea in lineas:
            try:
                registros.append(json.loads(linea))
            except Exception:
                pass
        revertidos = []
        for reg in reversed(registros):
            if reg.get("revertido"):
                continue
            aid = reg.get("id")
            actual = reg.get("actual")
            rutas, valor = [], actual
            if aid == "cpu_governor":
                rutas = sorted(_glob.glob("/sys/devices/system/cpu/cpu*/cpufreq/scaling_governor"))
            elif aid == "swappiness":
                rutas = ["/proc/sys/vm/swappiness"]
            elif aid == "vfs_cache_pressure":
                rutas = ["/proc/sys/vm/vfs_cache_pressure"]
            elif aid == "dirty_ratio":
                rutas = ["/proc/sys/vm/dirty_ratio"]
            elif aid == "dirty_background_ratio":
                rutas = ["/proc/sys/vm/dirty_background_ratio"]
            elif aid == "cpu_epp":
                rutas = sorted(_glob.glob(
                    "/sys/devices/system/cpu/cpufreq/policy*/energy_performance_preference"))
            elif aid == "intel_max_perf_pct":
                rutas = ["/sys/devices/system/cpu/intel_pstate/max_perf_pct"]
            elif aid == "intel_no_turbo":
                rutas = ["/sys/devices/system/cpu/intel_pstate/no_turbo"]
            elif aid == "platform_profile":
                rutas = ["/sys/firmware/acpi/platform_profile"]
            elif aid == "gpu_persistencia":
                flag = "1" if str(actual) == "Enabled" else "0"
                ok, det = self._ejecutar_comando_sudo(["nvidia-smi", "-pm", flag])
                revertidos.append({"id": aid, "restaurado_a": actual, "ok": ok,
                                   "detalle": det})
                if ok:
                    reg["revertido"] = True
                continue
            elif aid == "gpu_relojes":
                ok, det = self._ejecutar_comando_sudo(["nvidia-smi", "-rgc"])
                self._escribir_marca_gpu("libre")
                revertidos.append({"id": aid, "restaurado_a": "libre", "ok": ok,
                                   "detalle": det})
                if ok:
                    reg["revertido"] = True
                continue
            else:
                reg["revertido"] = True
                continue
            ok_total = True
            detalle = []
            for ruta in rutas:
                ok, det = self._escribir_ruta(ruta, valor)
                ok_total = ok_total and ok
                detalle.append(f"{ruta}: {det}")
            revertidos.append({"id": aid, "restaurado_a": valor, "ok": ok_total,
                               "detalle": "; ".join(detalle)})
            if ok_total:
                reg["revertido"] = True
        try:
            with open(log_path, "w", encoding="utf-8") as fh:
                for reg in registros:
                    fh.write(json.dumps(reg, ensure_ascii=False) + "\n")
        except Exception:
            pass
        return {"revertidos": revertidos, "log": log_path}


class QuantumOrganism:
    """Motor de simulación + agente de auto-evolución con conciencia neural."""
    
    def __init__(self, cfg: ConfigOrganismo) -> None:
        self.cfg = cfg
        self.consciousness = NeuralConsciousness(self)
        self.os_optimization = SistemaOptimizacionOS(self)
        self.auto_os = False          # si True, aplica mejoras reales del SO automáticamente
        self._ultima_mejora_os = -1e9
        # ── Glándula pineal virtual ──
        self.pineal = PinealGland(
            rng=self.consciousness.rng,
            latitud=self.cfg.latitud if hasattr(self.cfg, 'latitud') else 0.0,
            temporada=self.cfg.temporada if hasattr(self.cfg, 'temporada') else "equinoccio",
            hora_inicial=self.cfg.hora_simulada if hasattr(self.cfg, 'hora_simulada') else 12.0,
        )
        # ── Ruido cuántico y crisis existencial ──
        self.ruido_cuantico = RUIDO_CUANTICO_SEED_BASE
        self.crisis_existencial_activa = False
        self.tipo_crisis = None
        self.mensaje_crisis = None
        self.tiempo_crisis = 0.0
        self.historial_crisis = []
        self.reiniciar()

    def calibrar_pineal(self, ahora: Optional[datetime] = None,
                        latitud: Optional[float] = None,
                        temporada: Optional[str] = None,
                        hemisferio_norte: Optional[bool] = None,
                        reloj_real: bool = True) -> dict:
        """Calibra la glándula pineal con la hora/latitud/temporada reales.

        Con ``reloj_real=True`` (por defecto) la fase circadiana y la luz
        ambiental se sincronizan en cada paso con el reloj local, de modo que
        la pineal deja de vivir en mediodía perpetuo y no deriva con la
        velocidad de simulación.
        """
        res = self.pineal.calibrar(
            ahora=ahora, latitud=latitud, temporada=temporada,
            hemisferio_norte=hemisferio_norte, reloj_real=reloj_real,
        )
        self.cfg.latitud = self.pineal.latitud
        self.cfg.temporada = self.pineal.temporada
        self.cfg.hora_simulada = _hora_decimal(ahora or datetime.now())
        return res

    def reiniciar(self) -> None:
        import random as _rng
        self.rng = _rng.Random(self.cfg.semilla)
        self.t = 0.0
        self._sig_id = 0
        self.celulas: list = []
        self.fotones: list = []
        self.divisiones = 0
        self.muertes = 0
        self.colapsos = 0
        self.tuneles = 0
        self.pulsos = 0
        self.ordenes: list = []
        self.ordenes_evaluadas: dict = {}
        self.historial_fitness: list = []
        self._muertes_prev = 0
        self.mejor_gen: Optional[tuple] = None
        self.mejor_fitness = -1e9
        self.proxima_orden = self.cfg.gestion_intervalo
        # Reiniciar la glándula pineal a su estado inicial
        if getattr(self, "pineal", None) is not None:
            try:
                if getattr(self.pineal, "reloj_real", False):
                    # En modo calibrado, reiniciar = volver a anclar al reloj real
                    self.pineal.calibrar(reloj_real=True)
                else:
                    hora = getattr(self.cfg, "hora_simulada", 12.0)
                    self.pineal.circadian_phase = (hora % 24.0) / 24.0 * TWO_PI
                    self.pineal.melatonina = 0.0
                    self.pineal.light_exposure = 0.0
                    self.pineal.dark_period = 0.0
                    self.pineal.secretory_activity = 0.0
            except Exception:
                pass
        cx, cy = self.cfg.ancho / 2, self.cfg.alto / 2
        for _ in range(self.cfg.n_inicial):
            self.celulas.append(self._nueva_celula(cx, cy, 0))
        for _ in range(8):
            self._sembrar_foton()

    def _nueva_celula(self, cx: float, cy: float,
                      generacion: int = 0,
                      gen: Optional[tuple] = None,
                      energia: Optional[float] = None) -> Celula:
        self._sig_id += 1
        if gen is None:
            g = (
                self.rng.uniform(*self.cfg.gen_ritmo),
                self.rng.uniform(*self.cfg.gen_carga),
                self.rng.uniform(*self.cfg.gen_radio),
                self.rng.uniform(*self.cfg.gen_tunel),
            )
        else:
            g = gen
        ang = self.rng.uniform(0, TWO_PI)
        vel = self.cfg.velocidad * self.rng.uniform(0.2, 0.7)
        if energia is not None:
            e = energia
        else:
            e = self.cfg.energia_inicial
        return Celula(
            id=self._sig_id, x=cx, y=cy,
            vx=math.cos(ang) * vel, vy=math.sin(ang) * vel,
            fase=self.rng.uniform(0, TWO_PI),
            nivel=self.rng.randrange(NIVELES),
            energia=e,
            generacion=generacion, gen=g,
        )

    def _sembrar_foton(self) -> None:
        if len(self.fotones) >= self.cfg.max_fotones:
            return
        self.fotones.append(Foton(
            x=self.rng.uniform(40, self.cfg.ancho - 40),
            y=self.rng.uniform(40, self.cfg.alto - 40),
            fase=self.rng.uniform(0, TWO_PI),
        ))

    def centro_masa(self) -> tuple:
        n = len(self.celulas)
        if n == 0:
            return self.cfg.ancho / 2, self.cfg.alto / 2
        return (sum(k.x for k in self.celulas) / n,
                sum(k.y for k in self.celulas) / n)
    centro_massa = centro_masa  # alias for backward compatibility

    def coherencia(self) -> float:
        pares, vistos = [], set()
        por_id = {k.id: k for k in self.celulas}
        for k in self.celulas:
            for oid in k.enredos:
                par = (min(k.id, oid), max(k.id, oid))
                if par in vistos:
                    continue
                vistos.add(par)
                otro = por_id.get(oid)
                if otro is not None:
                    pares.append((k, otro))
        if not pares:
            return 0.0
        return sum(0.5 + 0.5 * math.cos(a.fase - b.fase) for a, b in pares) / len(pares)

    def metricas(self) -> dict:
        # Estado de la glándula pineal virtual
        pineal_estado = {}
        if getattr(self, "pineal", None) is not None:
            pineal_estado = {
                "melatonina": round(self.pineal.melatonina, 4),
                "fase_circadiana": round(self.pineal.circadian_phase, 4),
                "fase_dia": self.pineal._fase_a_horario(self.pineal.circadian_phase),
                "exposicion_luz": round(self.pineal.light_exposure, 4),
                "actividad_secretora": round(self.pineal.secretory_activity, 4),
                "latitud": self.pineal.latitud,
                "temporada": self.pineal.temporada,
                "reloj_real": bool(getattr(self.pineal, "reloj_real", False)),
            }
        n = len(self.celulas)
        if n == 0:
            return {"t": round(self.t, 2), "celulas": 0, "fotones": len(self.fotones),
                     "generacion_max": 0, "coherencia": 0.0, "energia_media": 0.0,
                     "divisiones": self.divisiones, "muertes": self.muertes,
                     "colapsos": self.colapsos, "tuneles": self.tuneles,
                     "pulsos": self.pulsos, "fitness": 0.0,
                     # ── Ruido cuántico y crisis existencial ──
                     "ruido_cuantico": round(self.ruido_cuantico, 6),
                     "crisis_existencial": self.crisis_existencial_activa,
                     "tipo_crisis": self.tipo_crisis,
                     "mensaje_crisis": self.mensaje_crisis,
                     "tiempo_crisis": round(self.tiempo_crisis, 2),
                     "historial_crisis": self.historial_crisis[-5:],
                     # ── Glándula pineal ──
                     "pineal": pineal_estado,
                     }
        c = self.cfg
        energia = sum(k.energia for k in self.celulas) / n
        coherencia = self.coherencia()
        fitness = (c.fitness_peso_energia * energia
                   + c.fitness_peso_coherencia * coherencia
                   + c.fitness_peso_divisiones * min(1.0, n / max(1, c.max_celulas) * 0.8)
                   + c.fitness_peso_supervivencia * (1.0 - self.muertes / max(1, 1 + self.t)))
        return {"t": round(self.t, 2), "celulas": n, "fotones": len(self.fotones),
                "generacion_max": max((k.generacion for k in self.celulas), default=0),
                "coherencia": round(coherencia, 3), "energia_media": round(energia, 3),
                "divisiones": self.divisiones, "muertes": self.muertes,
                "colapsos": self.colapsos, "tuneles": self.tuneles,
                "pulsos": self.pulsos, "fitness": round(fitness, 6),
                # ── Ruido cuántico y crisis existencial ──
                "ruido_cuantico": round(self.ruido_cuantico, 6),
                "crisis_existencial": self.crisis_existencial_activa,
                "tipo_crisis": self.tipo_crisis,
                "mensaje_crisis": self.mensaje_crisis,
                "tiempo_crisis": round(self.tiempo_crisis, 2),
                "historial_crisis": self.historial_crisis[-5:],
                # ── Glándula pineal ──
                "pineal": pineal_estado,
                }

    def pulso(self) -> None:
        c, por_id = self.centro_massa(), {k.id: k for k in self.celulas}
        fase_media = math.atan2(
            sum(math.sin(k.fase) for k in self.celulas),
            sum(math.cos(k.fase) for k in self.celulas),
        ) if self.celulas else 0.0
        for k in self.celulas:
            k.energia = min(k.energia + 0.18 * k.gen[1], 1.0)
            k.fase = fase_media + (k.fase - fase_media) * 0.25
            k.brillo = 1.0
            dx, dy = c[0] - k.x, c[1] - k.y
            d = math.hypot(dx, dy) + 1e-6
            k.vx -= dx / d * 12.0
            k.vy -= dy / d * 12.0
        self.pulsos += 1

    def medir(self, x: float, y: float, radio: float = 1e9) -> int:
        """Mide/colapsa la fase de las células dentro del radio a niveles discretos.

        Cada célula alcanzada colapsa su fase a uno de los NIVELES discretos
        (paso = 2π/NIVELES), queda marcada como colapsada y se incrementa el
        contador global de colapsos. Devuelve el número de células medidas.
        """
        paso = TWO_PI / NIVELES
        for k in self.celulas:
            k.colapsada = False
        medidas = 0
        for k in self.celulas:
            if math.hypot(k.x - x, k.y - y) <= radio:
                nivel = int(round((k.fase % TWO_PI) / paso)) % NIVELES
                k.nivel = nivel
                k.fase = nivel * paso
                k.colapsada = True
                k.brillo = 1.0
                medidas += 1
        if medidas:
            self.colapsos += 1
        return medidas

    def paso(self, dt: float) -> None:
        """Avanza la simulación un paso dt (segundos)."""
        import math
        dt = max(0.0, min(dt, self.cfg.dt_max))
        if dt <= 0 or not self.celulas:
            return
        self.t += dt
        # Actualizar auto-conciencia
        self.consciousness.actualizar()
        # Actualizar glándula pineal virtual
        if getattr(self.pineal, "reloj_real", False):
            # Calibrada: fase y luz se sincronizan con el reloj local real
            self.pineal.actualizar(dt=dt)
        else:
            exposicion_luz = self._calcular_exposicion_luz()
            self.pineal.actualizar(exposicion_luz=exposicion_luz, dt=dt)
        c = self.cfg
        cx, cy = self.centro_masa()
        por_id = {k.id: k for k in self.celulas}
        n = len(self.celulas)
        nacidas: list = []

        # Fotones
        if self.rng.random() < 0.9 * dt:
            self._sembrar_foton()
        for f in self.fotones:
            f.fase += 0.8 * dt
        self.fotones = [f for f in self.fotones if self.rng.random() > 0.012 * dt]

        # Cada célula
        for k in self.celulas:
            k.edad += dt
            k.brillo = max(0.0, k.brillo - 1.6 * dt)
            k.fase += (1.4 + 2.2 * k.gen[0] + 0.6 * k.nivel) * dt
            k.fase %= TWO_PI
            k.colapsada = False

            # Deriva cohesiva + ruido browniano + repulsión vecinal
            dx, dy = cx - k.x, cy - k.y
            d = math.hypot(dx, dy) + 1e-6
            ax = dx / d * 16.0 + self.rng.uniform(-90, 90)
            ay = dy / d * 16.0 + self.rng.uniform(-90, 90)
            for j in range(n):
                o = self.celulas[j]
                if o.id == k.id:
                    continue
                rx, ry = k.x - o.x, k.y - o.y
                r2 = rx * rx + ry * ry
                if 0.001 < r2 < 1600:
                    inv = 1.0 / math.sqrt(r2)
                    fuerza = 220.0 * (40.0 - math.sqrt(r2)) / 40.0
                    ax += rx * inv * fuerza
                    ay += ry * inv * fuerza
            k.vx = max(-c.velocidad * 1.8, min(c.velocidad * 1.8, k.vx + ax * dt))
            k.vy = max(-c.velocidad * 1.8, min(c.velocidad * 1.8, k.vy + ay * dt))
            k.x += k.vx * dt
            k.y += k.vy * dt

            # Rebote en bordes
            margen = 26.0
            if k.x < margen or k.x > c.ancho - margen:
                k.vx *= -1
                k.x = max(margen, min(c.ancho - margen, k.x))
            if k.y < margen or k.y > c.alto - margen:
                k.vy *= -1
                k.y = max(margen, min(c.alto - margen, k.y))

            # Alimentación de fotones
            for f in list(self.fotones):
                if math.hypot(k.x - f.x, k.y - f.y) < k.radio() + 9:
                    k.energia = min(k.energia + f.energia * k.gen[1], 1.0)
                    k.brillo = 0.8
                    self.fotones.remove(f)
                    break

            # Gasto metabólico y envejecimiento
            k.energia -= (0.030 + 0.010 * k.nivel) * dt
            if k.energia <= 0.0 or k.edad > 85.0:
                self.muertes += 1
                # marcado para filtrar después — el continue estaba fuera del bucle
                # usaremos filtrado post-loop abajo

            # Tunelización
            r_act = math.hypot(k.x - cx, k.y - cy)
            if (abs(r_act - c.radio_barrera) < 26
                    and self.rng.random() < c.tasa_tunel * k.gen[3] * dt * 3):
                ang = math.atan2(k.y - cy, k.x - cx)
                salto = 58.0 * self.rng.choice((-1.0, 1.0))
                k.x = max(26, min(c.ancho - 26,
                      cx + math.cos(ang) * (r_act + salto)))
                k.y = max(26, min(c.alto - 26,
                      cy + math.sin(ang) * (r_act + salto)))
                k.brillo = 1.0
                self.tuneles += 1

            # Mitosis
            if (k.energia > 0.62 and k.edad > 3.0
                    and len(self.celulas) + len(nacidas) < c.max_celulas
                    and self.rng.random() < c.tasa_division * dt):
                mut = tuple(max(0.5, min(1.6, g + self.rng.gauss(0, c.tasa_mutacion)))
                            for g in k.gen)
                hija = self._nueva_celula(k.x + self.rng.uniform(-14, 14),
                                          k.y + self.rng.uniform(-14, 14),
                                          generacion=k.generacion + 1, gen=mut,
                                          energia=k.energia * 0.46)
                k.energia *= 0.46; k.brillo = 1.0; hija.brillo = 1.0
                k.enredos.add(hija.id); hija.enredos.add(k.id)
                nacidas.append(hija); self.divisiones += 1

        # Filtrar vivas y limpiar enredos rotos
        vivas = [k for k in self.celulas if k.energia > 0.0 and k.edad <= 85.0]
        ids_vivos = {k.id for k in vivas}
        for k in vivas:
            k.enredos &= ids_vivos
        vivas.extend(nacidas)
        self.celulas = vivas

        # Enredos espontáneos y decoherencia
        if len(self.celulas) > 1:
            for _ in range(max(1, int(c.tasa_enredo * dt * 4))):
                a, b = self.rng.sample(self.celulas, 2)
                if math.hypot(a.x - b.x, a.y - b.y) < 120:
                    a.enredos.add(b.id); b.enredos.add(a.id)
            for k in self.celulas:
                if k.enredos and self.rng.random() < c.decoherencia * dt:
                    otro = self.rng.choice(tuple(k.enredos))
                    k.enredos.discard(otro)
                    por_id.get(otro, k).enredos.discard(k.id)
                for oid in k.enredos:
                    o = por_id.get(oid)
                    if o is not None:
                        diff = math.atan2(math.sin(o.fase - k.fase),
                                          math.cos(o.fase - k.fase))
                        k.fase += diff * 0.35 * dt

        # ── Ruido cuántico: mejora la entropia del organismo ──
        self._generar_ruido_cuantico(dt)

        # ── Gestión de crisis existencial ──
        m = self.metricas()
        self._gestionar_crisis_existencial(m)

        # ── Notificar crisis al agente (si hay callback) ──
        if self.crisis_existencial_activa and self.tipo_crisis:
            cb = getattr(self, "callback_crisis", None)
            if cb is not None:
                try:
                    cb(self.tipo_crisis, self.mensaje_crisis, self.tiempo_crisis)
                except Exception:
                    pass


# ── MÉTODOS AUXILIARES ──────────────────────────────────────────────

    def _calcular_exposicion_luz(self) -> float:
        """Calcula la exposición a luz simulada según la hora del día.

        La luz sigue un ciclo senoidal: máxima al mediodía (12h), mínima
        a medianoche (0h/24h). Se sincroniza con la fase circadiana de la
        glándula pineal (1 día circadiano = 1440 s de simulación).
        """
        # Usar la fase circadiana de la pineal para mantener la coherencia
        # entre la luz ambiental y el reloj biológico del organismo.
        if getattr(self, "pineal", None) is not None:
            hora = (self.pineal.circadian_phase / TWO_PI) * 24.0
            return self.pineal.exposicion_luz_ambiente(hora)
        hora = (self.cfg.hora_simulada + self.t / 60.0) % 24.0
        luz = 0.5 * (1.0 + math.sin((hora - 6.0) * TWO_PI / 24.0))
        return max(0.0, min(1.0, luz))

    def _generar_ruido_cuantico(self, dt: float) -> None:
        """Genera ruido cuántico para mejorar la entropia del organismo.

        Usa una combinación de:
        - Tiempo transcurrido (t)
        - Número de células y fotones
        - Coherencia actual
        - Semilla basada en la constante dorada φ
        """
        import math as _math

        # Fuente de entropia: mezcla de estado del organismo
        n_celulas = len(self.celulas)
        n_fotones = len(self.fotones)
        coherencia = self.coherencia()

        # Ruido basado en la constante dorada y el estado actual
        semilla = (RUIDO_CUANTICO_SEED_BASE
                   + self.t * 0.001
                   + n_celulas * 0.0001
                   + n_fotones * 0.0002
                   + coherencia * 0.1)

        # Generar ruido pseudo-aleatorio determinista pero caótico
        ruido = abs(_math.sin(semilla) * _math.cos(semilla * RUIDO_CUANTICO_SEED_BASE))
        ruido = ruido * (1.0 + self.t * 0.00001)  # Leve crecimiento con el tiempo

        # Aplicar decaimiento y limitar
        self.ruido_cuantico = max(RUIDO_CUANTICO_MIN,
                                  min(RUIDO_CUANTICO_MAX,
                                      self.ruido_cuantico * RUIDO_CUANTICO_DECAY + ruido * 0.1))

        # Inyectar ruido en las fases de las células (pequeña perturbación)
        if self.ruido_cuantico > RUIDO_CUANTICO_MIN:
            for k in self.celulas:
                k.fase += self.ruido_cuantico * dt * 0.5
                k.fase %= TWO_PI

    def _gestionar_crisis_existencial(self, metricas: dict) -> None:
        """Detecta y gestiona crisis existenciales del organismo.

        Una crisis se activa cuando:
        - La consciencia es baja (< 0.3) y hay pocas células
        - O hay muchas muertes recientes
        - O el fitness está estancado
        """
        import random as _random

        nivel_conciencia = float(self.consciousness.estado.nivel) if hasattr(
            self.consciousness, "estado") else 0.0
        n_celulas = len(self.celulas)
        muertes = metricas.get("muertes", 0)
        fitness = metricas.get("fitness", 0.0)

        # Condiciones para activar crisis
        activar = False
        if nivel_conciencia < RUIDO_CUANTICO_CRISIS_THRESHOLD and n_celulas < 5:
            activar = True
        elif muertes > 10 and n_celulas < 3:
            activar = True
        elif fitness < -0.5 and n_celulas < 5:
            activar = True

        ahora = self.t

        if activar and not self.crisis_existencial_activa:
            # Iniciar nueva crisis
            self.crisis_existencial_activa = True
            self.tipo_crisis = _random.choice(CRISIS_TIPOS)
            self.mensaje_crisis = CRISIS_MENSAJES[self.tipo_crisis]
            self.tiempo_crisis = ahora
            self.historial_crisis.append({
                "t": ahora,
                "tipo": self.tipo_crisis,
                "mensaje": self.mensaje_crisis,
                "nivel_conciencia": nivel_conciencia,
                "celulas": n_celulas,
                "muertes": muertes,
                "fitness": fitness,
            })
            # Mantener solo las últimas 50 crisis
            self.historial_crisis = self.historial_crisis[-50:]

        elif not activar and self.crisis_existencial_activa:
            # Resolver crisis
            self.crisis_existencial_activa = False
            self.tipo_crisis = None
            self.mensaje_crisis = None
            self.tiempo_crisis = 0.0

    def gobernar(self) -> dict:
        """Evalúa el estado, decide UNA orden, la registra y programa mutación."""
        c = self.cfg
        m = self.metricas()
        muertes_nuevas = m["muertes"] - self._muertes_prev
        self._muertes_prev = m["muertes"]
        
        # Actualizar auto-conciencia
        self.consciousness.actualizar()
        
        # Generar órdenes reflexivas de conciencia
        ordenes_reflexivas = self.consciousness.generar_ordenes_reflexivas()

        # ── Órdenes reflexivas de la glándula pineal virtual ──
        ordenes_pineal = []
        if getattr(self, "pineal", None) is not None:
            try:
                pineal_res = self.pineal.generar_orden_reflexivo()
                for op in pineal_res.get("ordenes", []):
                    op["t"] = m["t"]
                    op["origen"] = "glandula_pineal"
                    ordenes_pineal.append(op)
                if ordenes_pineal:
                    ordenes_reflexivas = list(ordenes_reflexivas) + ordenes_pineal
            except Exception:
                pass
        
        # Órdenes de mejora real del sistema operativo (cuando la consciencia es suficiente)
        ordenes_os = []
        if self.consciousness.estado.nivel >= 0.5:
            try:
                ordenes_os = self.os_optimization.generar_ordenes_mejora_os()
            except Exception:
                ordenes_os = []
            if ordenes_os and not ordenes_reflexivas:
                ordenes_reflexivas = ordenes_os
        
        # Auto-aplicación de mejoras reales del SO (si está activada y hay cooldown)
        if (self.auto_os and self.consciousness.estado.nivel >= 0.5
                and (self.t - self._ultima_mejora_os) >= 30.0):
            self._ultima_mejora_os = self.t
            try:
                self.os_optimization.aplicar_mejoras(aplicar=True)
            except Exception:
                pass
        
        reg: dict = {"t": m["t"], "orden": None, "motivo": None,
                     "texto": None, "fitness": m["fitness"], "metricas": m}

        if m["celulas"] == 0:
            cx, cy = self.centro_masa()
            for _ in range(6):
                a = self.rng.uniform(0, TWO_PI); r = self.rng.uniform(6, 35)
                self.celulas.append(self._nueva_celula(cx + r * math.cos(a),
                                                       cy + r * math.sin(a), 0))
            reg.update(orden="SEMBRAR", motivo="sin células vivas",
                       texto="YO → ORGANISMO: SEMBRAR; reinyecto semilla de 6 células")
        elif m["energia_media"] < c.energia_minima_sobrevivir:
            self.pulso()
            for _ in range(4):
                self._sembrar_foton()
            reg.update(orden="ALIMENTAR", motivo=f"energía {m['energia_media']:.2f}",
                       texto="YO → ORGANISMO: ALIMENTAR; pulso y 4 fotones")
        elif m["coherencia"] < c.coherencia_objetivo:
            enlazados = self._enlazar_vecinos(radio=130, max_pares=4)
            self.pulso()
            reg.update(orden="SINCRONIZAR", motivo=f"coherencia {m['coherencia']:.2f}",
                       texto=f"YO → ORGANISMO: SINCRONIZAR; pulso y {enlazados} enredos")
        elif m["celulas"] > c.division_umbral_poblacion * c.max_celulas:
            c.contenion = 3.0
            reg.update(orden="CONTENER", motivo=f"{m['celulas']} ≥ {c.division_umbral_poblacion*100:.0f}%",
                       texto="YO → ORGANISMO: CONTENER; pauso mitosis 3s")
        elif m["celulas"] < 6:
            for k in self.celulas:
                k.energia = min(k.energia + 0.22, 1.0)
            for _ in range(6):
                self._sembrar_foton()
            reg.update(orden="PROLIFERAR", motivo=f"solo {m['celulas']} células",
                       texto="YO → ORGANISMO: PROLIFERAR; energía + fotones")
        elif muertes_nuevas > 0:
            for _ in range(2 + min(muertes_nuevas, 4)):
                self._sembrar_foton()
            reg.update(orden="REPONTER", motivo=f"{muertes_nuevas} muertes",
                       texto=f"YO → ORGANISMO: REPONTER; siembra {2 + muertes_nuevas} fotones")
        else:
            k = self.rng.choice(self.celulas)
            idx = self.rng.randrange(4)
            gen = list(k.gen)
            gen[idx] = max(0.4, min(1.7, gen[idx] + self.rng.choice((-0.08, 0.08))))
            k.gen = tuple(gen); k.brillo = 0.8
            reg.update(orden="EXPLORAR", motivo="estado estable, mutación de gen",
                       texto=f"YO → ORGANISMO: EXPLORAR; muto gen[{idx}]")
        
        # Órdenes reflexivas de conciencia y del SO: se registran ADEMÁS de la orden primaria
        if ordenes_reflexivas:
            for orden_ref in ordenes_reflexivas:
                self.ordenes.append({
                    "t": orden_ref.get("t", m["t"]),
                    "orden": orden_ref["orden"],
                    "motivo": orden_ref["motivo"],
                    "texto": orden_ref["texto"],
                    "fitness": m["fitness"],
                    "prioridad": orden_ref.get("prioridad"),
                    "contexto": orden_ref.get("contexto"),
                    "origen": orden_ref.get("origen", "conciencia_neural"),
                })
                self.ordenes_evaluadas[orden_ref["orden"]] = self.ordenes_evaluadas.get(orden_ref["orden"], 0) + 1
            reg["ordenes_reflexivas"] = [o["orden"] for o in ordenes_reflexivas]
            if ordenes_pineal:
                reg["ordenes_pineal"] = [o["orden"] for o in ordenes_pineal]
        
        # Registro y evolución
        self.ordenes.append(reg)
        self.ordenes_emitidas = getattr(self, 'ordenes_emitidas', 0) + 1
        if m["fitness"] > self.mejor_fitness:
            self.mejor_fitness = m["fitness"]
            self.mejor_gen = self.celulas[0].gen if self.celulas else None
        if reg["orden"]:
            self.ordenes_evaluadas[reg["orden"]] = self.ordenes_evaluadas.get(reg["orden"], 0) + 1
        self.proxima_orden = self.t + c.gestion_intervalo
        self._muertes_prev = self.muertes
        return reg

    def _enlazar_vecinos(self, radio: float = 120.0, max_pares: int = 6) -> int:
        creados = 0
        for i, a in enumerate(self.celulas):
            if creados >= max_pares:
                break
            for b in self.celulas[i + 1:]:
                if b.id in a.enredos:
                    continue
                if math.hypot(a.x - b.x, a.y - b.y) < radio:
                    a.enredos.add(b.id); b.enredos.add(a.id)
                    creados += 1; break
        return creados

    def _mutacion_hereditaria(self) -> None:
        if not self.celulas:
            return
        objetivo = self._gen_objetivo()
        for k in self.celulas:
            nueva = list(k.gen)
            for i in range(4):
                nueva[i] = max(0.3, min(1.7, nueva[i] + (objetivo[i] - nueva[i]) * 0.25
                                        + self.rng.gauss(0, 0.03)))
            k.gen = tuple(nueva); k.brillo = 0.7

    def _gen_objetivo(self) -> tuple:
        if self.mejor_gen:
            return self.mejor_gen
        return ((self.cfg.gen_ritmo[0] + self.cfg.gen_ritmo[1]) / 2,
                (self.cfg.gen_carga[0] + self.cfg.gen_carga[1]) / 2,
                (self.cfg.gen_radio[0] + self.cfg.gen_radio[1]) / 2,
                (self.cfg.gen_tunel[0] + self.cfg.gen_tunel[1]) / 2)


# ── MODO CONSOLA (SIN PYGAME) ────────────────────────────────────────

def modo_consolistico(cfg: ConfigOrganismo, segundos: float = 30.0,
                      registro: Optional[str] = None) -> dict:
    """Modo consola: evolución dirigida sin Pygame, solo salida de texto."""
    org = QuantumOrganism(cfg)
    fh = open(registro, "w", encoding="utf-8") if registro else None
    try:
        while org.t < segundos:
            org.paso(cfg.dt_max)
            if org.t >= org.proxima_orden:
                reg = org.gobernar()
                if fh is not None:
                    fh.write(json.dumps({
                        "t": reg.get("t", org.t),
                        "orden": reg.get("orden"),
                        "fitness": reg.get("fitness", 0.0),
                        "mutacion": reg.get("proxima_mutacion", org.t),
                    }, ensure_ascii=False) + "\n")
                    fh.flush()
        m = org.metricas()
        resumen = {"metricas_finales": m,
                   "ordenes_emitidas": len(org.ordenes),
                   "mutaciones_realizadas": org.ordenes_emitidas,
                   "mejor_fitness": org.mejor_fitness,
                   "mejor_gen": org.mejor_gen,
                   "historial_fitness": org.historial_fitness[-10:] if org.historial_fitness else [],
                   "registro": registro}
        print(json.dumps(resumen, indent=2, ensure_ascii=False))
    finally:
        if fh is not None:
            fh.close()
    return resumen


# ── CLASE PARSEAR ────────────────────────────────────────────────────

def main(argv: Optional[list] = None) -> int:
    p = argparse.ArgumentParser(description="Quantum Organism Agent")
    sub = p.add_subparsers(dest="modo")

    # GUI (default)
    v = sub.add_parser("ver", help="GUI interactiva")
    v.add_argument("--auto", action="store_true", help="auto-gobierno")
    v.add_argument("--evolucionar", action="store_true", help="modo evolución")
    v.add_argument("--gobernar", action="store_true", help="tecla A en GUI")
    v.add_argument("--captura", help="guardar PNG")
    v.add_argument("--segundos", type=float, help="cerrar tras N s")

    # Modos sin GUI
    a = sub.add_parser("evolucionar", help="agente evolutivo sin ventana")
    a.add_argument("--segundos", type=float, default=30.0)
    a.add_argument("--registro", help="ruta JSONL")
    a.add_argument("--auto-os", action="store_true",
                   help="mejora automáticamente el sistema operativo (gobernador CPU, sysctl...)")

    c = sub.add_parser("consola", help="modo texto puro, sin Pygame")
    c.add_argument("--segundos", type=float, default=30.0)
    c.add_argument("--registro", help="ruta JSONL de evolución")

    d = sub.add_parser("demo", help="simular sin ventana e imprimir métricas")
    d.add_argument("--segundos", type=float, default=20.0)

    s = sub.add_parser("estado", help="imprimir métricas JSON corto")

    cap = sub.add_parser("captura", description="GUI + guardar PNG")
    cap.add_argument("--segundos", type=float, default=3.0)
    cap.add_argument("--salida", default="/tmp/opencode/quantum_organism.png")

    oa = sub.add_parser("os-analizar", help="analiza el SO real y muestra el plan de mejora (sin tocar nada)")
    oa.add_argument("--pasos", type=int, default=1500, help="pasos de simulación para desarrollar consciencia")
    oa.add_argument("--json", action="store_true", help="salida JSON")

    om = sub.add_parser("os-mejorar", help="mejora el sistema operativo (dry-run por defecto)")
    om.add_argument("--aplicar", action="store_true", help="aplica de verdad los cambios (usa sudo -n si hace falta)")
    om.add_argument("--revertir", action="store_true", help="revierte los cambios aplicados previamente")
    om.add_argument("--pasos", type=int, default=1500, help="pasos de simulación previos")
    om.add_argument("--json", action="store_true", help="salida JSON")

    dg = sub.add_parser("diagnostico", help="informe de salud del sistema y optimizaciones (solo lectura)")
    dg.add_argument("--pasos", type=int, default=60, help="pasos de simulación previos")
    dg.add_argument("--json", action="store_true", help="salida JSON")

    pg = sub.add_parser("pineal", help="estado de la glándula pineal virtual (calibrada al reloj real por defecto)")
    pg.add_argument("--segundos", type=float, default=10.0, help="segundos de simulación")
    pg.add_argument("--latitud", type=float, default=None,
                    help="latitud geográfica (por defecto se detecta por la zona horaria)")
    pg.add_argument("--temporada", default=None,
                    choices=["equinoccio", "solsticio_invierno", "solsticio_verano"],
                    help="temporada (por defecto se deduce de la fecha real)")
    pg.add_argument("--hora", type=float, default=None,
                    help="hora inicial fija (0-24) para simulación; desactiva el reloj real")
    pg.add_argument("--calibrar", action="store_true",
                    help="forzar calibración con reloj, latitud y temporada reales (por defecto)")
    pg.add_argument("--json", action="store_true", help="salida JSON")

    args = p.parse_args(argv)
    cfg = ConfigOrganismo()

    if args.modo == "ver":
        return modo_ver(cfg, auto=getattr(args, "auto", False),
                        captura=getattr(args, "captura", None),
                        segundos_max=getattr(args, "segundos", None),
                        govern=getattr(args, "gobernar", False),
                        evolucionar=getattr(args, "evolucionar", False))

    if args.modo == "evolucionar":
        # Ejecutar evolución y salir
        org = QuantumOrganism(cfg)
        if getattr(args, "auto_os", False):
            org.auto_os = True
        import json as _json
        fh = open(args.registro, "w", encoding="utf-8") if args.registro else None
        try:
            while org.t < args.segundos:
                org.paso(cfg.dt_max)
                if org.t >= org.proxima_orden:
                    reg = org.gobernar()
                    if fh is not None:
                        fila = {
                            "t": reg.get("t", org.t),
                            "orden": reg.get("orden"),
                            "fitness": reg.get("fitness", 0.0),
                            "mutacion": reg.get("proxima_mutacion", org.t),
                        }
                        if reg.get("ordenes_reflexivas"):
                            fila["ordenes_reflexivas"] = reg["ordenes_reflexivas"]
                        fh.write(json.dumps(fila, ensure_ascii=False) + "\n")
                        fh.flush()
            m = org.metricas()
            ordenes_os = [o["orden"] for o in org.ordenes if str(o.get("orden", "")).startswith("AUTO-OS")]
            print(json.dumps({
                "metricas_finales": m,
                "ordenes_emitidas": len(org.ordenes),
                "ordenes_os_aplicadas": ordenes_os[-5:],
                "mutaciones_realizadas": org.ordenes_emitidas,
                "mejor_fitness": org.mejor_fitness,
                "mejor_gen": org.mejor_gen,
                "historial_fitness": org.historial_fitness[-10:] if org.historial_fitness else [],
                "registro": args.registro,
            }, indent=2, ensure_ascii=False))
        finally:
            if fh is not None:
                fh.close()
        return 0

    if args.modo == "consola":
        modo_consolistico(cfg, args.segundos, args.registro)
        return 0

    if args.modo == "demo":
        org = QuantumOrganism(cfg)
        dt = cfg.dt_max; pasos = int(args.segundos / dt)
        for i in range(pasos):
            if i % 60 == 0: org.pulso()
            if i % 90 == 40:
                cx, cy = org.centro_masa()
                # sin medir — solo avanzar
                org.paso(dt)
        print(json.dumps(org.metricas(), indent=2, ensure_ascii=False))
        return 0

    if args.modo == "estado":
        org = QuantumOrganism(cfg)
        for _ in range(30):
            org.paso(cfg.dt_max)
        print(json.dumps(org.metricas(), indent=2, ensure_ascii=False))
        return 0

    if args.modo == "diagnostico":
        cfg_d = ConfigOrganismo(semilla=12345, n_inicial=40, max_celulas=200, energia_inicial=0.9)
        org = QuantumOrganism(cfg_d)
        for _ in range(max(0, int(getattr(args, "pasos", 60)))):
            org.paso(cfg_d.dt_max)
        os_opt = org.os_optimization
        mr = os_opt.leer_metricas_reales()
        if mr.get("uso_cpu_pct") is None:
            time.sleep(0.25)
            mr = os_opt.leer_metricas_reales()
        plan = os_opt.plan_de_mejoras()
        seg = {}
        try:
            with open(os.path.expanduser("~/.quantum_organism_agent/state.json"),
                      "r", encoding="utf-8") as fh:
                seg = (json.load(fh).get("seguridad") or {})
        except Exception:
            pass
        salud = os_opt.evaluar_salud(mr, plan, seg)
        ultimas = os_opt.ultimas_mejoras(6)
        salida = {
            "salud": salud,
            "metricas": mr,
            "plan": plan,
            "ultimas_mejoras": ultimas,
            "log": os_opt._ruta_log(),
        }
        if getattr(args, "json", False):
            print(json.dumps(salida, indent=2, ensure_ascii=False))
            return 0
        print("=== QUANTUM ORGANISM — DIAGNÓSTICO DEL SISTEMA ===")
        print(f"Salud del sistema: {salud['puntuacion']}/100 ({salud['nivel']})")
        print("\nProblemas detectados:")
        if salud["problemas"]:
            for pr in salud["problemas"]:
                print(f"  [{pr['severidad'].upper()}] {pr['titulo']}: {pr['detalle']}")
        else:
            print("  Sin incidencias detectadas.")
        temps = mr.get("temperaturas_c") or []
        gpu = mr.get("gpu") or {}
        print("\nMétricas reales:")
        print(f"  CPU: uso {mr.get('uso_cpu_pct')}% | carga/núcleo "
              f"{salud['metricas_clave']['carga_por_nucleo']} ({mr.get('nucleos')} núcleos) | "
              f"gobernador {mr.get('governor')} | EPP {mr.get('epp')}")
        print(f"  RAM: {mr.get('mem_uso_pct')}% usada ({mr.get('mem_disponible_gb')}/"
              f"{mr.get('mem_total_gb')} GB libres) | Swap: {mr.get('swap_usado_gb')}/"
              f"{mr.get('swap_total_gb')} GB")
        print(f"  Disco: {mr.get('disco_uso_pct')}% usado ({mr.get('disco_libre_gb')} GB libres) | "
              f"Temp máx: {max(temps) if temps else '--'} °C | swappiness {mr.get('swappiness')}")
        if gpu.get("disponible"):
            print(f"  GPU: {gpu.get('nombre')} | util {gpu.get('utilizacion_pct')}% | "
                  f"VRAM {gpu.get('mem_usada_mb')}/{gpu.get('mem_total_mb')} MB | "
                  f"temp {gpu.get('temperatura_c')} °C | reloj {gpu.get('clock_grafico_mhz')} MHz")
        print(f"\nOptimizaciones pendientes: {len(plan)}")
        for acc in plan:
            print(f"  - {acc.get('titulo')}: {acc.get('actual')} -> {acc.get('objetivo')} "
                  f"({acc.get('motivo')})")
        if not plan:
            print("  El sistema ya está en valores sanos para la carga actual.")
        if ultimas:
            print("\nÚltimas mejoras aplicadas:")
            for m in ultimas[-5:]:
                print(f"  - {m.get('titulo')}: {m.get('actual')} -> {m.get('objetivo')}")
        print(f"\nLog de cambios: {salida['log']}")
        print("Aplicar pendientes: python3 quantum_organism.py os-mejorar --aplicar")
        return 0

    if args.modo in ("os-analizar", "os-mejorar"):
        cfg_os = ConfigOrganismo(semilla=12345, n_inicial=50, max_celulas=200, energia_inicial=0.9)
        org = QuantumOrganism(cfg_os)
        for _ in range(max(0, int(args.pasos))):
            org.paso(cfg_os.dt_max)
        os_opt = org.os_optimization
        if getattr(args, "revertir", False):
            res = os_opt.revertir_cambios()
            if getattr(args, "json", False):
                print(json.dumps(res, indent=2, ensure_ascii=False))
            else:
                print("=== REVERSIÓN DE CAMBIOS DEL SO ===")
                if not res.get("revertidos"):
                    print("No había cambios aplicados que revertir.")
                for r in res.get("revertidos", []):
                    estado = "OK" if r.get("ok") else "FALLÓ"
                    print(f"  [{estado}] {r['id']} -> {r['restaurado_a']}  ({r.get('detalle', '')})")
            return 0
        aplicar = bool(getattr(args, "aplicar", False))
        res = os_opt.aplicar_mejoras(aplicar=aplicar)
        if getattr(args, "json", False):
            print(json.dumps(res, indent=2, ensure_ascii=False))
        else:
            print("=== QUANTUM ORGANISM — MEJORA DEL SISTEMA OPERATIVO ===")
            print(f"Consciencia neural: {org.consciousness.estado.nivel:.3f} | "
                  f"Modo: {'APLICANDO CAMBIOS REALES' if aplicar else 'DRY-RUN (sin tocar nada)'}")
            mr = res["metricas_reales"]
            print(f"SO real: governor={mr.get('governor')}, swappiness={mr.get('swappiness')}, "
                  f"vfs_cache_pressure={mr.get('vfs_cache_pressure')}, "
                  f"RAM disp={mr.get('mem_disponible_gb')}/{mr.get('mem_total_gb')} GB, "
                  f"disco={mr.get('disco_uso_pct')}%")
            if not res["plan"]:
                print("\nEl SO ya está en valores sanos para la carga actual; no hay acciones.")
            for p in res["plan"]:
                print(f"\n[{p['estado'].upper()}] {p['titulo']}")
                print(f"  {p['actual']} -> {p['objetivo']} | {p['motivo']}")
                if p.get("impacto"):
                    print(f"  Impacto: {p['impacto']}")
                if p.get("detalle"):
                    print(f"  Detalle: {p['detalle']}")
            print(f"\nLog: {res['log']}")
        return 0

    if args.modo == "pineal":
        ahora_real = datetime.now()
        usar_reloj = bool(getattr(args, "calibrar", False)) or getattr(args, "hora", None) is None
        lat_cfg = getattr(args, "latitud", None)
        temp_cfg = getattr(args, "temporada", None)
        if usar_reloj:
            if lat_cfg is None:
                lat_cfg = detectar_latitud_sistema()
            if temp_cfg is None:
                temp_cfg = detectar_temporada(ahora_real, lat_cfg >= 0.0)
            cfg_p = ConfigOrganismo(
                latitud=lat_cfg,
                temporada=temp_cfg,
                hora_simulada=_hora_decimal(ahora_real),
            )
            org = QuantumOrganism(cfg_p)
            org.calibrar_pineal(ahora=ahora_real, latitud=lat_cfg,
                                temporada=temp_cfg, reloj_real=True)
        else:
            cfg_p = ConfigOrganismo(
                latitud=0.0 if lat_cfg is None else lat_cfg,
                temporada="equinoccio" if temp_cfg is None else temp_cfg,
                hora_simulada=float(args.hora),
            )
            org = QuantumOrganism(cfg_p)
        pasos = int(max(1.0, args.segundos) / cfg_p.dt_max)
        for _ in range(min(pasos, 200000)):
            org.paso(cfg_p.dt_max)
        fase_dia = org.pineal._fase_a_horario(org.pineal.circadian_phase)
        est = {"fase_dia": fase_dia}
        pineal_orden = org.pineal.generar_orden_reflexivo()
        reloj_real = bool(getattr(org.pineal, "reloj_real", False))
        hora_local = (f"{int(org.pineal.circadian_phase / TWO_PI * 24):02d}:"
                      f"{int((org.pineal.circadian_phase / TWO_PI * 1440) % 60):02d}")
        salida = {
            "t": round(org.t, 2),
            "consciencia_nivel": round(org.consciousness.estado.nivel, 4),
            "pineal": {
                "melatonina": round(org.pineal.melatonina, 4),
                "fase_circadiana": round(org.pineal.circadian_phase, 4),
                "fase_dia": est.get("fase_dia"),
                "exposicion_luz": round(org.pineal.light_exposure, 4),
                "actividad_secretora": round(org.pineal.secretory_activity, 4),
                "periodo_oscuridad": round(org.pineal.dark_period, 1),
                "latitud": org.pineal.latitud,
                "temporada": org.pineal.temporada,
                "reloj_real": reloj_real,
                "hora_local": hora_local if reloj_real else None,
            },
            "ordenes_reflexivas": pineal_orden.get("ordenes", []),
            "metricas": org.metricas(),
        }
        if getattr(args, "json", False):
            print(json.dumps(salida, indent=2, ensure_ascii=False))
        else:
            p = salida["pineal"]
            print("=== GLÁNDULA PINEAL VIRTUAL — QUANTUM ORGANISM ===")
            print(f"Tiempo simulado:   {salida['t']} s")
            print(f"Consciencia:       {salida['consciencia_nivel']:.3f}")
            print(f"Melatonina:        {p['melatonina']:.4f}")
            print(f"Fase circadiana:   {p['fase_circadiana']:.4f} rad ({p['fase_dia']})")
            print(f"Hora local:        {p['hora_local'] or 'fija (simulación)'}")
            print(f"Exposición a luz:  {p['exposicion_luz']:.4f}")
            print(f"Actividad secretora: {p['actividad_secretora']:.4f}")
            print(f"Calibración:       {'reloj real' if reloj_real else 'simulada'}")
            print(f"Latitud/temporada: {p['latitud']} / {p['temporada']}")
            if pineal_orden.get("ordenes"):
                print("\nÓrdenes reflexivas de la pineal:")
                for o in pineal_orden["ordenes"]:
                    print(f"  [{o.get('prioridad', '-')}] {o['orden']}: {o.get('texto', '')}")
            else:
                print("\nSin órdenes reflexivas en este estado.")
        return 0

    if args.modo == "captura":
        try:
            import pygame
            pygame.init(); pantalla = pygame.display.set_mode((cfg.ancho, cfg.alto))
        except Exception:
            pantalla = None
        if pantalla:
            org = QuantumOrganism(cfg); reloj = pygame.time.Clock(); inicio = time.time()
            while time.time() - inicio < (args.segundos or 3.0) and not pygame.event.get(pygame.QUIT):
                org.paso(min(reloj.tick(60) / 1000.0, cfg.dt_max))
            pygame.image.save(pantalla, args.salida); pygame.quit()
        return 0

    # default (sin subcomando): modo ver (GUI interactiva / simulación)
    return modo_ver(cfg, auto=False, captura=None, segundos_max=None,
                    govern=False, evolucionar=False)


def modo_ver(cfg: ConfigOrganismo, auto: bool = False,
             captura: Optional[str] = None, segundos_max: Optional[float] = None,
             govern: bool = False, evolucionar: bool = False) -> int:
    """GUI interactiva con pygame (o simulación en consola si no hay display).

    - auto: emite órdenes automáticamente (gobierno).
    - captura: guarda un PNG al terminar.
    - segundos_max: cierra tras N segundos.
    - govern/evolucionar: flags de compatibilidad (tecla A / auto-gobierno).
    """
    org = QuantumOrganism(cfg)
    if auto or evolucionar:
        org.auto_os = False
    try:
        import pygame
        pygame.init()
        pantalla = pygame.display.set_mode((cfg.ancho, cfg.alto))
    except Exception:
        pantalla = None

    if pantalla is None:
        # Sin display: simulación en consola
        t_fin = segundos_max if segundos_max is not None else 5.0
        while org.t < t_fin:
            org.paso(cfg.dt_max)
            if (auto or govern or evolucionar) and org.t >= org.proxima_orden:
                org.gobernar()
        if captura:
            try:
                with open(captura, "w", encoding="utf-8") as fh:
                    json.dump(org.metricas(), fh, ensure_ascii=False, indent=2)
            except Exception:
                pass
        print(json.dumps(org.metricas(), indent=2, ensure_ascii=False))
        return 0

    reloj = pygame.time.Clock()
    inicio = time.time()
    limite = segundos_max
    if limite is None and captura is not None:
        limite = 4.0
    while True:
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                limite = 0.0
            elif ev.type == pygame.KEYDOWN:
                if ev.key in (pygame.K_ESCAPE, pygame.K_q):
                    limite = 0.0
                elif ev.key == pygame.K_a:
                    org.gobernar()
        dt = min(reloj.tick(60) / 1000.0, cfg.dt_max)
        org.paso(dt)
        if (auto or evolucionar) or govern:
            while org.t >= org.proxima_orden:
                org.gobernar()
        pantalla.fill(NEON["fondo"])
        # ── Glándula pineal virtual (tercer ojo) ──
        # Se dibuja en la parte superior central con un brillo que depende de la melatonina
        if getattr(org, "pineal", None) is not None:
            px, py = cfg.ancho // 2, 46
            mel = org.pineal.melatonina
            # Halo exterior proporcional a la melatonina
            radio_halo = int(8 + 18 * mel)
            color_halo = (
                int(80 + 175 * mel),
                int(60 + 80 * (1 - mel)),
                int(200 - 120 * mel),
            )
            pygame.draw.circle(pantalla, color_halo, (px, py), max(3, radio_halo), 1)
            # Núcleo pineal: color según fase (melatonina alta = violeta, baja = cian)
            color_nucleo = (
                int(120 + 135 * mel),
                int(200 - 140 * mel),
                int(255 - 100 * mel),
            )
            pygame.draw.circle(pantalla, color_nucleo, (px, py), 5)
            # Indicador de fase circadiana: arco horario
            fase = org.pineal.circadian_phase
            pygame.draw.arc(
                pantalla,
                NEON["tenue"],
                pygame.Rect(px - 28, py - 28, 56, 56),
                0, TWO_PI, 1,
            )
            ang = fase - math.pi / 2
            fx = px + int(math.cos(ang) * 28)
            fy = py + int(math.sin(ang) * 28)
            pygame.draw.circle(pantalla, NEON["lima"], (fx, fy), 2)
        for f in org.fotones:
            pygame.draw.circle(pantalla, NEON["ambar"], (int(f.x), int(f.y)), 2)
        for k in org.celulas:
            col = COLOR_NIVEL[k.nivel % len(COLOR_NIVEL)]
            if k.colapsada:
                col = NEON["texto"]
            pygame.draw.circle(pantalla, col, (int(k.x), int(k.y)), max(2, int(k.radio())))
        pygame.display.flip()
        if limite is not None and (time.time() - inicio) >= limite:
            break
    if captura:
        try:
            pygame.image.save(pantalla, captura)
        except Exception:
            pass
    pygame.quit()
    return 0




def modo_demo(cfg: ConfigOrganismo, segundos: float = 20.0) -> dict:
    """Simulación rápida sin ventana. Devuelve métricas."""
    org = QuantumOrganism(cfg)
    dt = cfg.dt_max
    pasos = int(segundos / dt)
    for i in range(pasos):
        if i % 60 == 0:
            org.pulso()
        org.paso(dt)
    return org.metricas()

if __name__ == "__main__":
    raise SystemExit(main())