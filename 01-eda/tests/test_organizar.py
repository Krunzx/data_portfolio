import pytest

from hojas import TITULO, celdas_antigua, guardar, hoja_antigua, hoja_nueva
from src.organizar import firma, formato, periodo_interno

def test_periodo_interno_formato_antiguo(tmp_path):
    ruta = hoja_antigua(tmp_path / "a.xlsx", mes="OCTUBRE", anio=2015)
    assert periodo_interno(ruta) == "2015-10"


def test_periodo_interno_formato_nuevo(tmp_path):
    ruta = hoja_nueva(tmp_path / "n.xlsx", mes ="AGOSTO", anio=2026)
    assert periodo_interno(ruta) == "2026-08"


def test_periodo_interno_sin_titulo_falla(tmp_path):
    ruta = guardar({(5, 0): "Otra cosa"}, 9, tmp_path / "x.xlsx")
    with pytest.raises(ValueError):
        periodo_interno(ruta)


def test_firma_ignora_marcadores_de_nota(tmp_path):
    con_asterisco = firma(hoja_nueva(tmp_path / "1.xlsx", marca="(*)"))
    con_numero = firma(hoja_nueva(tmp_path / "2.xlsx", marca="(2)"))
    sin_marca = firma(hoja_nueva(tmp_path / "3.xlsx", marca=""))
    assert con_asterisco == con_numero == sin_marca


def test_formato_antiguo_y_nuevo(tmp_path):
    assert formato(hoja_antigua(tmp_path / "a.xlsx")) == "antiguo"
    assert formato(hoja_nueva(tmp_path / "n.xlsx")) == "nuevo"


def test_formato_desconocido_falla(tmp_path):
    celdas = {
        (3, 0): TITULO.format(mes="OCTUBRE", anio=2015),
        (5, 0): "Otra cosa",
    }
    ruta = guardar(celdas, 9, tmp_path / "x.xlsx")
    with pytest.raises(ValueError, match="Etiquetas faltantes"):
        formato(ruta)


def test_formato_tolera_filas_desplazadas_y_datos(tmp_path):
    celdas = {(fila - 2, col): t for (fila, col), t in celdas_antigua().items()}
    celdas[(10, 0)] = "Banco Ficticio"
    celdas[(10, 1)] = 0.2937
    celdas[(11, 0)] = "Sistema Bancario"
    celdas[(11, 1)] = 0.31
    ruta = guardar(celdas, 9, tmp_path / "d.xlsx")
    assert periodo_interno(ruta) == "2015-10"
    assert formato(ruta) == "antiguo"


def test_formato_tolera_encabezado_instituciones_vacio(tmp_path):
    ruta = hoja_nueva(tmp_path / "n.xlsx", con_instituciones=False)
    assert formato(ruta) == "nuevo"