"""mlp_sinif testleri: analitik gradyan sayısal gradyanla uyuşmalı."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mlp_numpy import gradyan_kontrolu  # noqa: E402
from mlp_sinif import CokGorevliMLP, IkiliMLP, sinif_agirligi, softmax  # noqa: E402


def test_ikili_gradyan():
    r = np.random.default_rng(0)
    X, Y = r.standard_normal((4, 12)), (r.random((1, 12)) > 0.7).astype(float)
    ag = IkiliMLP([4, 5, 1], w=(0.6, 2.5), gizli="tanh", l2=1e-2, tohum=1)
    assert gradyan_kontrolu(ag, X, Y) < 1e-6


def test_cok_gorevli_gradyan():
    r = np.random.default_rng(0)
    X = r.standard_normal((5, 14))
    Y = np.vstack([r.standard_normal(14), np.eye(3)[r.integers(0, 3, 14)].T])
    ag = CokGorevliMLP([5, 6, 4], w=(0.5, 1.5, 2.0), alfa=0.7, gizli="tanh", tohum=2)
    assert gradyan_kontrolu(ag, X, Y) < 1e-6


def test_yardimcilar():
    assert np.allclose(sinif_agirligi(np.array([0, 0, 0, 1]), 2), [2 / 3, 2])
    assert np.allclose(softmax(np.array([[1000.0], [1000.0]])), 0.5)
