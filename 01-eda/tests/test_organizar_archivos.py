import shutil

import pytest

from hojas import guardar, hoja_antigua, hoja_nueva
from src.organizar import organizar

def _carpetas(tmp_path):
    entrada = tmp_path / "entrada"
    destino = tmp_path / "destino"
    entrada.mkdir()
    destino.mkdir()
    return entrada, destino


def test_organizar_renombra_por_fecha_interna(tmp_path):
    entrada, destino = _carpetas(tmp_path)
    hoja_antigua(entrada / "articles-123_recurso_1.xlsx", mes="OCTUBRE", anio=2015)
    registro = organizar(str(entrada), str(destino))
    assert(destino / "mora_2015-10.xlsx").exists()
    assert list(entrada.iterdir()) == []
    assert registro.loc[0, "periodo"] == "2015-10"
    assert registro.loc[0, "formato"] == "antiguo"
    assert registro.loc[0, "estado"] == "movido"


def test_organizar_rechaza_archivos_distintos_del_mismo_mes(tmp_path):
    entrada, destino = _carpetas(tmp_path)
    hoja_antigua(entrada / "a.xlsx", mes="OCTUBRE", anio=2015)
    hoja_nueva(entrada / "b.xlsx", mes="OCTUBRE", anio=2015)
    with pytest.raises(ValueError):
        organizar(str(entrada), str(destino))
    assert sorted(p.name for p in entrada.iterdir()) == ["a.xlsx", "b.xlsx"]
    assert list(destino.iterdir()) == []


def test_organizar_aparta_copias_identicas(tmp_path):
    entrada, destino = _carpetas(tmp_path)
    original = hoja_antigua(entrada / "a.xlsx", mes="OCTUBRE", anio=2015)
    shutil.copy(original, entrada / "a (1).xlsx")
    registro = organizar(str(entrada), str(destino))
    assert (destino / "mora_2015-10.xlsx").exists()
    assert len(list((destino / "_duplicados").iterdir())) == 1
    assert list(entrada.iterdir()) == []
    assert sorted(registro["estado"]) == ["copia_identica", "movido"]


def test_organizar_es_repetible_entre_ejecuciones(tmp_path):
    entrada, destino = _carpetas(tmp_path)
    original = hoja_antigua(entrada / "a.xlsx", mes="OCTUBRE", anio=2015)
    respaldo = tmp_path / "respaldo.xlsx"
    shutil.copy(original, respaldo)
    organizar(str(entrada), str(destino))
    shutil.copy(respaldo, entrada / "a.xlsx")
    registro = organizar(str(entrada), str(destino))

    assert list(registro["estado"]) == ["copia_identica"]
    assert len(list(destino.glob("mora_*.xlsx"))) == 1


def test_organizar_ignora_archivos_que_no_son_excel(tmp_path):
    entrada, destino = _carpetas(tmp_path)
    (entrada / "notas.txt").write_text("hola")
    registro = organizar(str(entrada), str(destino))
    assert len(registro) == 0
    assert (entrada / "notas.txt").exists()


def test_organizar_no_mueve_nada_si_hay_formato_desconocido(tmp_path):
    entrada, destino = _carpetas(tmp_path)
    hoja_antigua(entrada / "bueno.xlsx", mes="OCTUBRE", anio=2015)
    guardar({(5, 0): "Otra cosa"}, 9, entrada / "raro.xlsx")
    with pytest.raises(ValueError):
        organizar(str(entrada), str(destino))
    assert sorted(p.name for p in entrada.iterdir()) == ["bueno.xlsx", "raro.xlsx"]
    assert list(destino.iterdir()) == []
