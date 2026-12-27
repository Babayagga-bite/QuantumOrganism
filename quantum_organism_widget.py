#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Widget de escritorio del Quantum Organism — panel de salud y mejora del sistema (GTK3).

Muestra la puntuación de salud del sistema, métricas reales (CPU, RAM, disco,
temperatura, GPU), gobernador/EPP, amenazas de seguridad, optimizaciones
pendientes/aplicadas, última mejora y el pulso de la glándula pineal.

Lee ~/.quantum_organism_agent/state.json que publica el agente autónomo.
"""
import json
import os
import subprocess
import time
from pathlib import Path

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, GLib, Gtk, Pango  # noqa: E402

STATE_PATH = Path.home() / ".quantum_organism_agent" / "state.json"
GAP = 12  # separación vertical con el widget macOS de arriba

CSS = """
window { background-color: transparent; }
.card {
  background-color: rgba(26, 26, 30, 0.80);
  border-radius: 22px;
  border: 1px solid rgba(255, 255, 255, 0.14);
  padding: 20px 24px;
}
.clock { font-family: "Ubuntu Light"; font-size: 56px; color: #F5F5F7; }
.salud-ok { color: #7CE38B; }
.salud-aviso { color: #FFD60A; }
.salud-malo { color: #FF453A; }
.date { font-size: 13px; color: #A1A1AA; }
.sep { background-color: rgba(255, 255, 255, 0.10); min-height: 1px; }
.stat { font-size: 11px; color: #A1A1AA; }
.value { font-size: 11px; color: #F5F5F7; }
.cap { font-size: 11px; font-weight: 600; color: #9A8CD8; }
.vivo { font-size: 11px; font-weight: 600; color: #48D158; }
.apagado { font-size: 11px; font-weight: 600; color: #FF453A; }
.alerta { font-size: 11px; font-weight: 600; color: #FF453A; }
progressbar trough { background-color: rgba(255, 255, 255, 0.10); border-radius: 3px; min-height: 5px; border: none; }
progressbar progress { background-color: #8E8EF0; border-radius: 3px; min-height: 5px; }
progressbar.pineal progress { background-color: #C59CFF; }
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

        tarjeta = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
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

        # ── Métricas reales del sistema ─────────────────────────────
        self.lbl_cap_sys = Gtk.Label(label="sistema")
        self.lbl_cap_sys.get_style_context().add_class("cap")
        self.lbl_cap_sys.set_halign(Gtk.Align.START)
        tarjeta.pack_start(self.lbl_cap_sys, False, False, 0)

        grid = Gtk.Grid(column_spacing=8, row_spacing=4)
        tarjeta.pack_start(grid, False, False, 0)

        self.barras_sys = {}
        self.valores_sys = {}
        filas_barras = [("CPU", "cpu"), ("RAM", "ram"), ("Disco", "disco"),
                        ("Temp", "temp"), ("GPU", "gpu")]
        for i, (texto, clave) in enumerate(filas_barras):
            etiqueta = Gtk.Label(label=texto)
            etiqueta.get_style_context().add_class("stat")
            etiqueta.set_halign(Gtk.Align.START)
            grid.attach(etiqueta, 0, i, 1, 1)

            barra = Gtk.ProgressBar()
            barra.set_hexpand(True)
            barra.set_valign(Gtk.Align.CENTER)
            grid.attach(barra, 1, i, 1, 1)

            valor = Gtk.Label(label="--")
            valor.get_style_context().add_class("value")
            valor.set_halign(Gtk.Align.END)
            valor.set_size_request(40, -1)
            grid.attach(valor, 2, i, 1, 1)
            self.barras_sys[clave] = barra
            self.valores_sys[clave] = valor

        fila = len(filas_barras)
        for texto, attr in (("Gobernador", "lbl_gob"), ("EPP", "lbl_epp"),
                            ("Amenazas", "lbl_amenazas"),
                            ("Pendientes", "lbl_pend"),
                            ("Aplicadas", "lbl_aplicadas")):
            etiqueta = Gtk.Label(label=texto)
            etiqueta.get_style_context().add_class("stat")
            etiqueta.set_halign(Gtk.Align.START)
            grid.attach(etiqueta, 0, fila, 1, 1)
            valor = Gtk.Label(label="--")
            valor.get_style_context().add_class("value")
            valor.set_halign(Gtk.Align.END)
            grid.attach(valor, 2, fila, 1, 1)
            setattr(self, attr, valor)
            fila += 1

        self.lbl_diag = Gtk.Label(label="diagnóstico: --")
        self.lbl_diag.get_style_context().add_class("stat")
        self.lbl_diag.set_halign(Gtk.Align.START)
        self.lbl_diag.set_max_width_chars(28)
        self.lbl_diag.set_ellipsize(Pango.EllipsizeMode.END)
        tarjeta.pack_start(self.lbl_diag, False, False, 0)

        self.lbl_ultima = Gtk.Label(label="última mejora: --")
        self.lbl_ultima.get_style_context().add_class("stat")
        self.lbl_ultima.set_halign(Gtk.Align.START)
        self.lbl_ultima.set_max_width_chars(28)
        self.lbl_ultima.set_ellipsize(Pango.EllipsizeMode.END)
        tarjeta.pack_start(self.lbl_ultima, False, False, 0)

        # ── Glándula pineal virtual (datos calibrados del agente) ──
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
        self.lbl_pineal_info.set_max_width_chars(30)
        self.lbl_pineal_info.set_ellipsize(Pango.EllipsizeMode.END)
        tarjeta.pack_start(self.lbl_pineal_info, False, False, 0)

        sep_m = Gtk.Box()
        sep_m.get_style_context().add_class("sep")
        tarjeta.pack_start(sep_m, False, False, 4)

        self.lbl_motor = Gtk.Label(label="motor: --")
        self.lbl_motor.get_style_context().add_class("stat")
        self.lbl_motor.set_halign(Gtk.Align.START)
        self.lbl_motor.set_max_width_chars(30)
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
            if self._ancho_macos != w:
                self._ancho_macos = w
                self.set_size_request(w, -1)
            tam = self.get_size()
            if tam[0] != w:
                self.resize(w, max(1, tam[1]))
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

        # Métricas reales: CPU, RAM, disco, temperatura máxima y GPU
        temps = sis.get("temperaturas_c") or []
        try:
            temp_max = max(float(x) for x in temps)
        except Exception:
            temp_max = None
        uso_cpu = sis.get("uso_cpu_pct")
        gpu = sis.get("gpu") or {}
        gpu_util = gpu.get("utilizacion_pct") if gpu.get("disponible") else None

        def _pct(v):
            try:
                return f"{float(v):.0f}%"
            except Exception:
                return "--"

        datos = {
            "cpu": ((float(uso_cpu) if uso_cpu is not None else 0.0) / 100.0,
                    _pct(uso_cpu) if uso_cpu is not None else "--"),
            "ram": ((float(sis.get("mem_uso_pct") or 0.0)) / 100.0,
                    _pct(sis.get("mem_uso_pct"))),
            "disco": ((float(sis.get("disco_uso_pct") or 0.0)) / 100.0,
                      _pct(sis.get("disco_uso_pct"))),
            "temp": ((temp_max or 0.0) / 100.0,
                     f"{temp_max:.0f}°C" if temp_max is not None else "--"),
            "gpu": ((float(gpu_util) if gpu_util is not None else 0.0) / 100.0,
                    _pct(gpu_util) if gpu_util is not None else "--"),
        }
        for clave, (frac, txt) in datos.items():
            self.barras_sys[clave].set_fraction(
                max(0.0, min(1.0, frac)) if fresco else 0.0)
            self.valores_sys[clave].set_text(txt if fresco else "--")
        ctx_t = self.valores_sys["temp"].get_style_context()
        if fresco and temp_max is not None and temp_max >= 85.0:
            ctx_t.add_class("alerta")
        else:
            ctx_t.remove_class("alerta")

        # Gobernador, EPP y contadores de seguridad / optimización
        gov = str(sis.get("governor") or "--") if fresco else "--"
        self.lbl_gob.set_text({
            "performance": "perf", "powersave": "powersave",
            "schedutil": "schedutil", "ondemand": "ondemand",
        }.get(gov, gov))
        epp = str(sis.get("epp") or "--") if fresco else "--"
        self.lbl_epp.set_text({
            "performance": "perf", "balance_performance": "bal-perf",
            "balance_power": "bal-power", "power": "power",
        }.get(epp, epp))

        amenazas = int(seg.get("amenazas", 0) or 0) if fresco else 0
        self.lbl_amenazas.set_text(str(amenazas) if fresco else "--")
        ctx_a = self.lbl_amenazas.get_style_context()
        if fresco and amenazas > 0:
            ctx_a.add_class("alerta")
        else:
            ctx_a.remove_class("alerta")

        pend = int(sis.get("mejoras_pendientes", len(sis.get("plan") or [])) or 0) if fresco else 0
        self.lbl_pend.set_text(str(pend) if fresco else "--")
        ctx_p = self.lbl_pend.get_style_context()
        if fresco and pend > 0:
            ctx_p.add_class("alerta")
        else:
            ctx_p.remove_class("alerta")

        aplicadas = int(sis.get("mejoras_aplicadas", 0) or 0) if fresco else 0
        self.lbl_aplicadas.set_text(str(aplicadas) if fresco else "--")

        # Diagnóstico: primer problema de salud o "sin incidencias"
        ctx_d = self.lbl_diag.get_style_context()
        ctx_d.remove_class("alerta")
        ctx_d.remove_class("vivo")
        if fresco:
            probs = salud.get("problemas") or []
            if probs:
                pr = probs[0]
                self.lbl_diag.set_text(f"⚠ {pr.get('titulo', '')}: {pr.get('detalle', '')}")
                if pr.get("severidad") in ("alta", "critica"):
                    ctx_d.add_class("alerta")
            else:
                self.lbl_diag.set_text("✓ sin incidencias detectadas")
                ctx_d.add_class("vivo")
        else:
            self.lbl_diag.set_text("diagnóstico: --")

        # Última mejora aplicada
        ultimas = sis.get("ultimas_mejoras") or []
        if fresco and ultimas:
            u = ultimas[-1] or {}
            self.lbl_ultima.set_text(
                f"última mejora: {u.get('titulo', '--')} "
                f"{u.get('actual', '')}→{u.get('objetivo', '')}")
        else:
            self.lbl_ultima.set_text("última mejora: --")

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

        # Motor interno (organismo) en una línea discreta
        if fresco:
            nivel = float(con.get("nivel", 0) or 0)
            fit = float(org.get("fitness", 0) or 0)
            cel = int(org.get("celulas", 0) or 0)
            self.lbl_motor.set_text(
                f"motor: consciencia {nivel:.2f} · {cel} células · fitness {fit:.2f}")
        else:
            self.lbl_motor.set_text("motor: --")
        return True


if __name__ == "__main__":
    WidgetOrganismo()
    Gtk.main()
