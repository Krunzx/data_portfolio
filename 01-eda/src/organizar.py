import re

import pandas as pd

MESES = {
    "ENERO": "01",
    "FEBRERO": "02",
    "MARZO": "03",
    "ABRIL": "04",
    "MAYO": "05",
    "JUNIO": "06",
    "JULIO": "07",
    "AGOSTO": "08",
    "SEPTIEMBRE": "09",
    "OCTUBRE": "10",
    "NOVIEMBRE": "11",
    "DICIEMBRE": "12"
}

PATRON_PERIODO = re.compile(r"AL MES DE (\w+) DE (\d{4})")
MARCADOR_NOTA = re.compile(r"\s*\((?:\*|\d+)\)")

COMUNES = {
    "(Cifras en porcentajes de su respectiva cartera)",
    "Comerciales",
    "Consumo",
    "Instituciones",
    "Personas",
    "Total",
    "Vivienda"
}

ANTIGUO = frozenset(
    COMUNES | {
        "(Empresas)",
        "Cartera con morosidad de 90 días o más",
        "Cartera con morosidad de 90 días o más MM$",
        "Colocaciones",
        "Créditos y cuentas por cobrar a clientes"
    }
)

NUEVO = frozenset(
    COMUNES | {
        "Adeudado por bancos",
        "Cartera con morosidad de 90 días o más (%)",
        "Cartera con morosidad de 90 días o más (MM$)",
        "Colocaciones (costo amortizado y valor razonable)",
        "Colocaciones a costo amortizado"
    }
)

def _texto(valor):
    return " ".join(str(valor).split())


def _celdas(ruta, desde, hasta):
    crudo = pd.read_excel(
        ruta, header=None
    )
    for valor in crudo.iloc[desde:hasta].to_numpy().ravel():
        if not pd.isna(valor):
            yield _texto(valor)


def periodo_interno(ruta):
    for texto in _celdas(ruta, 0, 10):
        coincidencia = PATRON_PERIODO.search(texto.upper())
        if coincidencia:
            mes, anio = coincidencia.groups()
            if mes not in MESES:
                raise ValueError(f"Mes desconocido en el título: {mes}")
            return f"{anio}-{MESES[mes]}"

    raise ValueError(f"No se encontró el título con el mes en {ruta}")


def firma(ruta):
    etiquetas = {
        MARCADOR_NOTA.sub("", t) for t in _celdas(ruta, 4, 12)
    }
    etiquetas.discard("")
    return tuple(sorted(etiquetas))


def formato(ruta):
    etiquetas = set(firma(ruta))
    if etiquetas == ANTIGUO:
        return "antiguo"
    if etiquetas == NUEVO:
        return "nuevo"
    
    nuevas = sorted(etiquetas - (ANTIGUO | NUEVO))

    raise ValueError(f"Firma desconocida en {ruta}. Etiquetas nuevas: {nuevas}")