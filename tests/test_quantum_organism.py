import math
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from quantum_organism import (
    NIVELES, TWO_PI, ConfigOrganismo, PinealGland, QuantumOrganism,
    detectar_temporada, modo_demo,
)


def test_organismo_arranca_y_crece():
    org = QuantumOrganism(ConfigOrganismo(semilla=7, n_inicial=10))
    for _ in range(120):
        org.paso(0.05)
    m = org.metricas()
    assert m["celulas"] >= 10
    assert m["divisiones"] >= 0
    assert m["generacion_max"] >= 0
    assert m["coherencia"] >= 0.0


def test_medir_colapsa_fase_a_niveles_discretos():
    org = QuantumOrganism(ConfigOrganismo(semilla=3, n_inicial=6))
    cx, cy = org.centro_masa()
    n = org.medir(cx, cy, radio=10 ** 6)
    assert n == len(org.celulas)
    paso = TWO_PI / NIVELES
    for k in org.celulas:
        assert k.colapsada
        assert abs(k.fase / paso - round(k.fase / paso)) < 1e-9
        assert 0 <= k.nivel < NIVELES
    assert org.colapsos == 1


def test_pulso_alimenta_y_sincroniza():
    org = QuantumOrganism(ConfigOrganismo(semilla=11, n_inicial=8))
    antes = sum(k.energia for k in org.celulas)
    org.pulso()
    assert sum(k.energia for k in org.celulas) > antes
    assert org.pulsos == 1


def test_coherencia_acotada_y_enredos_validos():
    org = QuantumOrganism(ConfigOrganismo(semilla=5))
    for _ in range(80):
        org.paso(0.05)
    ids = {k.id for k in org.celulas}
    assert 0.0 <= org.coherencia() <= 1.0
    for k in org.celulas:
        assert k.enredos <= ids
        assert k.id not in k.enredos


def test_limite_de_celulas_y_bordes():
    cfg = ConfigOrganismo(semilla=9, max_celulas=25, ancho=600, alto=400)
    org = QuantumOrganism(cfg)
    for _ in range(400):
        org.paso(0.05)
    assert len(org.celulas) <= cfg.max_celulas
    for k in org.celulas:
        assert 0 <= k.x <= cfg.ancho
        assert 0 <= k.y <= cfg.alto


def test_reiniciar_limpia_contadores():
    org = QuantumOrganism(ConfigOrganismo(semilla=1))
    for _ in range(40):
        org.paso(0.05)
    org.pulso()
    org.medir(*org.centro_masa(), radio=10 ** 6)
    org.reiniciar()
    m = org.metricas()
    assert m["divisiones"] == 0 and m["colapsos"] == 0
    assert m["pulsos"] == 0 and m["muertes"] == 0
    assert m["celulas"] == org.cfg.n_inicial


def test_cli_sin_subcomando_no_falla_al_construir_args(monkeypatch):
    import quantum_organism as qo

    visto = {}

    def fake_modo_ver(cfg, auto=False, captura=None, segundos_max=None, govern=False, evolucionar=False):
        visto.update(auto=auto, captura=captura, segundos_max=segundos_max)
        return 0

    monkeypatch.setattr(qo, "modo_ver", fake_modo_ver)
    assert qo.main([]) == 0
    assert visto == {"auto": False, "captura": None, "segundos_max": None}


def test_demo_es_determinista():
    cfg = ConfigOrganismo(semilla=42)
    a = modo_demo(cfg, segundos=3.0)
    b = modo_demo(cfg, segundos=3.0)
    assert a == b


def test_pineal_sintetiza_melatonina_en_oscuridad():
    p = PinealGland(hora_inicial=0.0)
    for _ in range(600):
        p.actualizar(exposicion_luz=0.0, dt=0.05)
    assert p.melatonina > 0.5


def test_pineal_suprime_melatonina_con_luz():
    p = PinealGland(hora_inicial=12.0)
    p.melatonina = 0.8
    for _ in range(200):
        p.actualizar(exposicion_luz=1.0, dt=0.05)
    assert p.melatonina < 0.5


def test_pineal_modula_conciencia_y_genera_ordenes():
    p = PinealGland(hora_inicial=0.0)
    p.melatonina = 0.9
    mod = p.afectar_conciencia(0.8)
    assert 0.0 <= mod <= 1.0
    res = p.generar_orden_reflexivo()
    assert any(o["orden"] == "SUEÑO PROFUNDO" for o in res["ordenes"])


def test_organismo_expone_metricas_pineal():
    org = QuantumOrganism(ConfigOrganismo(semilla=2026, n_inicial=12))
    for _ in range(100):
        org.paso(0.05)
    m = org.metricas()
    assert "pineal" in m
    for clave in ("melatonina", "fase_circadiana", "fase_dia", "exposicion_luz"):
        assert clave in m["pineal"]


