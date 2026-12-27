"""Falhas que exigem reinício imediato. Nunca decidir só pelo título."""
import re
import unicodedata

TITULO = 'saj/pg5 - erro na aplicacao'
REINICIAR = {
    'variant or safe array index out of bounds': 'SAJ-001',
}


def normalizar(texto):
    plano = unicodedata.normalize('NFD', texto.casefold())
    return ' '.join(''.join(c for c in plano if not unicodedata.combining(c)).split())


def candidato(titulo):
    return normalizar(titulo) == TITULO


def identificar(texto):
    msg = normalizar(texto)
    for frase, codigo in REINICIAR.items():
        if re.search(r'(?<!\w)' + re.escape(frase) + r'(?!\w)', msg):
            return codigo


def avaliar(janela, ler_visual):
    if not (janela.pertence_saj and janela.modal and candidato(janela.titulo)):
        return None
    codigo = identificar(janela.texto)
    if not codigo:
        codigo = identificar(ler_visual())
    return codigo
