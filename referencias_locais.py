"""Cache limitado ao conteúdo dos arquivos de calibração, sem capturas do SAJ."""
from functools import lru_cache
from io import BytesIO


@lru_cache(maxsize=32)
def _decodificar(dados):
    from PIL import Image
    with Image.open(BytesIO(dados)) as imagem:
        return imagem.copy(), imagem.format


def abrir(caminho):
    original, formato = _decodificar(caminho.read_bytes())
    copia = original.copy()
    copia.format = formato
    return copia
