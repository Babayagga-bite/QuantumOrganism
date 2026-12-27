# 🦎 Quantum Organism

**Agente autónomo persistente + organismo simulado con autoconciencia neuronal, optimización del sistema y una glándula pineal virtual calibrada al reloj real.**

> Proyecto de simulación y automatización para Linux. Lo de «cuántico» es herencia del modelo de estados/fases y del nombre original; no necesita hardware cuántico ni ejecuta física cuántica real. 😉

![Widget de escritorio del Quantum Organism](docs/widget.png)

---

## ✨ ¿Qué hace?

Quantum Organism es un pequeño ecosistema que corre 24/7 en segundo plano como servicio de systemd de usuario. Mientras tanto, un widget GTK muestra su estado en el escritorio.

- **Organismo evolutivo**: células con energía, fase, genes y redes de entrelazamiento; fotones que interactúan con ellas; división, mutación, muerte y selección por fitness.
- **Autoconciencia neuronal**: red neuronal interna (`10 · 5 · 4`) que monitoriza las métricas del organismo, genera *insights* y ajusta su comportamiento.
- **Gobernador y auto-mejora**: emite órdenes reflexivas y, con `auto_os=True`, aplica mejoras reales del sistema (gobernador CPU, EPP, relojes GPU, parámetros del SO) según la carga.
- **Seguridad**: motor antimalware heurístico con línea base de archivos críticos y auditorías de configuración.
- **Cognición**: mente delirante, metacognición, encarnación, espacio de trabajo global, metas propias, memoria consolidada y notificaciones de escritorio.
- **Glándula pineal virtual**: regula melatonina, exposición a luz y fase circadiana. Calibrada al reloj real: hora local, latitud deducida de la zona horaria, temporada según la fecha y sin deriva.
- **Widget de escritorio (GTK3)**: tarjeta tipo macOS con nivel de consciencia, red neuronal, métricas, amenazas, discurso mental y sección de la glándula pineal (melatonina, luz, fase, temporada, latitud y calibración).
- **Integración opcional con Electra** (MakuluLinux AI-OS): puente para que la IA lea el estado del organismo y sincronizador que inyecta el pulso pineal en su memoria viva.

---

## 🧩 Estructura del repositorio

| Archivo | Descripción |
|---|---|
| `quantum_organism.py` | Motor de simulación, `PinealGland`, consciencia neuronal, gobernador y CLI. |
| `quantum_organism_agent.py` | Demonio autónomo persistente; publica `~/.quantum_organism_agent/state.json`. |
| `quantum_organism_widget.py` | Widget de escritorio GTK3 (requiere `gi`, `cairo`). |
| `quantum_antimalware.py` | Motor antimalware heurístico y línea base de integridad. |
| `quantum_mente.py`, `quantum_metacognicion.py`, `quantum_encarnacion.py`, `quantum_workspace.py`, `quantum_notificaciones.py` | Módulos cognitivos, de memoria y notificaciones. |
| `quantum_postcuantico.py`, `quantum_autoconstruccion.py`, `quantum_mejora_abierta.py` | Optimización post-cuántica de carga, autoconstrucción y auto-mejora. |
| `electra_pineal_sync.py` | (Opcional, integración Electra) inyecta el pulso pineal en `~/.electra_memory.md`. |
| `integrations/electra/` | Puente `quantum_organism_bridge.py` y skill `SKILL.md` para Electra. |
| `systemd/` | Unidades de usuario de systemd de ejemplo. |
| `tests/` | Pruebas con `pytest`. |
| `docs/` | Captura del widget y README histórico de 2024. |

---

## 🚀 Instalación

Requisitos: Linux, Python 3.10+ (probado con Python 3.13). El núcleo usa solo la biblioteca estándar.

```bash
git clone https://github.com/Babayagga-bite/QuantumOrganism.git
cd QuantumOrganism
```

Para el widget de escritorio (Cinnamon / GTK3):

```bash
# Debian/Ubuntu/Makulu
sudo apt install python3-gi python3-gi-cairo gir1.2-gtk-3.0 python3-cairo
```

Para ejecutar los tests:

```bash
python3 -m pytest tests/test_quantum_organism.py -q
# Si tu entorno tiene plugins de pytest incompatibles:
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -m pytest tests/test_quantum_organism.py -q
```

---

## ⚡ Uso rápido

