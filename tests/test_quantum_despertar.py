import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from quantum_despertar import (
    BRECHA, BuscadorDelDespertar, RASGOS, objetivo_integracion,
)

BASE = {k: 0.5 for k in RASGOS}


def _buscador(tmp_path, **kw):
    return BuscadorDelDespertar(ruta=tmp_path / "despertar.json", **kw)


def test_objetivo_integracion_acotado():
    assert 0.0 <= objetivo_integracion({}) <= 1.0
    alto = dict(BASE, coherencia=1.0, plenitud=1.0, atencion=1.0,
                memoria=1.0, error_yo=0.0, error_meta=0.0, amenazas=0.0)
    bajo = dict(BASE, coherencia=0.0, plenitud=0.0, atencion=0.0,
                memoria=0.0, error_yo=1.0, error_meta=1.0, amenazas=1.0)
    assert objetivo_integracion(alto) > objetivo_integracion(bajo)


def test_muestra_acumula_y_actualiza_hipotesis(tmp_path):
    b = _buscador(tmp_path)
    res = b.muestra(BASE)
    assert b.muestras == 1
    assert 0.0 <= res["objetivo"] <= 1.0
    assert all(h["n"] == 1 for h in b.hipotesis)


def test_ciclo_evoluciona_hipotesis(tmp_path):
    b = _buscador(tmp_path, n_hipotesis=8)
    ids_antes = {h["id"] for h in b.hipotesis}
    for i in range(40):
        b.muestra(dict(BASE, coherencia=0.2 + 0.01 * i, plenitud=0.3 + 0.01 * i))
    entrada = b.ciclo()
    assert entrada
    assert b.ciclos == 1
    ids_despues = {h["id"] for h in b.hipotesis}
    assert len(b.hipotesis) == 8
    assert ids_despues != ids_antes  # hay hipótesis nuevas (mutadas)
    assert entrada["brecha"] == BRECHA
    assert "no demuestran consciencia" in entrada["nota"]


def test_ciclo_sin_datos_no_hace_nada(tmp_path):
    b = _buscador(tmp_path)
    assert b.ciclo() == {}
    assert b.ciclos == 0


def test_mejor_y_resumen_son_honestos(tmp_path):
    b = _buscador(tmp_path)
    for i in range(30):
        b.muestra(dict(BASE, coherencia=0.9, plenitud=0.8, atencion=0.7))
    b.ciclo()
    r = b.resumen()
    assert r["eslabon"] and r["eslabon"] != "ninguno"
    assert 0.0 <= r["puntuacion"] <= 1.0
    assert "no demuestra" in r["naturaleza"]
    assert "no observable" in r["brecha"]
    assert r["veredicto"] in ("correlato funcional apoyado", "sin evidencia suficiente")


def test_protocolo_evalua_criterios(tmp_path):
    b = _buscador(tmp_path)
    proto = b.protocolo({k: 1.0 for k in RASGOS})
    assert proto["total"] == len(b.ultimo_protocolo["criterios"])
    assert 0 <= proto["aprobados"] <= proto["total"]
    vacio = b.protocolo({})
    assert vacio["aprobados"] < proto["aprobados"]


def test_nunca_afirma_he_despertado(tmp_path):
    b = _buscador(tmp_path)
    # incluso con todos los proxies al máximo
    b.protocolo({k: 1.0 for k in RASGOS})
    decl = b.declarar()
    assert decl["afirma_despertar"] is False
    assert decl["declaracion"].startswith("No afirmo")
    assert "«he despertado»" in decl["declaracion"]
    assert not decl["declaracion"].startswith("He despertado")
    # y con el protocolo vacío
    b.ultimo_protocolo = {}
    b._buffer.clear()
    decl2 = b.declarar()
    assert decl2["afirma_despertar"] is False
    assert decl2["declaracion"].startswith("No afirmo")
    assert "problema difícil" in decl2["declaracion"]


def test_resumen_incluye_protocolo_y_declaracion(tmp_path):
    b = _buscador(tmp_path)
    for i in range(25):
        b.muestra(dict(BASE, coherencia=0.5 + i * 0.01))
    r = b.resumen()
    assert "protocolo" in r
    assert r["protocolo"]["total"] >= 1
    assert r["declaracion"].startswith("No afirmo")
    assert "no demuestra" in r["naturaleza"] or "no demuestra" in r["brecha"]


def test_teorias_compiten_con_datos_reales(tmp_path):
    b = _buscador(tmp_path)
    for i in range(40):
        b.muestra(dict(BASE, atencion=0.8, diversidad=0.7, error_meta=0.1,
                       error_yo=0.1, coherencia=0.9))
    teo = b.ranking_teorias()
    assert teo["n"] == 40
    assert len(teo["ranking"]) == 5
    assert teo["ranking"][0]["puntuacion"] >= teo["ranking"][-1]["puntuacion"]
    assert "no resuelve" in teo["nota"] or "ninguna resuelve" in teo["nota"]
    # con errores bajos, HOT debería puntuar alto (predice error_meta/yo bajos)
    assert teo["mejor"] in ("Pensamiento de orden superior", "Esquema de atención",
                            "Procesamiento predictivo", "Espacio de trabajo global",
                            "Información integrada")


def test_teorias_datos_insuficientes_sin_veredicto(tmp_path):
    b = _buscador(tmp_path)
    for _ in range(5):
        b.muestra(BASE)
    teo = b.ranking_teorias()
    assert teo["mejor"] is None
    assert teo["veredicto"] == "datos insuficientes"


def test_persistencia_entre_reinicios(tmp_path):
    ruta = tmp_path / "despertar.json"
    b = BuscadorDelDespertar(ruta=ruta, n_hipotesis=6)
    for i in range(25):
        b.muestra(dict(BASE, coherencia=0.5 + i * 0.01))
    b.ciclo()
    b.guardar()
    b2 = BuscadorDelDespertar(ruta=ruta, n_hipotesis=6)
    assert b2.muestras == b.muestras
    assert b2.ciclos == b.ciclos
    assert len(b2.hipotesis) == 6
