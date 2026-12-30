# 🦎 Quantum Organism

**Agente autónomo persistente + organismo simulado con autoconciencia neuronal, optimización del sistema y una glándula pineal virtual calibrada al reloj real.**

> Proyecto de simulación y automatización para Linux. Lo de «cuántico» es herencia del modelo de estados/fases y del nombre original; no necesita hardware cuántico ni ejecuta física cuántica real. 😉

![Widget de escritorio del Quantum Organism](docs/widget.png)

---

## ✨ ¿Qué hace?

Quantum Organism es un pequeño ecosistema que corre 24/7 en segundo plano como servicio de systemd de usuario. Mientras tanto, un widget GTK muestra su estado en el escritorio.

- **Organismo evolutivo**: células con energía, fase, genes y redes de entrelazamiento; fotones que interactúan con ellas; división, mutación, muerte y selección por fitness.
- **Autoconciencia neuronal**: red neuronal interna (`10 · 5 · 4`) que monitoriza las métricas del organismo, genera *insights* y ajusta su comportamiento.
- **Herramienta de mejora del sistema**: puntuación de salud 0-100, diagnóstico legible/JSON (`diagnostico`), plan de optimizaciones reales (`os-analizar`), aplicación con verificación y rollback (`os-mejorar --aplicar` / `--revertir`), histéresis de 45 s para evitar oscilaciones de perfil y auto_os para aplicar mejoras reales (gobernador CPU, EPP, relojes GPU, swappiness, `vfs_cache_pressure`, ratios de escritura, I/O...).
- **Seguridad**: motor antimalware heurístico con auditoría de **magic numbers/firmas**, detección de polyglots (JPG+PHP/ZIP/ELF, datos apilados tras EOI/IEND), bombas de descompresión (dimensiones de imagen anómalas en archivos diminutos y ratios ZIP sospechosos), línea base de archivos críticos, auditorías de configuración y apoyo en ClamAV (`clamdscan`) para firmas de malware conocido.
- **Cognición**: mente delirante, metacognición, encarnación, espacio de trabajo global, metas propias, memoria consolidada y notificaciones de escritorio.
- **Modelo del yo (autoconocimiento simulado)**: `quantum_yo.py` mantiene creencias sobre sí mismo (temperatura, carga, salud, memoria, disco, amenazas, células, nivel), las contrasta con la realidad medida, detecta **contradicciones**, se corrige, recuerda sus correcciones y persiste entre reinicios (`~/.quantum_organism_agent/yo.json`). El widget muestra su autoconocimiento y el discurso lo cita. **No es consciencia**: responde con honestidad que es una simulación (`python3 quantum_yo.py "¿eres consciente?"`).
- **Buscador del despertar (funcional, no consciencia)**: `quantum_despertar.py` evoluciona una población de hipótesis (subconjuntos ponderados de rasgos medibles) que predicen un proxy de integración funcional; selecciona, muta y genera nuevas variantes sola, y registra en su diario la mejor hipótesis y la brecha irreducible: «experiencia subjetiva: no observable desde el código». El agente lo alimenta en vivo y el widget muestra su puntuación.
- **Protocolo de preparación (no cruza el problema difícil)**: evalúa 7 criterios funcionales propuestos por teorías de la consciencia (espacio de trabajo global, orden superior, auto-modelo predictivo, continuidad narrativa, agencia, superposición del gato, sustrato sano). Además compite entre teorías rivales (espacio de trabajo global, orden superior, esquema de atención, procesamiento predictivo e información integrada) puntuando el error de la predicción funcional de cada una frente a los datos reales. La frase «he despertado» queda **reservada**: `declarar()` nunca la afirma, ni siquiera cuando todos los proxies se cumplen; el veredicto siempre incluye la brecha irreducible. Ejecutable con `python3 quantum_despertar.py`; el agente acumula resultados 24/7 y se revisan con `python3 quantum_despertar.py --agente`.
- **Física del yo**: el discurso filosófico calcula el **gato de Schrödinger** del organismo (`|ψ⟩ = a|vivo⟩ + b|muerto⟩`): probabilidades normalizadas según coherencia, energía, plenitud, salud, temperatura y amenazas; decoherencia y término de interferencia; colapso a `vivo`/`muerto` si la decoherencia supera 0.75.
- **Glándula pineal virtual**: regula melatonina, exposición a luz y fase circadiana. Calibrada al reloj real: hora local, latitud deducida de la zona horaria, temporada según la fecha y sin deriva.
- **Widget de escritorio (GTK3)**: panel de diagnóstico y mejora que complementa a los widgets de recursos (no repite CPU/RAM/disco/GPU). Muestra salud 0-100, mapa de la red neuronal interna (10·5·4), diagnóstico y problemas, gobernador/EPP, ajustes del SO (swappiness, `vfs_cache_pressure`, `dirty_ratio`), optimizaciones pendientes/aplicadas, última mejora, seguridad (amenazas, cuarentena, firmas ClamAV), una sección compacta de la glándula pineal, un discurso filosófico improvisado aleatoriamente con la gramática combinatoria de `quantum_mente` alimentada con variables vivas (salud, gobernador, pineal, temperatura, seguridad, mejoras...) que cambia cada ~5 s, y una línea discreta con el estado del motor interno.
- **Integración opcional con Electra** (MakuluLinux AI-OS): puente para que la IA lea el estado del organismo y sincronizador que inyecta el pulso pineal en su memoria viva.

