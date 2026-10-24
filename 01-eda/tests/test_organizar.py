import pandas as pd
import pytest
from src.organizar import firma, formato, periodo_interno

TITULO = (
    "INDICADORES DE REISGO DE CRÉDITO CARTERA CON MOROSIDAD 90 DÍAS O MÁS"
    "(INDIVIDUAL) AL MES DE {mes} DE {anio}"
)
PCT = "(Cifras en porcentajes de su respectiva cartera)"

def _guardar(celdas, ncols, ruta):
    grid = [[None] * ncols for _ in range(12)]
    for (fila, col), texto in celdas.items():
        grid[fila][col] = texto
    pd.DataFrame(grid).to_excel(ruta, header=False, index=False)

    return str(ruta)

def hoja_antigua(ruta, mes="OCTUBRE", anio=2015):
    celdas = {
        (3, 0): TITULO.format(mes=mes, anio=anio),
        (4, 0): PCT,
        (6, 0): "Instituciones",
        (6, 8): "Cartera con morosidad de 90 días o más MM$",
        (7, 1): "Cartera con morosidad de 90 días o más (1)",
        (8, 2): "Créditos y cuentas por cobrar a clientes",
        (9, 1): "Colocaciones",
        (9, 2): "Total",
        (9, 3): "Comerciales",
        (9, 4): "Personas",
        (10, 3): "(Empresas)",
        (10, 4): "Total",
        (10, 5): "Consumo",
        (10, 6): "Vivienda"
    }

    return _guardar(celdas, 9, ruta)


def hoja_nueva(ruta, mes="AGOSTO", anio=2026, marca="(*)"):
    celdas = {
        (3, 1): TITULO.format(mes=mes, anio=anio),
        (4, 1): PCT,
        (7, 1): f"Instituciones {marca}\n\n\n",
        (7, 2): "Cartera con morosidad de 90 días o más (1) (%)",
        (7, 10): "Cartera con morosidad de 90 días o más (MM$)",
        (8, 2): "Colocaciones (costo amortizado y valor razonable)",
        (8, 3): "Colocaciones a costo amortizado",
        (8, 10): "Colocaciones (costo amortizado y valor razonable)",
        (8, 11): "Colocaciones a costo amortizado",
        (9, 3): "Total",
        (9, 4): "Comerciales",
        (9, 5): "Personas",
        (9, 8): "Adeudado por bancos",
        (10, 5): "Total",
        (10, 6): "Consumo",
        (10, 7): "Vivienda",
    }
    return _guardar(celdas, 12, ruta)


def test_periodo_interno_formato_antiguo(tmp_path):
    ruta = hoja_antigua(tmp_path / "a.xlsx", mes="OCTUBRE", anio=2015)
    assert periodo_interno(ruta) == "2015-10"


def test_periodo_interno_formato_nuevo(tmp_path):
    ruta = hoja_nueva(tmp_path / "n.xlsx", mes ="AGOSTO", anio=2026)
    assert periodo_interno(ruta) == "2026-08"


def test_periodo_interno_sin_titulo_falla(tmp_path):
    ruta = _guardar({(5, 0): "Otra cosa"}, 9, tmp_path / "x.xlsx")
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
    ruta = _guardar({(5, 0): "Otra cosa"}, 9, tmp_path / "x.xlsx")
    with pytest.raises(ValueError):
        formato(ruta)