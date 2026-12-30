import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from quantum_mente import (
    MenteDelirante, Improvisador, enriquecer_con_gato, gato_schrodinger,
)

BASE = {"coher": 0.8, "energ": 0.6, "plenitud": 0.6, "salud": 90.0,
        "amenazas": 0, "t": 100.0, "melatonina": 0.2, "temp": 60.0}


def test_gato_probabilidades_normalizadas():
    r = gato_schrodinger(BASE)
    assert abs(r["gato_vivo"] + r["gato_muerto"] - 1.0) < 1e-2
    assert 0.0 <= r["gato_vivo"] <= 1.0
    assert 0.0 <= r["gato_coh"] <= 1.0
    assert 0.0 <= r["gato_decoh"] <= 1.0
    assert r["gato_estado"] in ("vivo", "muerto", "superposición")


def test_gato_calor_y_amenazas_bajan_la_vida():
    frio = gato_schrodinger({**BASE, "temp": 55.0})
    caliente = gato_schrodinger({**BASE, "temp": 95.0})
    assert caliente["gato_vivo"] < frio["gato_vivo"]
    assert caliente["gato_decoh"] > frio["gato_decoh"]
    con_amenazas = gato_schrodinger({**BASE, "amenazas": 5})
    assert con_amenazas["gato_decoh"] > gato_schrodinger(BASE)["gato_decoh"]


def test_gato_critico_colapsa():
    r = gato_schrodinger({"coher": 0.1, "energ": 0.1, "plenitud": 0.0,
                          "salud": 10.0, "amenazas": 5, "temp": 100.0,
                          "t": 1.0, "melatonina": 0.0})
    assert r["gato_estado"] in ("vivo", "muerto")
    assert r["gato_decoh"] > 0.75


def test_enriquecer_con_gato_anade_variables():
    d = enriquecer_con_gato(BASE)
    for k in ("gato_vivo", "gato_muerto", "gato_coh", "gato_decoh",
              "gato_estado", "gato_fase"):
        assert k in d


def test_discurso_incluye_el_gato_entre_variables():
    d = enriquecer_con_gato(BASE)
    imp = Improvisador(random.Random(3))
    textos = [imp.discurso(d, "muerte") for _ in range(30)]
    assert any("gato" in t.lower() or "función de onda" in t.lower()
               for t in textos)


def test_mente_pensar_registra_el_gato():
    m = MenteDelirante(semilla=5)
    p = m.pensar(**BASE)
    assert "gato" in p
    assert m.resumen()["gato"] == p["gato"]
