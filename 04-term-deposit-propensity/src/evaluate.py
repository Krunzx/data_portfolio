import numpy as np
import pandas as pd

def decile_table(y, score, bins=10) -> pd.DataFrame:
    d= (
        pd.DataFrame({"y":np.asarray(y), "s":np.asarray(score)})
        .sort_values(
            "s", 
            ascending=False,
            kind="stable"
        )
        .reset_index(drop=True)
    )

    d["decile"] = np.arange(len(d)) * bins // len(d) + 1
    t = d.groupby("decile").agg(
        n=("y", "size"),
        positivos=("y", "sum")
    )
    t["tasa"] = t.positivos / t.n
    t["ganancia_acum"] = t.positivos.cumsum() / t.positivos.sum()
    t["lift"] = t.tasa / d.y.mean()

    return t


def lift_at(y, score, k=0.1) -> float:
    y, score = np.asarray(y), np.asarray(score)
    top = np.argsort(-score, kind="stable")[: int(len(y) * k)]
    return y[top].mean() / y.mean()


def bootstrap_ci(metric, y, score, n=1000, seed=0):
    rng = np.random.default_rng(seed)
    y, score = np.asarray(y), np.asarray(score)
    
    if not 0 < y.sum() < len(y):
        raise ValueError("y necesita positivos y negativos.")

    vals = []

    while len(vals) < n:
        i = rng.integers(0, len(y), len(y))
        if 0 < y[i].sum() < len(i):
            vals.append(metric(y[i], score[i]))

    return tuple(np.percentile(vals, [2.5, 97.5]))


def economic_sim(y, p, ratio, costo=1.0) -> dict:
    y, p = np.asarray(y), np.asarray(p)
    ingreso = ratio * costo
    sel = p * ingreso > costo
    k = int(sel.sum())
    return {
        "contactados": k,
        "ganancia_modelo": float(y[sel].sum() * ingreso - k * costo),
        "ganancia_todos": float(y.sum() * ingreso - len(y) * costo),
        "ganancia_azar": float(y.mean() * k * ingreso - k * costo),
    }