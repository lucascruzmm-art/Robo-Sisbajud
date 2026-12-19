"""Compara os caracteres do Salvar ativo com o mesmo botão após a gravação."""
import numpy as np


def estado_visual(antes, depois):
    a = np.asarray(antes.convert("RGB"), dtype=float).mean(axis=2)
    d = np.asarray(depois.convert("RGB"), dtype=float).mean(axis=2)
    if a.shape != d.shape:
        return None
    letras = a >= 190
    fundo = a < 90
    if letras.sum() < 8 or fundo.sum() < 8:
        return None
    if np.abs(d[fundo] - a[fundo]).mean() > 18:
        return None
    if ((d[letras] < 165).mean() >= .8 and (d[letras] > 90).mean() >= .5
            and d[letras].mean() < a[letras].mean() - 55):
        return False
    if np.abs(d[letras] - a[letras]).mean() < 15:
        return True
    return None
