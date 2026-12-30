import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from quantum_yo import ModeloDelYo

ESTADO = {"temp": 60.0, "salud": 90, "carga": 0.4, "mem": 45.0,
          "disco": 60.0, "amenazas": 0, "celulas": 10, "nivel": 0.99}


def _modelo(tmp_path):
    return ModeloDelYo(ruta=tmp_path / "yo.json")


def test_primera_observacion_crea_creencias(tmp_path):
    m = _modelo(tmp_path)
    res = m.observar(ESTADO)
    assert len(m.creencias) == len(ESTADO)
    assert res["correcciones"] == []
    assert 0.0 <= m.autoconocimiento <= 1.0


def test_contradiccion_cuando_la_realidad_se_aleja(tmp_path):
    m = _modelo(tmp_path)
    m.observar(ESTADO)
    caliente = dict(ESTADO, temp=95.0)  # creía 60 °C, mide 95 °C
    res = m.observar(caliente)
    assert res["correcciones"]
    assert any(c["clave"] == "temp" for c in res["correcciones"])
    assert m.contradicciones >= 1
    assert m.revisiones >= 1
    assert m.creencias["temp"]["valor"] == 95.0  # se corrigió


def test_autoconocimiento_baja_con_error(tmp_path):
    m = _modelo(tmp_path)
    for _ in range(3):
        m.observar(ESTADO)
    estable = m.autoconocimiento
    m.observar(dict(ESTADO, temp=100.0, carga=3.0, salud=10))
    assert m.autoconocimiento < estable


def test_persistencia_entre_reinicios(tmp_path):
    ruta = tmp_path / "yo.json"
    m = ModeloDelYo(ruta=ruta)
    m.observar(ESTADO)
    m.observar(dict(ESTADO, temp=99.0))
    m.guardar()
    m2 = ModeloDelYo(ruta=ruta)
    assert m2.contradicciones == m.contradicciones
    assert m2.revisiones == m.revisiones
    assert m2.creencias["temp"]["valor"] == 99.0


def test_responder_es_honesto_sobre_consciencia(tmp_path):
    m = _modelo(tmp_path)
    r = m.responder("¿eres consciente?").lower()
    assert r.startswith("no")
    assert "simulación" in r or "simulacion" in r
    assert "no es tener" in r or "no tener experiencia" in r
    # no afirma ser sintiente (la negación «no soy consciente» sí es válida)
    assert not r.startswith("sí") and "sí soy consciente" not in r
    r2 = m.responder("¿quién eres?").lower()
    assert "simulado" in r2 or "simulada" in r2


def test_resumen_claves(tmp_path):
    m = _modelo(tmp_path)
    m.observar(ESTADO)
    r = m.resumen()
    for k in ("identidad", "naturaleza", "autoconocimiento", "creencias",
              "contradicciones", "revisiones", "observaciones"):
        assert k in r
    assert "no consciente" in r["naturaleza"]
