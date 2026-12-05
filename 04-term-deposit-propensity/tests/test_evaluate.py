import numpy as np
import pytest
from sklearn.metrics import roc_auc_score

from src.evaluate import decile_table, lift_at, bootstrap_ci, economic_sim

Y = np.array([1] * 10 + [0] * 90)
PERFECTO = np.linspace(1, 0, 100)

def test_decile_score_perfecto():
    t = decile_table(Y, PERFECTO)
    assert len(t) == 10 and (t.n == 10).all()
    assert t.ganancia_acum.iloc[0] == pytest.approx(1.0)
    assert t.ganancia_acum.iloc[-1] == pytest.approx(1.0)
    assert t.lift.iloc[0] == pytest.approx(10.0)


def test_lift_at():
    assert lift_at(Y, PERFECTO, 0.1) == pytest.approx(10.0)


def test_bootstrap_ci_acotado():
    s = np.random.default_rng(1).random(100)
    lo, hi = bootstrap_ci(roc_auc_score, Y, s, n=200)
    assert 0 <= lo <= hi <= 1


def test_bootstrap_ignora_muestras_sin_positivos():
    y = np.array([1] + [0] * 99)
    lo, hi = bootstrap_ci(
        roc_auc_score,
        y,
        np.linspace(1, 0, 100),
        n=300
    )
    assert np.isfinite([lo, hi]).all() and lo <= hi


def test_bootstrap_falla_con_una_sola_clase():
    with pytest.raises(ValueError):
        bootstrap_ci(
            roc_auc_score,
            np.zeros(50),
            np.linspace(1, 0, 50),
            n=10
        )


def test_economic_sim():
    p = np.array([0.9] * 10 + [0.01] * 90)
    r = economic_sim(Y, p, ratio=5, costo=1)
    assert r["contactados"] == 10
    assert r["ganancia_modelo"] == pytest.approx(10 * 5 - 10 * 1)
    assert r["ganancia_todos"] == pytest.approx(10 * 5 - 100 * 1)
    assert r["ganancia_azar"] == pytest.approx(0.1 * 10 * 5 - 10 * 1)