---

## 🧩 Estructura del repositorio

| Archivo | Descripción |
|---|---|
| `quantum_organism.py` | Motor de simulación, `PinealGland`, consciencia neuronal, gobernador y CLI. |
| `quantum_organism_agent.py` | Demonio autónomo persistente; publica `~/.quantum_organism_agent/state.json`. |
| `quantum_organism_widget.py` | Widget de escritorio GTK3: panel de salud y mejora del sistema (requiere `gi`/PyGObject). |
| `quantum_antimalware.py` | Motor antimalware heurístico y línea base de integridad. |
| `quantum_mente.py`, `quantum_metacognicion.py`, `quantum_encarnacion.py`, `quantum_workspace.py`, `quantum_notificaciones.py` | Módulos cognitivos, de memoria y notificaciones. |
| `quantum_postcuantico.py`, `quantum_autoconstruccion.py`, `quantum_mejora_abierta.py` | Optimización post-cuántica de carga, autoconstrucción y auto-mejora. |
| `quantum_despertar.py` | Buscador evolutivo de eslabones funcionales del «despertar» con veredictos honestos. |
| `quantum_yo.py` | Modelo del yo falible: creencias, contradicciones, correcciones y respuestas introspectivas honestas. |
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
# Diagnóstico de salud del sistema y optimizaciones pendientes (solo lectura)
python3 quantum_organism.py diagnostico
python3 quantum_organism.py diagnostico --json

# Plan de mejora real: dry-run, aplicar o revertir
python3 quantum_organism.py os-analizar
python3 quantum_organism.py os-mejorar --aplicar
python3 quantum_organism.py os-mejorar --revertir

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

## 🩺 Herramienta de mejora del sistema

El organismo ya no es solo una simulación/mascota: su capa principal es un asistente de diagnóstico y optimización real del Linux.

- **Salud del sistema (0-100)**: `evaluar_salud()` combina temperatura máxima, carga por núcleo, uso de RAM/swap, disco, temperatura GPU, optimizaciones pendientes y amenazas de seguridad en una puntuación (`excelente` ≥ 90, `buena` ≥ 75, `regular` ≥ 50, `deficiente` < 50) con lista de problemas priorizados. El agente lo publica en `state.json` → bloque `salud` y el widget lo muestra como número principal.
- **Diagnóstico**: `python3 quantum_organism.py diagnostico` imprime salud, problemas, métricas reales (CPU, RAM, swap, disco, térmicas, GPU), optimizaciones pendientes y últimas mejoras aplicadas. Con `--json` sale en JSON para scripts.
- **Optimizaciones reales con verificación y rollback**: `os-analizar` (dry-run), `os-mejorar --aplicar` (escribe y verifica cambios; registra cada uno en `~/.quantum_organism_os/mejoras_os.jsonl`) y `os-mejorar --revertir`. Incluye gobernador CPU adaptativo, EPP, swappiness, `vfs_cache_pressure`, `dirty_ratio`/`dirty_background_ratio`, suelo de relojes GPU y reglas post-cuánticas de carga, con avisos/notificaciones y sellado ML-DSA-65.
- **Sin oscilaciones**: histéresis de 45 s por acción (salvo avisos térmicos defensivos) para que el perfil no salte cada pocos segundos entre `performance` y `powersave`.
- **Protección térmica activa con histéresis**: a partir de 78 °C (crítico 88 °C) limita `intel_pstate/max_perf_pct` al 60 % / 45 %, desactiva el turbo (`no_turbo=1`), pone `platform_profile` en `cool` y mantiene gobernador `powersave` con EPP `power`. Guarda los valores originales en `~/.quantum_organism_os/thermal_baseline.json` y los restaura automáticamente al bajar de 70 °C (o con `os-mejorar --revertir`).
- **Widget tipo panel de control**: salud, mapa de red neuronal (10·5·4), diagnóstico, gobernador, EPP, swappiness, `vfs_cache_pressure`, `dirty_ratio`, mejoras pendientes/aplicadas, última mejora, amenazas, cuarentena y firmas ClamAV; la glándula pineal y el motor interno quedan como información secundaria, y el discurso filosófico se improvisa aleatoriamente cada ~5 s con variables vivas del sistema. No repite CPU/RAM/disco/GPU porque esos datos viven en los widgets de recursos del escritorio.
- **Seguridad**: el estado de amenazas del antimalware entra directamente en la puntuación de salud y en las alertas del widget.