def test_pineal_calibracion_con_reloj_real():
    p = PinealGland(hora_inicial=12.0)
    ahora = datetime(2026, 12, 27, 23, 30)
    est = p.calibrar(ahora=ahora, latitud=28.1, reloj_real=True)
    assert p.temporada == "solsticio_invierno"
    assert abs(p.circadian_phase - (23.5 / 24.0) * TWO_PI) < 1e-6
    assert est["fase_dia"] == "noche"
    assert est["light_exposure"] < 0.1
    assert p.melatonina > 0.3  # arranque en caliente nocturno
    assert p.reloj_real is True


def test_detectar_temporada_por_fecha_y_hemisferio():
    assert detectar_temporada(datetime(2026, 1, 10)) == "solsticio_invierno"
    assert detectar_temporada(datetime(2026, 7, 10)) == "solsticio_verano"
    assert detectar_temporada(datetime(2026, 10, 1)) == "equinoccio"
    assert detectar_temporada(datetime(2026, 1, 10), hemisferio_norte=False) == "solsticio_verano"


def test_pineal_campana_conciencia():
    p = PinealGland()
    p.melatonina = 0.7
    optima = p.afectar_conciencia(0.5)
    p.melatonina = 0.0
    baja = p.afectar_conciencia(0.5)
    p.melatonina = 1.0
    alta = p.afectar_conciencia(0.5)
    assert optima > alta > baja
    assert optima <= 1.0


def test_pineal_reloj_real_sincroniza_fase_y_luz():
    p = PinealGland(hora_inicial=12.0, reloj_real=True)
    p.calibrar(latitud=28.1, reloj_real=True)
    p.actualizar(exposicion_luz=1.0, dt=1.0)
    ahora = datetime.now()
    hora = (ahora.hour + ahora.minute / 60.0 + ahora.second / 3600.0) % 24.0
    esperada = (hora % 24.0) / 24.0 * TWO_PI
    diff = abs((p.circadian_phase - esperada + math.pi) % (2 * math.pi) - math.pi)
    assert diff < 0.05
    # la exposición la dicta el reloj real, no el 1.0 que se pasó
    assert p.light_exposure < 0.9


def test_pineal_reloj_real_escala_cinetica():
    p = PinealGland(reloj_real=True)
    p.calibrar(ahora=datetime(2026, 12, 27, 23, 30), latitud=28.1, reloj_real=True)
    p.melatonina = 0.0
    for _ in range(20):
        p.actualizar(dt=1.0, ahora=datetime(2026, 12, 27, 23, 30))
    # 20 s reales equivalen a 1/3 s de simulación: subida suave, no un pico
    assert 0.0 < p.melatonina < 0.1


def test_organismo_calibra_pineal_y_no_alarma_de_dia():
    org = QuantumOrganism(ConfigOrganismo(semilla=7, n_inicial=8))
    res = org.calibrar_pineal(ahora=datetime(2026, 12, 27, 17, 50),
                              latitud=28.1, reloj_real=True)
    assert res["reloj_real"] is True
    assert res["fase_dia"] == "tarde"
    ordenes = org.pineal.generar_orden_reflexivo()["ordenes"]
    assert not any(o["orden"] == "RECALIBRAR RITMO CIRCADIANO" for o in ordenes)
    org.paso(0.05)
    m = org.metricas()
    assert m["pineal"]["reloj_real"] is True
    assert m["pineal"]["temporada"] == "solsticio_invierno"


def test_evaluar_salud_sistema_sano_y_deficiente():
    org = QuantumOrganism(ConfigOrganismo(semilla=7, n_inicial=8))
    sano = {
        "nucleos": 8, "loadavg": (0.5, 0.5, 0.5),
        "mem_uso_pct": 40.0, "mem_disponible_gb": 10.0,
        "swap_usado_gb": 0.0, "disco_uso_pct": 50.0, "disco_libre_gb": 100.0,
        "temperaturas_c": [45.0],
        "gpu": {"disponible": True, "temperatura_c": 50.0},
    }
    sano_res = org.os_optimization.evaluar_salud(sano, [], {})
    assert sano_res["puntuacion"] >= 95
    assert sano_res["nivel"] == "excelente"
    assert sano_res["problemas"] == []

    malo = {
        "nucleos": 8, "loadavg": (20.0, 20.0, 20.0),
        "mem_uso_pct": 95.0, "mem_disponible_gb": 1.0,
        "swap_usado_gb": 4.0, "disco_uso_pct": 96.0, "disco_libre_gb": 2.0,
        "temperaturas_c": [95.0],
        "gpu": {"disponible": True, "temperatura_c": 90.0},
    }
    malo_res = org.os_optimization.evaluar_salud(
        malo, [{"titulo": "A"}, {"titulo": "B"}],
        {"amenazas": 2, "criticas": 1, "altas": 1})
    assert malo_res["puntuacion"] < 40
    assert malo_res["nivel"] == "deficiente"
    assert any(p["severidad"] == "critica" for p in malo_res["problemas"])
    assert malo_res["metricas_clave"]["mejoras_pendientes"] == 2


def test_os_histeresis_inicializada():
    org = QuantumOrganism(ConfigOrganismo(semilla=7, n_inicial=8))
    assert org.os_optimization._histeresis_s > 0
    assert isinstance(org.os_optimization._ultimos_cambios, dict)
