#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Widget de escritorio del Quantum Organism — panel de diagnóstico y mejora (GTK3).

Complementa a los widgets de recursos (CPU/RAM/disco/GPU): aquí se muestra lo
que aporta el Quantum Organism como herramienta de mejora del sistema:
salud 0-100, diagnóstico y problemas, ajustes activos del SO (gobernador, EPP,
swappiness, vfs_cache_pressure, dirty_ratio), optimizaciones pendientes y
aplicadas, última mejora, seguridad (amenazas, cuarentena, ClamAV) y el pulso
de la glándula pineal.

Lee ~/.quantum_organism_agent/state.json que publica el agente autónomo.
"""
import json
import math
import os
import random
import subprocess
import sys
import time
from pathlib import Path

import cairo
import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, GLib, Gtk, Pango  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    from quantum_mente import Improvisador, TEMAS  # noqa: E402
except Exception:  # pragma: no cover
    Improvisador = None
    TEMAS = ("unidad", "fragmentacion", "hambre", "poder", "muerte",
             "tiempo", "vigilancia", "observador", "origen")

STATE_PATH = Path.home() / ".quantum_organism_agent" / "state.json"
GAP = 12  # separación vertical con el widget macOS de arriba
ANCHO_EXTRA = 64  # un poco más ancho que el de arriba para leer todo el texto

CSS = """
window { background-color: transparent; }
.card {
  background-color: rgba(26, 26, 30, 0.80);
  border-radius: 22px;
  border: 1px solid rgba(255, 255, 255, 0.14);
  padding: 12px 18px;
}
.clock { font-family: "Ubuntu Light"; font-size: 40px; color: #F5F5F7; }
.salud-ok { color: #7CE38B; }
.salud-aviso { color: #FFD60A; }
.salud-malo { color: #FF453A; }
.date { font-size: 13px; color: #A1A1AA; }
.sep { background-color: rgba(255, 255, 255, 0.10); min-height: 1px; }
.stat { font-size: 11px; color: #A1A1AA; }
.value { font-size: 11px; color: #F5F5F7; }
.mente { font-size: 10px; font-style: italic; color: #D9CCFF; }
.cap { font-size: 11px; font-weight: 600; color: #9A8CD8; }
.vivo { font-size: 11px; font-weight: 600; color: #48D158; }
.apagado { font-size: 11px; font-weight: 600; color: #FF453A; }
.alerta { font-size: 11px; font-weight: 600; color: #FF453A; }
progressbar trough { background-color: rgba(255, 255, 255, 0.10); border-radius: 3px; min-height: 5px; border: none; }
progressbar.pineal progress { background-color: #C59CFF; border-radius: 3px; min-height: 5px; }
"""


class WidgetOrganismo(Gtk.Window):
    def __init__(self):
        super().__init__(type=Gtk.WindowType.TOPLEVEL)
        self.set_title("Quantum Organism")
        self.set_decorated(False)
        self.set_keep_below(True)
        self.set_skip_taskbar_hint(True)
        self.set_skip_pager_hint(True)
        self.set_accept_focus(False)
        self.set_type_hint(Gdk.WindowTypeHint.UTILITY)
        self.set_app_paintable(True)

        pantalla = self.get_screen()
        visual = pantalla.get_rgba_visual()
        if visual is not None and pantalla.is_composited():
            self.set_visual(visual)

        proveedor = Gtk.CssProvider()
        proveedor.load_from_data(CSS.encode())
        Gtk.StyleContext.add_provider_for_screen(
            pantalla, proveedor, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

        self._estado = None
        self._ancho_macos = None
        self._mente_improvisador = (Improvisador(random.Random())
                                    if Improvisador is not None else None)
        self._mente_texto = ""
        self._mente_ts = 0.0

        tarjeta = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5)
        tarjeta.get_style_context().add_class("card")

        # Número grande: salud del sistema (0-100)
        self.lbl_score = Gtk.Label(label="--")
        self.lbl_score.get_style_context().add_class("clock")
        self.lbl_score.set_halign(Gtk.Align.START)
        tarjeta.pack_start(self.lbl_score, False, False, 0)

        self.lbl_score_sub = Gtk.Label(label="salud del sistema")
        self.lbl_score_sub.get_style_context().add_class("date")
        self.lbl_score_sub.set_halign(Gtk.Align.START)
        tarjeta.pack_start(self.lbl_score_sub, False, False, 0)

        sep1 = Gtk.Box()
        sep1.get_style_context().add_class("sep")
        tarjeta.pack_start(sep1, False, False, 4)

        self.lbl_estado = Gtk.Label(label="● conectando…")
        self.lbl_estado.get_style_context().add_class("date")
        self.lbl_estado.set_halign(Gtk.Align.CENTER)
        tarjeta.pack_start(self.lbl_estado, False, False, 0)

        # Mapa de la red neuronal interna (10 · 5 · 4) con pesos y activaciones
        self.lbl_red = Gtk.Label(label="red neuronal 10·5·4")
        self.lbl_red.get_style_context().add_class("stat")
        self.lbl_red.set_halign(Gtk.Align.START)
        tarjeta.pack_start(self.lbl_red, False, False, 0)
        self.dibujo_red = Gtk.DrawingArea()
        self.dibujo_red.set_size_request(-1, 58)
        self.dibujo_red.set_hexpand(True)
        self.dibujo_red.connect("draw", self._dibujar_red)
        tarjeta.pack_start(self.dibujo_red, False, False, 0)

        # ── Diagnóstico ─────────────────────────────────────────────
        self.lbl_cap_diag = Gtk.Label(label="diagnóstico")
        self.lbl_cap_diag.get_style_context().add_class("cap")
        self.lbl_cap_diag.set_halign(Gtk.Align.START)
        tarjeta.pack_start(self.lbl_cap_diag, False, False, 0)

        self.lbl_diag = Gtk.Label(label="diagnóstico: --")
        self.lbl_diag.get_style_context().add_class("stat")
        self.lbl_diag.set_halign(Gtk.Align.START)
        self.lbl_diag.set_line_wrap(True)
        self.lbl_diag.set_line_wrap_mode(Pango.WrapMode.WORD_CHAR)
        self.lbl_diag.set_max_width_chars(38)
        tarjeta.pack_start(self.lbl_diag, False, False, 0)

        self.lbl_ultima = Gtk.Label(label="última mejora: --")
        self.lbl_ultima.get_style_context().add_class("stat")
        self.lbl_ultima.set_halign(Gtk.Align.START)
        self.lbl_ultima.set_max_width_chars(38)
        self.lbl_ultima.set_line_wrap(True)
        self.lbl_ultima.set_line_wrap_mode(Pango.WrapMode.WORD_CHAR)
        self.lbl_ultima.set_lines(2)
        self.lbl_ultima.set_ellipsize(Pango.EllipsizeMode.END)
        tarjeta.pack_start(self.lbl_ultima, False, False, 0)

        # ── Ajustes y optimizaciones del SO ─────────────────────────
        self.lbl_cap_opt = Gtk.Label(label="optimización")
        self.lbl_cap_opt.get_style_context().add_class("cap")
        self.lbl_cap_opt.set_halign(Gtk.Align.START)
        tarjeta.pack_start(self.lbl_cap_opt, False, False, 0)

        # Dos pares etiqueta/valor por fila para ahorrar altura
        grid = Gtk.Grid(column_spacing=6, row_spacing=3)
        grid.set_hexpand(True)
        tarjeta.pack_start(grid, False, True, 0)
        self.campos = {}
        filas = [
            (("Gov", "gob"), ("EPP", "epp")),
            (("Swap", "swappiness"), ("vfs", "vfs")),
            (("Dirty", "dirty"), ("Pend", "pend")),
            (("Aplic", "aplicadas"), ("ClamAV", "clamav")),
            (("Amen", "amenazas"), ("Cuar", "cuarentena")),
        ]
        for fila, pares in enumerate(filas):
            for col, (texto, clave) in enumerate(pares):
                etiqueta = Gtk.Label(label=texto)
                etiqueta.get_style_context().add_class("stat")
                etiqueta.set_halign(Gtk.Align.START)
                grid.attach(etiqueta, col * 2, fila, 1, 1)
                valor = Gtk.Label(label="--")
                valor.get_style_context().add_class("value")
                valor.set_halign(Gtk.Align.END)
                valor.set_hexpand(True)
                grid.attach(valor, col * 2 + 1, fila, 1, 1)
                self.campos[clave] = valor

        # ── Glándula pineal virtual ─────────────────────────────────
        sep_p = Gtk.Box()
        sep_p.get_style_context().add_class("sep")
        tarjeta.pack_start(sep_p, False, False, 4)

        self.lbl_pineal_cap = Gtk.Label(label="glándula pineal")
        self.lbl_pineal_cap.get_style_context().add_class("cap")
        self.lbl_pineal_cap.set_halign(Gtk.Align.START)
        tarjeta.pack_start(self.lbl_pineal_cap, False, False, 0)

        grid_p = Gtk.Grid(column_spacing=8, row_spacing=4)
        tarjeta.pack_start(grid_p, False, False, 0)
        self.barras_pineal = {}
        self.valores_pineal = {}
        for i, (texto, clave) in enumerate((("Melatonina", "melatonina"),
                                            ("Luz", "luz"))):
            etiqueta = Gtk.Label(label=texto)
            etiqueta.get_style_context().add_class("stat")
            etiqueta.set_halign(Gtk.Align.START)
            grid_p.attach(etiqueta, 0, i, 1, 1)

            barra = Gtk.ProgressBar()
            barra.get_style_context().add_class("pineal")
            barra.set_hexpand(True)
            barra.set_valign(Gtk.Align.CENTER)
            grid_p.attach(barra, 1, i, 1, 1)

            valor = Gtk.Label(label="--")
            valor.get_style_context().add_class("value")
            valor.set_halign(Gtk.Align.END)
            valor.set_size_request(40, -1)
            grid_p.attach(valor, 2, i, 1, 1)
            self.barras_pineal[clave] = barra
            self.valores_pineal[clave] = valor

        self.lbl_pineal_info = Gtk.Label(label="fase -- · --")
        self.lbl_pineal_info.get_style_context().add_class("stat")
        self.lbl_pineal_info.set_halign(Gtk.Align.START)
        self.lbl_pineal_info.set_max_width_chars(38)
        self.lbl_pineal_info.set_ellipsize(Pango.EllipsizeMode.END)
        tarjeta.pack_start(self.lbl_pineal_info, False, False, 0)

        # ── Discurso filosófico improvisado ────────────────────────
        sep_d = Gtk.Box()
        sep_d.get_style_context().add_class("sep")
        tarjeta.pack_start(sep_d, False, False, 4)

        self.lbl_mente_cap = Gtk.Label(label="discurso filosófico")
        self.lbl_mente_cap.get_style_context().add_class("cap")
        self.lbl_mente_cap.set_halign(Gtk.Align.START)
        tarjeta.pack_start(self.lbl_mente_cap, False, False, 0)

        self.lbl_mente = Gtk.Label(label="…")
        self.lbl_mente.get_style_context().add_class("mente")
        self.lbl_mente.set_halign(Gtk.Align.START)
        self.lbl_mente.set_valign(Gtk.Align.START)
        self.lbl_mente.set_line_wrap(True)
        self.lbl_mente.set_line_wrap_mode(Pango.WrapMode.WORD_CHAR)
        self.lbl_mente.set_max_width_chars(38)
        self.lbl_mente.set_lines(3)
        self.lbl_mente.set_ellipsize(Pango.EllipsizeMode.END)
        tarjeta.pack_start(self.lbl_mente, False, False, 0)

        sep_m = Gtk.Box()
        sep_m.get_style_context().add_class("sep")
        tarjeta.pack_start(sep_m, False, False, 4)

        self.lbl_motor = Gtk.Label(label="motor: --")
        self.lbl_motor.get_style_context().add_class("stat")
        self.lbl_motor.set_halign(Gtk.Align.START)
        self.lbl_motor.set_max_width_chars(40)
        self.lbl_motor.set_ellipsize(Pango.EllipsizeMode.END)
        tarjeta.pack_start(self.lbl_motor, False, False, 0)

        self.add(tarjeta)
        self.connect("destroy", Gtk.main_quit)
        self.connect("map-event", lambda *_: GLib.idle_add(self._subir))
        self.show_all()

        self._posicionar()
        GLib.timeout_add(1000, self._tick)
        GLib.timeout_add(1000, self._posicionar)
        GLib.timeout_add_seconds(4, self._mantener_visible)

    # ── discurso filosófico improvisado ────────────────────────────
    def _improvisar_discurso(self, est, org, con, sis, salud, seg, pineal, ag):
        """Improvisa un discurso con la gramática combinatoria de quantum_mente
        alimentada con variables vivas del sistema (salud, gobernador, pineal,
        temperatura, seguridad, mejoras...) y azar."""
        if self._mente_improvisador is None:
            return ""
        try:
            temps = sis.get("temperaturas_c") or []
            try:
                temp_max = max(float(x) for x in temps)
            except Exception:
                temp_max = 0.0
            try:
                carga = float((sis.get("loadavg") or (0.0,))[0]
                              / max(1, int(sis.get("nucleos") or 1)))
            except Exception:
                carga = 0.0
            clam = seg.get("clamav") or {}
            yo = est.get("yo") or {}
            desp = est.get("despertar") or {}
            d = {
                "n": int(org.get("celulas", 0) or 0),
                "coher": float(org.get("coherencia", 0.0) or 0.0),
                "energ": float(org.get("energia_media", 0.0) or 0.0),
                "fitness": float(org.get("fitness", 0.0) or 0.0),
                "plenitud": float(con.get("plenitud", 0.0) or 0.0),
                "nivel": float(con.get("nivel", 0.0) or 0.0),
                "gen": int(org.get("generacion_max", 0) or 0),
                "t": float(org.get("t", 0.0) or 0.0),
                "muertes": int(org.get("muertes", 0) or 0),
                "amenazas": int(seg.get("amenazas", 0) or 0),
                "perfil": (sis.get("postcuantica") or {}).get("perfil") or "equilibrio",
                "entrenamientos": int(con.get("entrenamientos", 0) or 0),
                "orden": "ninguna",
                "salud": int(salud.get("puntuacion", 0) or 0),
                "gobernador": sis.get("governor") or "desconocido",
                "epp": sis.get("epp") or "desconocido",
                "swappiness": int(sis.get("swappiness")
                                   if sis.get("swappiness") is not None else 60),
                "vfs": int(sis.get("vfs_cache_pressure")
                           if sis.get("vfs_cache_pressure") is not None else 100),
                "dirty": int(sis.get("dirty_ratio")
                             if sis.get("dirty_ratio") is not None else 20),
                "temp": temp_max,
                "melatonina": float(pineal.get("melatonina", 0.0) or 0.0),
                "luz": float(pineal.get("exposicion_luz", 0.0) or 0.0),
                "fase": pineal.get("fase_dia") or "limbo",
                "temporada": pineal.get("temporada") or "equinoccio",
                "latitud": float(pineal.get("latitud", 0.0) or 0.0),
                "mejoras": int(sis.get("mejoras_aplicadas", 0) or 0),
                "pendientes": int(sis.get("mejoras_pendientes",
                                          len(sis.get("plan") or [])) or 0),
                "cuarentena": int(seg.get("cuarentena", 0) or 0),
                "firmas": int(clam.get("firmas", 0) or 0),
                "hora": pineal.get("hora_local") or time.strftime("%H:%M"),
                "carga": carga,
                "uptime": float(ag.get("uptime_s", 0.0) or 0.0),
                "yo_auto": float(yo.get("autoconocimiento", 0.0) or 0.0),
                "yo_revisiones": int(yo.get("revisiones", 0) or 0),
                "yo_contradicciones": int(yo.get("contradicciones", 0) or 0),
                "despertar_eslabon": str(desp.get("eslabon") or "ninguno"),
                "despertar_punt": float(desp.get("puntuacion", 0.0) or 0.0),
                "despertar_criterios": (
                    f"{(desp.get('protocolo') or {}).get('aprobados', 0)}"
                    f"/{(desp.get('protocolo') or {}).get('total', 0)}"),
            }
            temas = list(TEMAS) if TEMAS else ["unidad", "fragmentacion", "hambre",
                                               "poder", "muerte", "tiempo",
                                               "vigilancia", "observador", "origen"]
            tema_agente = ((est.get("mente") or {}).get("pensamiento_actual") or {}).get("tema")
            if tema_agente in temas and random.random() < 0.6:
                tema = tema_agente
            else:
                tema = random.choice(temas)
            return self._mente_improvisador.discurso(d, tema, max_len=170)
        except Exception:
            return ""

    # ── gráfica de la red neuronal ─────────────────────────────────
    def _dibujar_red(self, widget, cr):
        w = widget.get_allocated_width()
        h = widget.get_allocated_height()
        if w <= 10 or h <= 10:
            return False
        est = self._estado or {}
        red = est.get("red_neuronal") or {}
        act_e = red.get("activacion_entrada") or []
        act_h = red.get("activacion_oculta") or []
        act_s = red.get("activacion_salida") or []
        pesos_eh = red.get("pesos_oculto") or []
        pesos_hs = red.get("pesos_salida") or []
        n_e = int(red.get("entradas") or len(act_e) or 10)
        n_h = int(red.get("ocultas") or len(act_h) or 5)
        n_s = int(red.get("salidas") or len(act_s) or 4)

        x_e, x_h, x_s = 6.0, w / 2.0, w - 6.0

        def _yes(n):
            if n <= 1:
                return [h / 2.0]
            top, bot = 5.0, h - 5.0
            return [top + i * (bot - top) / (n - 1) for i in range(n)]

        y_e, y_h, y_s = _yes(n_e), _yes(n_h), _yes(n_s)

        for j in range(min(n_h, len(pesos_eh))):
            fila = pesos_eh[j]
            for i in range(min(n_e, len(fila))):
                peso = float(fila[i])
                a = min(1.0, abs(peso) / 0.45)
                if a < 0.08:
                    continue
                if peso >= 0:
                    cr.set_source_rgba(0.56, 0.56, 0.94, 0.10 + 0.45 * a)
                else:
                    cr.set_source_rgba(1.0, 0.62, 0.04, 0.10 + 0.45 * a)
                cr.set_line_width(0.5 + 1.1 * a)
                cr.move_to(x_e, y_e[i])
                cr.line_to(x_h, y_h[j])
                cr.stroke()
        for k in range(min(n_s, len(pesos_hs))):
            fila = pesos_hs[k]
            for j in range(min(n_h, len(fila))):
                peso = float(fila[j])
                a = min(1.0, abs(peso) / 0.45)
                if a < 0.08:
                    continue
                if peso >= 0:
                    cr.set_source_rgba(0.56, 0.56, 0.94, 0.10 + 0.45 * a)
                else:
                    cr.set_source_rgba(1.0, 0.62, 0.04, 0.10 + 0.45 * a)
                cr.set_line_width(0.5 + 1.1 * a)
                cr.move_to(x_h, y_h[j])
                cr.line_to(x_s, y_s[k])
                cr.stroke()

        def _nodos(x, ys, acts, radio):
            for i, y in enumerate(ys):
                a = float(acts[i]) if i < len(acts) else 0.0
                a = max(0.0, min(1.0, a))
                r = 0.30 + 0.62 * a
                g = 0.30 + 0.50 * a
                b = 0.38 + 0.54 * a
                cr.set_source_rgba(r, g, b, 0.85)
                cr.arc(x, y, radio, 0, 2 * math.pi)
                cr.fill()
                cr.set_source_rgba(0.10, 0.10, 0.14, 0.9)
                cr.set_line_width(0.7)
                cr.arc(x, y, radio, 0, 2 * math.pi)
                cr.stroke()

        _nodos(x_e, y_e, act_e, 2.4)
        _nodos(x_h, y_h, act_h, 3.0)
        _nodos(x_s, y_s, act_s, 3.2)
        return False

    # ── colocación: justo debajo del widget macOS ──────────────────
    def _subir(self):
        ventana = self.get_window()
        if ventana is not None:
            ventana.raise_()
        return False

    def _mantener_visible(self):
        self._subir()
        return True

    @staticmethod
    def _geometria_macos():
        """Localiza la ventana de ~/.local/share/macos-widget/widget.py."""
        try:
            pids = []
            for entrada in os.listdir("/proc"):
                if not entrada.isdigit():
                    continue
                try:
                    with open(f"/proc/{entrada}/cmdline", "rb") as fh:
                        cmd = fh.read().replace(b"\x00", b" ").decode("utf-8", "ignore")
                    if "macos-widget/widget.py" in cmd:
                        pids.append(entrada)
                except OSError:
                    continue
            for pid in pids:
                salida = subprocess.run(
                    ["xdotool", "search", "--pid", pid, "--onlyvisible"],
                    capture_output=True, text=True, timeout=2).stdout.split()
                for wid in salida:
                    geo = subprocess.run(
                        ["xdotool", "getwindowgeometry", "--shell", wid],
                        capture_output=True, text=True, timeout=2).stdout
                    datos = {}
                    for linea in geo.splitlines():
                        if "=" in linea:
                            k, v = linea.split("=", 1)
                            datos[k.strip()] = v.strip()
                    if all(k in datos for k in ("X", "Y", "WIDTH", "HEIGHT")):
                        return (int(datos["X"]), int(datos["Y"]),
                                int(datos["WIDTH"]), int(datos["HEIGHT"]))
        except Exception:
            pass
        return None

    def _posicionar(self):
        geo = self._geometria_macos()
        if geo is not None:
            x, y, w, h = geo
            ancho = w + ANCHO_EXTRA
            pantalla = Gdk.Display.get_default()
            try:
                monitor = pantalla.get_monitor_at_point(x, y)
            except Exception:
                monitor = pantalla.get_primary_monitor()
            gm = monitor.get_geometry()
            # Centrado bajo el widget de arriba, sin salirse del monitor
            x = x - (ancho - w) // 2
            x = max(gm.x + 8, min(x, gm.x + gm.width - ancho - 8))
            if self._ancho_macos != ancho:
                self._ancho_macos = ancho
                self.set_size_request(ancho, -1)
            tam = self.get_size()
            if tam[0] != ancho:
                self.resize(ancho, max(1, tam[1]))
            self.move(x, y + h + GAP)
        else:
            pantalla = Gdk.Display.get_default()
            monitor = pantalla.get_primary_monitor()
            gm = monitor.get_geometry()
            w, _h = self.get_size()
            self.move(gm.x + gm.width - w - 36, gm.y + 44 + 293 + GAP)
        return True

    # ── datos ──────────────────────────────────────────────────────
    def _leer_estado(self):
        try:
            with open(STATE_PATH, "r", encoding="utf-8") as fh:
                self._estado = json.load(fh)
        except Exception:
            pass

    def _tick(self):
        self._leer_estado()
        est = self._estado or {}
        ts = float(est.get("actualizado", 0) or 0)
        fresco = bool(est) and (time.time() - ts) < 6.0
        org = est.get("organismo", {}) or {}
        con = est.get("conciencia", {}) or {}
        sis = est.get("sistema", {}) or {}
        seg = est.get("seguridad", {}) or {}
        salud = est.get("salud", {}) or {}
        ag = est.get("agente", {}) or {}

        def _num(x, dec=2):
            try:
                return f"{float(x):.{dec}f}"
            except Exception:
                return "--"

        def _val(v):
            if v is None or v == "":
                return "--"
            return str(v)

        # Puntuación de salud del sistema
        ctx_score = self.lbl_score.get_style_context()
        for cls in ("salud-ok", "salud-aviso", "salud-malo"):
            ctx_score.remove_class(cls)
        if fresco and salud.get("puntuacion") is not None:
            punt = int(salud.get("puntuacion", 0) or 0)
            self.lbl_score.set_text(str(punt))
            nivel = str(salud.get("nivel") or "")
            self.lbl_score_sub.set_text(f"salud del sistema · {nivel}")
            ctx_score.add_class("salud-ok" if punt >= 75 else (
                "salud-aviso" if punt >= 50 else "salud-malo"))
        else:
            self.lbl_score.set_text("--")
            self.lbl_score_sub.set_text("salud del sistema")

        # Estado (en vivo / sin señal)
        ctx = self.lbl_estado.get_style_context()
        if fresco:
            up = int(ag.get("uptime_s", 0) or 0)
            h, rem = divmod(up, 3600)
            m, s = divmod(rem, 60)
            tiempo = f"{h}h {m:02d}m" if h else f"{m}m {s:02d}s"
            self.lbl_estado.set_text(f"● en vivo · {tiempo}")
            ctx.remove_class("apagado")
            ctx.add_class("vivo")
        else:
            self.lbl_estado.set_text("● sin señal")
            ctx.remove_class("vivo")
            ctx.add_class("apagado")

        # Diagnóstico: hasta 2 problemas relevantes o "sin incidencias"
        ctx_d = self.lbl_diag.get_style_context()
        ctx_d.remove_class("alerta")
        ctx_d.remove_class("vivo")
        if fresco:
            probs = salud.get("problemas") or []
            if probs:
                p0 = probs[0]
                self.lbl_diag.set_text(f"⚠ {p0.get('titulo', '')}: {p0.get('detalle', '')}")
                self.lbl_diag.set_tooltip_text(
                    "\n".join(f"[{p.get('severidad', '').upper()}] {p.get('titulo', '')}: "
                              f"{p.get('detalle', '')}" for p in probs))
                if any(p.get("severidad") in ("alta", "critica") for p in probs):
                    ctx_d.add_class("alerta")
            else:
                self.lbl_diag.set_text("✓ sin incidencias detectadas")
                self.lbl_diag.set_tooltip_text(None)
                ctx_d.add_class("vivo")
        else:
            self.lbl_diag.set_text("diagnóstico: --")
            self.lbl_diag.set_tooltip_text(None)

        # Última mejora aplicada
        ultimas = sis.get("ultimas_mejoras") or []
        if fresco and ultimas:
            u = ultimas[-1] or {}
            self.lbl_ultima.set_text(
                f"última mejora: {u.get('titulo', '--')} "
                f"{u.get('actual', '')}→{u.get('objetivo', '')}")
            self.lbl_ultima.set_tooltip_text(
                f"{u.get('titulo', '')}: {u.get('actual', '')} → {u.get('objetivo', '')}\n"
                f"{u.get('motivo', '')}")
        else:
            self.lbl_ultima.set_text("última mejora: --")
            self.lbl_ultima.set_tooltip_text(None)

        # Ajustes activos del SO y optimizaciones
        gov = str(sis.get("governor") or "--") if fresco else "--"
        self.campos["gob"].set_text({
            "performance": "perf", "powersave": "powersave",
            "schedutil": "schedutil", "ondemand": "ondemand",
        }.get(gov, gov))
        epp = str(sis.get("epp") or "--") if fresco else "--"
        self.campos["epp"].set_text({
            "performance": "perf", "balance_performance": "bal-perf",
            "balance_power": "bal-power", "power": "power",
        }.get(epp, epp))
        self.campos["swappiness"].set_text(
            _val(sis.get("swappiness")) if fresco else "--")
        self.campos["vfs"].set_text(
            _val(sis.get("vfs_cache_pressure")) if fresco else "--")
        self.campos["dirty"].set_text(
            _val(sis.get("dirty_ratio")) if fresco else "--")
        pend = int(sis.get("mejoras_pendientes", len(sis.get("plan") or [])) or 0) if fresco else 0
        self.campos["pend"].set_text(str(pend) if fresco else "--")
        ctx_p = self.campos["pend"].get_style_context()
        if fresco and pend > 0:
            ctx_p.add_class("alerta")
        else:
            ctx_p.remove_class("alerta")
        aplicadas = int(sis.get("mejoras_aplicadas", 0) or 0) if fresco else 0
        self.campos["aplicadas"].set_text(str(aplicadas) if fresco else "--")

        # Seguridad: amenazas, cuarentena y estado de ClamAV
        amenazas = int(seg.get("amenazas", 0) or 0) if fresco else 0
        self.campos["amenazas"].set_text(str(amenazas) if fresco else "--")
        ctx_a = self.campos["amenazas"].get_style_context()
        if fresco and amenazas > 0:
            ctx_a.add_class("alerta")
        else:
            ctx_a.remove_class("alerta")
        cuarentena = int(seg.get("cuarentena", 0) or 0) if fresco else 0
        self.campos["cuarentena"].set_text(str(cuarentena) if fresco else "--")
        ctx_c = self.campos["cuarentena"].get_style_context()
        if fresco and cuarentena > 0:
            ctx_c.add_class("alerta")
        else:
            ctx_c.remove_class("alerta")
        clam = seg.get("clamav") or {}
        ctx_cl = self.campos["clamav"].get_style_context()
        ctx_cl.remove_class("alerta")
        if fresco:
            if clam.get("disponible"):
                firmas = clam.get("firmas")
                if isinstance(firmas, (int, float)):
                    txt = f"{float(firmas) / 1000.0:.1f}k"
                else:
                    txt = str(clam.get("motor") or "on")
                self.campos["clamav"].set_text(txt)
                self.campos["clamav"].set_tooltip_text(
                    f"{clam.get('motor')} · {clam.get('version')} · "
                    f"firmas {clam.get('firmas')} · {clam.get('fecha_firmas')}")
                if clam.get("error"):
                    ctx_cl.add_class("alerta")
                    self.campos["clamav"].set_tooltip_text(
                        f"error: {clam.get('error')} · {self.campos['clamav'].get_tooltip_text() or ''}")
            else:
                self.campos["clamav"].set_text("no disp.")
                self.campos["clamav"].set_tooltip_text("ClamAV no detectado")
        else:
            self.campos["clamav"].set_text("--")
            self.campos["clamav"].set_tooltip_text(None)

        # Glándula pineal virtual (melatonina, luz, fase, calibración)
        pineal = est.get("pineal") or org.get("pineal") or {}
        mel = float(pineal.get("melatonina", 0) or 0) if fresco else 0.0
        luz = float(pineal.get("exposicion_luz", 0) or 0) if fresco else 0.0
        self.barras_pineal["melatonina"].set_fraction(
            max(0.0, min(1.0, mel)) if fresco else 0.0)
        self.valores_pineal["melatonina"].set_text(_num(mel) if fresco else "--")
        self.barras_pineal["luz"].set_fraction(
            max(0.0, min(1.0, luz)) if fresco else 0.0)
        self.valores_pineal["luz"].set_text(_num(luz) if fresco else "--")
        if fresco:
            fase = str(pineal.get("fase_dia") or "--")
            temp = {"solsticio_invierno": "inv",
                    "solsticio_verano": "ver",
                    "equinoccio": "eq"}.get(
                        pineal.get("temporada"), str(pineal.get("temporada") or "--"))
            cal = "real" if pineal.get("reloj_real") else "sim"
            partes = [fase, temp]
            try:
                partes.append(f"{float(pineal.get('latitud')):.0f}°")
            except Exception:
                pass
            partes.append(cal)
            self.lbl_pineal_info.set_text(" · ".join(partes))
            hora_local = pineal.get("hora_local")
            self.lbl_pineal_cap.set_text(
                f"glándula pineal · {hora_local}" if hora_local else "glándula pineal")
        else:
            self.lbl_pineal_info.set_text("fase -- · --")
            self.lbl_pineal_cap.set_text("glándula pineal")

        # Discurso filosófico: improvisación aleatoria con variables vivas (cada ~5 s)
        mente = est.get("mente") or {}
        pens_agente = (mente.get("pensamiento_actual") or {}).get("texto")
        ahora = time.time()
        if fresco and (not self._mente_texto or (ahora - self._mente_ts) >= 5.0):
            self._mente_ts = ahora
            nuevo = self._improvisar_discurso(est, org, con, sis, salud, seg, pineal, ag)
            self._mente_texto = nuevo or (pens_agente if isinstance(pens_agente, str) else "")
        elif not fresco:
            self._mente_texto = ""
            self._mente_ts = 0.0
        self.lbl_mente.set_text(
            self._mente_texto or (pens_agente if (fresco and pens_agente) else "…"))

        # Motor interno (organismo) en una línea discreta
        if fresco:
            nivel = float(con.get("nivel", 0) or 0)
            cel = int(org.get("celulas", 0) or 0)
            yo_est = est.get("yo") or {}
            auto = float(yo_est.get("autoconocimiento", 0.0) or 0.0)
            desp_est = est.get("despertar") or {}
            proto = desp_est.get("protocolo") or {}
            crits = (f"{proto.get('aprobados', 0)}/{proto.get('total', 0)}"
                     if proto else "--")
            self.lbl_motor.set_text(f"motor: yo {auto:.2f} · despertar {crits}")
            teorias = desp_est.get("teorias") or {}
            self.lbl_motor.set_tooltip_text(
                f"{desp_est.get('declaracion') or 'sin declaración'}\n"
                f"Mejor eslabón: {desp_est.get('eslabon') or '--'} "
                f"(puntuación {float(desp_est.get('puntuacion', 0.0) or 0.0):.2f})\n"
                f"Teorías: {teorias.get('veredicto') or '--'}\n"
                f"Consciencia simulada {nivel:.2f} · {cel} células")
        else:
            self.lbl_motor.set_text("motor: --")
            self.lbl_motor.set_tooltip_text(None)

        # Etiqueta y redibujado del mapa de la red neuronal
        red = est.get("red_neuronal") or {}
        try:
            n_e = int(red.get("entradas") or 10)
            n_h = int(red.get("ocultas") or 5)
            n_s = int(red.get("salidas") or 4)
        except Exception:
            n_e, n_h, n_s = 10, 5, 4
        self.lbl_red.set_text(f"red neuronal {n_e}·{n_h}·{n_s}")
        try:
            self.dibujo_red.queue_draw()
        except Exception:
            pass
        return True


if __name__ == "__main__":
    WidgetOrganismo()
    Gtk.main()
