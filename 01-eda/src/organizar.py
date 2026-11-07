import re
import hashlib
import shutil
from pathlib import Path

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

EXTENSIONES = {".xls", ".xlsx"}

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


def _zona_encabezado(crudo):
    inicio = None
    for i, fila in enumerate(crudo.itertuples(index=False)):
        if inicio is None:
            textos = [_texto(v) for v in fila if isinstance(v, str)]
            if any(PATRON_PERIODO.search(t.upper()) for t in textos):
                inicio = i + 1
        elif any(pd.api.types.is_number(v) and not pd.isna(v) for v in fila):
            return crudo.iloc[inicio:i]
    if inicio is None:
        raise ValueError("No se encontró el título con el mes")
    return crudo.iloc[inicio:]


def firma(ruta):
    zona = _zona_encabezado(pd.read_excel(ruta, header=None))
    etiquetas = {
        MARCADOR_NOTA.sub("", _texto(v))
        for v in zona.to_numpy().ravel()
        if not pd.isna(v)
    }
    etiquetas.discard("")
    etiquetas.discard("Instituciones")
    return tuple(sorted(etiquetas))


def formato(ruta):
    etiquetas = set(firma(ruta))
    if etiquetas == ANTIGUO:
        return "antiguo"
    if etiquetas == NUEVO:
        return "nuevo"
    
    cercano = min((ANTIGUO, NUEVO), key=lambda f: len(etiquetas ^ f))
    
    raise ValueError(
        f"Firma desconocida en {ruta}. "
        f"Etiquetas nuevas: {sorted(etiquetas - cercano)[:8]}. "
        f"Etiquetas faltantes: {sorted(cercano - etiquetas)[:8]}"
    )


def _sha256(ruta):
    return hashlib.sha256(Path(ruta).read_bytes()).hexdigest()


def organizar(entrada, destino):
    entrada, destino = Path(entrada), Path(destino)
    candidatos = sorted(
        p for p in entrada.iterdir()
        if p.is_file() and p.suffix.lower()
        in EXTENSIONES
    )

    # Fase 1: leer y validar todo, sin mover nada.
    fichas = [
        {
            "ruta": ruta,
            "archivo_original": ruta.name,
            "periodo": periodo_interno(str(ruta)),
            "formato": formato(str(ruta)),
            "bytes": ruta.stat().st_size,
            "sha256": _sha256(ruta)
        }
        for ruta in candidatos
    ]
    sha_por_periodo = {
        p.stem.removeprefix("mora_"): _sha256(p)
        for p in destino.glob("mora_*")
        if p.suffix.lower() in EXTENSIONES
    }
    for ficha in fichas:
        previo = sha_por_periodo.get(ficha["periodo"])
        if previo is None:
            sha_por_periodo[ficha["periodo"]] = ficha["sha256"]
            ficha["estado"] = "movido"
        elif previo == ficha["sha256"]:
            ficha["estado"] = "copia_identica"
        else:
            raise ValueError(
                f"Dos archivos distintos para {ficha['periodo']}: "
                f"{ficha['archivo_original']}"
            )


    # Fase 2: mover.
    destino.mkdir(parents=True, exist_ok=True)
    for ficha in fichas:
        ruta = ficha["ruta"]
        if ficha["estado"] == "movido":
            objetivo = destino / f"mora_{ficha['periodo']}{ruta.suffix.lower()}"
        else:
            carpeta = destino / "_duplicados"
            carpeta.mkdir(exist_ok=True)
            objetivo = carpeta / ruta.name
            n = 1
            while objetivo.exists():
                objetivo = carpeta / f"{ruta.stem}_{n}{ruta.suffix}"
                n += 1

        shutil.move(str(ruta), str(objetivo))

    columnas = ["periodo", "archivo_original", "formato", "bytes", "sha256", "estado"]

    return pd.DataFrame(fichas, columns=columnas)


if __name__ == "__main__":
    import sys

    entrada, destino = sys.argv[1], sys.argv[2]
    registro = organizar(entrada, destino)
    ruta_csv = Path(destino) / "_registro.csv"
    registro.to_csv(ruta_csv, mode="a", header=not ruta_csv.exists(), index=False)

    print(registro[["periodo", "formato", "estado"]].to_string(index=False))

