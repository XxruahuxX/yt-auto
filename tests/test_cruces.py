"""La medida de cruces entre personajes: fuera es 0 y crece al entrar."""
import numpy as np

from ytauto.b3d.cruces import dentro

ESFERA = (np.eye(4), np.zeros(3), np.full(3, 0.5))


def test_fuera_no_cuenta():
    assert dentro(np.array([[0.8, 0, 0], [0, 0.6, 0]]), ESFERA) == 0.0


def test_crece_al_entrar():
    roce, medio = dentro(np.array([[0.45, 0, 0]]), ESFERA), dentro(np.array([[0.1, 0, 0]]), ESFERA)
    assert 0.05 < roce < 0.15 < medio < 1.0