```bash
# Simulación de demostración (sin ventana)
python3 quantum_organism.py demo

# Estado de la glándula pineal calibrada al reloj real
python3 quantum_organism.py pineal
python3 quantum_organism.py pineal --json

# Simulación pineal con hora fija (modo determinista)
python3 quantum_organism.py pineal --hora 23.5 --latitud 28.1 --temporada solsticio_invierno

# Agente autónomo (primer plano; guarda estado en ~/.quantum_organism_agent/)
python3 quantum_organism_agent.py
python3 quantum_organism_agent.py --estado
python3 quantum_organism_agent.py --no-auto-os   # no toca parámetros del SO

# Widget de escritorio
python3 quantum_organism_widget.py
```

> ⚠️ Con `auto_os=True` (por defecto en el agente) el organismo puede aplicar cambios reales de rendimiento/energía en tu sistema (gobernador CPU, EPP, relojes GPU...). Si solo quieres observar, usa `--no-auto-os`.

### Instalar como servicio de usuario (24/7)

Copia las unidades y ajusta las rutas a tu clon (por defecto `~/QuantumOrganism`):

```bash
mkdir -p ~/.config/systemd/user
cp systemd/quantum-organism-agent.service ~/.config/systemd/user/
cp systemd/electra-pineal-sync.service ~/.config/systemd/user/   # opcional, solo integración Electra

systemctl --user daemon-reload
systemctl --user enable --now quantum-organism-agent.service
systemctl --user status quantum-organism-agent.service --no-pager
journalctl --user -u quantum-organism-agent.service -n 30 --no-pager
```

Las unidades usan `%h`, el home del usuario. Si clonas en otra ruta, edita `WorkingDirectory` y `ExecStart`. Para que los servicios de usuario sigan activos sin sesión gráfica: `loginctl enable-linger $USER`.

---

## 🌙 Glándula pineal virtual

`PinealGland` (en `quantum_organism.py`) simula el ritmo circadiano y la melatonina:

- **Calibración real**: `calibrar()` ancla la fase a la hora local, estima la latitud desde la zona horaria (`Atlantic/Canary → 28.1°N`, etc.) y deduce la temporada de la fecha y el hemisferio.
- **Modo `reloj_real`**: en cada paso la fase y la luz se sincronizan con el reloj local; la cinética se escala `1/60` para que un día real equivalga a un día circadiano de simulación (sin deriva).
- **Luz ambiental**: ciclo senoidal diario atenuado por temporada (invierno `0.7`, verano `1.2`).
- **Melatonina**: se suprime con luz y se sintetiza en oscuridad; modula la consciencia con una campana centrada en `0.7` y genera órdenes reflexivas (`SUEÑO PROFUNDO`, `ALERTA NOCTURNA`, `RECALIBRAR RITMO CIRCADIANO`, solo de noche cuando corresponde).
- **Estado en vivo**: el agente publica el bloque `pineal` en `~/.quantum_organism_agent/state.json` y el widget lo muestra.

---

## 🔌 Integración con Electra (opcional)

Si usas Electra / MakuluLinux AI-OS:

```bash
mkdir -p ~/.electra/skills/quantum-organism-integration
cp integrations/electra/quantum_organism_bridge.py integrations/electra/SKILL.md \
   ~/.electra/skills/quantum-organism-integration/
python3 ~/.electra/skills/quantum-organism-integration/quantum_organism_bridge.py --resumen
```

- `electra_pineal_sync.py` actualiza cada 20 s un bloque «Pulso en vivo» en `~/.electra_memory.md` (la memoria que Electra lee en cada turno) y reinyecta el proyecto en `~/.electra/core_memory.json` si la app lo sobrescribe.
- El puente ofrece `--estado`, `--resumen`, `--pineal`, `--afectar-personalidad` y `--notificar`.

Sin Electra el resto del proyecto funciona igual; solo esas dos piezas son específicas de esa integración.

---

## 🧪 Tests

Incluye pruebas para el motor, la determinismo de la demo, la glándula pineal (síntesis, supresión, calibración real, campana de consciencia, escala cinética, órdenes) y las métricas expuestas por el organismo.

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -m pytest tests/test_quantum_organism.py -q
```

---

## 📄 Licencia

MIT — ver [`LICENSE`](LICENSE). El README original de 2024 (script primigenio de `QuantumOrganism`) se conserva en [`docs/legacy-2024.md`](docs/legacy-2024.md).
