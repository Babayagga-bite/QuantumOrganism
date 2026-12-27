#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Widget de escritorio del Quantum Organism — estilo macOS (GTK3).

Mismo lenguaje visual que el widget de reloj/calendario del escritorio
(tarjeta rgba(26,26,30,0.80), radio 22, borde sutil, número grande en
Ubuntu Light 56px, barras #8E8EF0...) y colocado justo debajo de él,
en la capa de escritorio (keep_below) para no tapar nunca las ventanas.

Lee ~/.quantum_organism_agent/state.json que publica el agente autónomo
persistente (quantum_organism_agent.py).
"""
import json
import math
import os
import subprocess
import time
from pathlib import Path

import cairo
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
.date { font-size: 13px; color: #A1A1AA; }
.sep { background-color: rgba(255, 255, 255, 0.10); min-height: 1px; }
.month { font-size: 12px; font-weight: 600; color: #F5F5F7; }
.stat { font-size: 11px; color: #A1A1AA; }
.value { font-size: 11px; color: #F5F5F7; }
.insight { font-size: 11px; color: #D8D8DE; }
.mente { font-size: 12px; font-style: italic; color: #D9CCFF; }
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

        # Número grande: nivel de auto-consciencia (como el reloj del vecino)
        self.lbl_nivel = Gtk.Label(label="--")
        self.lbl_nivel.get_style_context().add_class("clock")
        self.lbl_nivel.set_halign(Gtk.Align.START)
        tarjeta.pack_start(self.lbl_nivel, False, False, 0)

        self.lbl_sub = Gtk.Label(label="auto-consciencia")
        self.lbl_sub.get_style_context().add_class("date")
        self.lbl_sub.set_halign(Gtk.Align.START)
        tarjeta.pack_start(self.lbl_sub, False, False, 0)

        sep1 = Gtk.Box()
        sep1.get_style_context().add_class("sep")
        tarjeta.pack_start(sep1, False, False, 4)

        self.lbl_estado = Gtk.Label(label="● conectando…")
        self.lbl_estado.get_style_context().add_class("date")
        self.lbl_estado.set_halign(Gtk.Align.CENTER)
        tarjeta.pack_start(self.lbl_estado, False, False, 0)

        # Gráfica de la red neuronal (10 · 5 · 4) con pesos y activaciones
        self.lbl_red = Gtk.Label(label="red neuronal 10·5·4")
        self.lbl_red.get_style_context().add_class("stat")
        self.lbl_red.set_halign(Gtk.Align.START)
        tarjeta.pack_start(self.lbl_red, False, False, 0)
        self.dibujo_red = Gtk.DrawingArea()
        self.dibujo_red.set_size_request(-1, 88)
        self.dibujo_red.set_hexpand(True)
        self.dibujo_red.connect("draw", self._dibujar_red)
        tarjeta.pack_start(self.dibujo_red, False, False, 0)

        # Rejilla de métricas: etiqueta · barra · valor (igual que CPU/GPU/HDD/RAM)
        grid = Gtk.Grid(column_spacing=8, row_spacing=4)
        tarjeta.pack_start(grid, False, False, 0)

        self.barras = {}
        self.valores = {}
        filas = [("Células", "celulas"), ("Coherencia", "coherencia"),
                 ("Energía", "energia"), ("Fitness", "fitness")]
        for i, (texto, clave) in enumerate(filas):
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
            self.barras[clave] = barra
            self.valores[clave] = valor

        # Filas sin barra (como "Temp" en el widget de al lado)
        fila = len(filas)
        for texto, attr in (("Órdenes", "lbl_ordenes"), ("Gen", "lbl_gen"),
                            ("Amenazas", "lbl_amenazas"),
                            ("Post-cuántico", "lbl_pqc"),
                            ("Auto-mejora", "lbl_mejora")):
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

        # ── Glándula pineal virtual (melatonina, luz, fase, calibración) ──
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

        sep2 = Gtk.Box()
        sep2.get_style_context().add_class("sep")
        tarjeta.pack_start(sep2, False, False, 4)

        # Autodiscurso mental delirante, largo y legible (10 líneas fijas)
        self.lbl_mente_cap = Gtk.Label(label="discurso mental")
        self.lbl_mente_cap.get_style_context().add_class("cap")
        self.lbl_mente_cap.set_halign(Gtk.Align.START)
        tarjeta.pack_start(self.lbl_mente_cap, False, False, 0)

        self.lbl_mente = Gtk.Label(label="…")
        self.lbl_mente.get_style_context().add_class("mente")
        self.lbl_mente.set_halign(Gtk.Align.START)
        self.lbl_mente.set_valign(Gtk.Align.START)
        self.lbl_mente.set_line_wrap(True)
        self.lbl_mente.set_line_wrap_mode(Pango.WrapMode.WORD_CHAR)
        self.lbl_mente.set_max_width_chars(23)
        self.lbl_mente.set_lines(10)
        self.lbl_mente.set_ellipsize(Pango.EllipsizeMode.END)
        self.lbl_mente.set_size_request(-1, 170)
        tarjeta.pack_start(self.lbl_mente, False, False, 0)

        # Resumen compacto: tendencia + última orden (una sola línea)
        self.lbl_resumen = Gtk.Label(label="tendencia: -- · última: --")
        self.lbl_resumen.get_style_context().add_class("stat")
        self.lbl_resumen.set_halign(Gtk.Align.START)
        self.lbl_resumen.set_max_width_chars(26)
        self.lbl_resumen.set_ellipsize(Pango.EllipsizeMode.END)
        tarjeta.pack_start(self.lbl_resumen, False, False, 0)

        self.add(tarjeta)
        self.connect("destroy", Gtk.main_quit)
        self.connect("map-event", lambda *_: GLib.idle_add(self._subir))
        self.show_all()

        self._posicionar()
        GLib.timeout_add(1000, self._tick)
        GLib.timeout_add(1000, self._posicionar)
        GLib.timeout_add_seconds(4, self._mantener_visible)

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

        # posiciones de las capas
        x_e, x_h, x_s = 6.0, w / 2.0, w - 6.0
        def _yes(n):
            if n <= 1:
                return [h / 2.0]
            top, bot = 5.0, h - 5.0
            return [top + i * (bot - top) / (n - 1) for i in range(n)]
        y_e, y_h, y_s = _yes(n_e), _yes(n_h), _yes(n_s)

        # aristas entrada -> oculta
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
        # aristas oculta -> salida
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

        # nodos: brillo según activación
        def _nodos(x, ys, acts, radio):
            for i, y in enumerate(ys):
                a = float(acts[i]) if i < len(acts) else 0.0
                a = max(0.0, min(1.0, a))
                # de gris oscuro (apagado) a azul-violeta/brillante (activo)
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
            self.move(gm.x + gm.width - w - 36, gm.y + 28 + 132 + GAP)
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
        ords = est.get("ordenes", {}) or {}
        ag = est.get("agente", {}) or {}

        # Nivel grande
        if fresco:
            self.lbl_nivel.set_text(f"{float(con.get('nivel', 0) or 0):.2f}")
        else:
            self.lbl_nivel.set_text("--")

        # Estado (en vivo / sin señal), como la línea de fecha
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

        def _num(x, dec=2):
            try:
                return f"{float(x):.{dec}f}"
            except Exception:
                return "--"

        celulas = int(org.get("celulas", 0) or 0) if fresco else 0
        datos = {
            "celulas": (min(1.0, celulas / 200.0), str(celulas) if fresco else "--"),
            "coherencia": (max(0.0, min(1.0, float(org.get("coherencia", 0) or 0))),
                           _num(org.get("coherencia", 0)) if fresco else "--"),
            "energia": (max(0.0, min(1.0, float(org.get("energia_media", 0) or 0))),
                        _num(org.get("energia_media", 0)) if fresco else "--"),
            "fitness": (max(0.0, min(1.0, float(org.get("fitness", 0) or 0))),
                        _num(org.get("fitness", 0)) if fresco else "--"),
        }
        for clave, (frac, txt) in datos.items():
            self.barras[clave].set_fraction(frac if fresco else 0.0)
            self.valores[clave].set_text(txt)

        self.lbl_ordenes.set_text(str(int(ords.get("total", 0) or 0)) if fresco else "--")
        self.lbl_gen.set_text(str(int(org.get("generacion_max", 0) or 0)) if fresco else "--")

        # Antimalware: número de amenazas (rojo si hay alguna)
        seg = est.get("seguridad") or {}
        amenazas = int(seg.get("amenazas", 0) or 0) if fresco else 0
        ctx_a = self.lbl_amenazas.get_style_context()
        self.lbl_amenazas.set_text(str(amenazas) if fresco else "--")
        if fresco and amenazas > 0:
            ctx_a.add_class("alerta")
        else:
            ctx_a.remove_class("alerta")

        # Reglas post-cuánticas CPU+GPU: perfil medido (máx / eq / eco)
        pqc = est.get("postcuantico") or {}
        perfil = pqc.get("perfil") if fresco else None
        abrev = {"maximo": "máx", "equilibrio": "eq", "ahorro": "eco"}.get(perfil, "--")
        self.lbl_pqc.set_text(abrev)

        # Autoconstrucción: plugins/mejoras generadas por el agente
        apr = est.get("aprendizaje") or {}
        mejoras = int(apr.get("mejoras_generadas", 0) or 0)
        self.lbl_mejora.set_text(str(mejoras) if fresco else "--")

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

        # Tendencia y última orden
        tend = con.get("tendencias", {}) or {}
        nombres = {
            "optimizar_energia": "energía",
            "aumentar_conexiones": "conexiones",
            "fomentar_supervivencia": "supervivencia",
        }
        activas = [nombres.get(k, k) for k, v in tend.items() if v]
        if fresco:
            ultimas = ords.get("ultimas") or []
            ultimo = str(ultimas[-1].get("orden", "--")) if ultimas else "--"
            self.lbl_resumen.set_text(
                f"tendencia: {' · '.join(activas) if activas else '--'} · última: {ultimo}")
        else:
            self.lbl_resumen.set_text("tendencia: -- · última: --")
        # Autodiscurso mental (delirante) del agente
        mente = est.get("mente") or {}
        pens = (mente.get("pensamiento_actual") or {}).get("texto")
        self.lbl_mente.set_text(pens if (fresco and pens) else "…")
        try:
            self.dibujo_red.queue_draw()
        except Exception:
            pass
        return True


if __name__ == "__main__":
    WidgetOrganismo()
    Gtk.main()
