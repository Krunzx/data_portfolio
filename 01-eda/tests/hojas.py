import pandas as pd

TITULO = (
    "INDICADORES DE RIESGO DE CRÉDITO CARTERA CON MOROSIDAD 90 DÍAS O MÁS "
    "(INDIVIDUAL) AL MES DE {mes} DE {anio}"
)
PCT = "(Cifras en porcentajes de su respectiva cartera)"

def guardar(celdas, ncols, ruta):
    grid = [[None] * ncols for _ in range(12)]
    for (fila, col), texto in celdas.items():
        grid[fila][col] = texto
    pd.DataFrame(grid).to_excel(ruta, header=False, index=False)

    return str(ruta)

def celdas_antigua(mes="OCTUBRE", anio=2015):
    return {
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
        (10, 6): "Vivienda",
    }


def hoja_antigua(ruta, mes="OCTUBRE", anio=2015):
    return guardar(celdas_antigua(mes, anio), 9, ruta)


def hoja_nueva(ruta, 
    mes="AGOSTO", 
    anio=2026, 
    marca="(*)",
    con_instituciones=True    
):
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
    if not con_instituciones:
        del celdas[(7, 1)]
    return guardar(celdas, 12, ruta)