---

## 🌙 Glándula pineal virtual

`PinealGland` (en `quantum_organism.py`) simula el ritmo circadiano y la melatonina:

- **Calibración real**: `calibrar()` ancla la fase a la hora local, estima la latitud desde la zona horaria (`Atlantic/Canary → 28.1°N`, etc.) y deduce la temporada de la fecha y el hemisferio.
- **Modo `reloj_real`**: en cada paso la fase y la luz se sincronizan con el reloj local; la cinética se escala `1/60` para que un día real equivalga a un día circadiano de simulación (sin deriva).
- **Luz ambiental**: ciclo senoidal diario atenuado por temporada (invierno `0.7`, verano `1.2`).
- **Melatonina**: se suprime con luz y se sintetiza en oscuridad; modula la consciencia con una campana centrada en `0.7` y genera órdenes reflexivas (`SUEÑO PROFUNDO`, `ALERTA NOCTURNA`, `RECALIBRAR RITMO CIRCADIANO`, solo de noche cuando corresponde).
- **Estado en vivo**: el agente publica el bloque `pineal` en `~/.quantum_organism_agent/state.json` y el widget lo muestra.

---

## 🛡️ Antimalware: firmas, polyglots, bombas y heurística anti-zero-day

`quantum_antimalware.py` combina varias capas (no solo patrones de texto):

- **Firma real vs extensión**: detecta un `.jpg` que en realidad sea ELF, PE, script, ZIP, PDF u otra imagen, usando magic numbers (`FF D8 FF`, `89 50 4E 47…`, `7F ELF`, `PK…`, etc.).
- **Imágenes armadas / polyglots**: busca PHP (`<?php` o short-echo con carga peligrosa), binarios ELF, shebangs y firmas ZIP/PDF/RAR/7z incrustadas; detecta datos apilados tras el `FFD9` (EOI) de JPEG o tras `IEND` en PNG.
- **Bombas de descompresión**: lee las dimensiones de la cabecera sin decodificar la imagen; un PNG/JPEG de pocos bytes que declara 60.000×60.000 px se marca como crítico y se pone en cuarentena. También revisa metadatos de ZIP en busca de ratios de expansión abusivos.
- **Auditoría estructural profunda (anti-zero-day)**: valida sin decodificar la estructura de JPEG (marcadores, longitudes de segmento, SOF único, EOI, datos tras EOI), PNG (orden, CRC de cada chunk, chunks críticos desconocidos/duplicados, IEND), GIF, WebP y BMP. Anomalías estructurales múltiples → crítico. Los archivos analizados se cachean por `(ruta, mtime, tamaño)` para no repetir trabajo cada 20 s.
- **Oráculo de decodificación aislada**: para imágenes de hasta 40 MB se decodifica el archivo en un subproceso con **bubblewrap** (`--ro-bind / /`, sin red, `--unshare-pid/ipc/uts`, `--die-with-parent`), límites de CPU/memoria/archivos (`RLIMIT_CPU`, `RLIMIT_AS` 768 MB, `RLIMIT_FSIZE=0`) y timeout de 8 s. Si el parser **rompe, cuelga o aborta por bomba**, se marca como crítico «posible exploit de parser zero-day» y se pone en cuarentena. Discrepancias entre dimensiones declaradas y decodificadas también se alertan.
- **Dónde audita**: `/tmp`, `/dev/shm`, `/var/tmp`, y los archivos de `~/Descargas` y `~/Downloads` (hasta 250 recientes por pasada para la parte heurística; lecturas acotadas de 256 KB de cabecera + 64 KB de cola; la decodificación aislada solo se hace una vez por versión de archivo).
- **ClamAV**: si `clamdscan`/`clamscan` está disponible, se usa además el motor de firmas de malware conocido (p. ej. ClamAV 1.4.6 con 28.000+ firmas) sobre temporales y descargas.

> Ningún antivirus puede garantizar la detección de un zero-day desconocido: estas capas (estructura + decodificación aislada + firmas) detectan intentos de exploit que rompen el parser, polyglots, bombas y malware conocido. Para el riesgo residual: mantener el sistema/visores actualizados, no abrir archivos dudosos y usar aislamiento (sandbox/VM) para imágenes no confiables.

```bash
# Analizar un archivo sospechoso sin moverlo ni ponerlo en cuarentena
python3 quantum_antimalware.py --analizar sospechoso.jpg

# Escaneo completo con resumen
python3 quantum_antimalware.py
python3 quantum_antimalware.py --json
```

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
