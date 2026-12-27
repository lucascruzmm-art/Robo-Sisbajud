"""Segunda leitura da lista superior, sem depender da enumeração nativa."""
import re
import unicodedata


class Inconclusivo(RuntimeError):
    pass


def pontuacao(tela, referencia):
    import cv2
    import numpy as np
    modelo = np.asarray(referencia.convert('L'))
    melhor = 0.
    for fator in (1., .9, 1.1, 1.25, 1.5):
        recorte = cv2.resize(modelo, None, fx=fator, fy=fator)
        if any(a>b for a,b in zip(recorte.shape,tela.shape)) or recorte.std()<5:
            continue
        melhor = max(melhor, float(cv2.matchTemplate(
            tela,recorte,cv2.TM_CCOEFF_NORMED).max()))
    return melhor


def classificar(imagem, carregar, ocr):
    import numpy as np
    tela = np.asarray(imagem.convert('L'))
    miolo = tela[2:-2, max(25,imagem.width//4):-18]
    if miolo.size==0 or (miolo<150).sum()<35 or miolo.std()<8:
        raise Inconclusivo('Lista vazia ou sem contraste.')
    texto = pontuacao(tela,carregar('sigilo_grupo'))
    cadeado = pontuacao(tela,carregar('sigilo_expandir_cadeado'))
    if texto>=.88 or cadeado>=.94:
        return True
    if texto<.54 and cadeado<.78:
        return False
    linhas = ocr(imagem)
    nomes = ' '.join(str(l['text']) for l in linhas)
    letras = re.sub('[^A-Z]','',unicodedata.normalize('NFD',nomes.upper()))
    if 'PECASSIGILOSAS' in letras:
        return True
    raise Inconclusivo('Possível cadeado ou rótulo sigiloso sem confirmação.')


def conferir(motor, painel, regiao, carregar, ler_barra):
    import win32gui as w
    def fim():
        alvo = motor.identificar_arvore_superior_agora()
        if not alvo or tuple(alvo[1])!=tuple(painel):
            raise Inconclusivo('Árvore superior indisponível.')
        h=alvo[0]
        if w.GetWindowLong(h,-16)&0x00200000:
            dados=ler_barra(h)
            if not dados or not (dados['sem_rolagem'] or dados['posicao']>=dados['limite']):
                raise Inconclusivo('Fim da árvore não confirmado.')
        return h

    hwnd=fim()
    anterior=motor.pg.screenshot(region=regiao)
    for intervalo in (.22,.35,.55):
        motor.aguardar(intervalo)
        if fim()!=hwnd:
            raise Inconclusivo('Árvore substituída durante a leitura.')
        atual=motor.pg.screenshot(region=regiao)
        if anterior.tobytes()!=atual.tobytes():
            anterior=atual
            continue
        grupo=motor.localizar_grupo_sigilo(regiao,tempo=0,opcional=True)
        if grupo is not None:
            if not motor.saj_disponivel(grupo):
                raise Inconclusivo('Grupo indisponível.')
            return True
        try:
            resultado=classificar(atual,carregar,motor.ler_painel_juntada)
        except Inconclusivo:
            if intervalo==.55:
                raise
            continue
        if fim()!=hwnd:
            raise Inconclusivo('Página alterada durante a leitura.')
        anterior=motor.pg.screenshot(region=regiao)
        if anterior.tobytes()==atual.tobytes():
            return resultado
    raise Inconclusivo('A lista não estabilizou.')


def botao_disponivel(motor, pagina, caixa):
    import win32gui as w
    if not caixa or not pagina or not motor.saj_disponivel(caixa):
        return False
    ponto=(int(caixa.left+caixa.width//2),int(caixa.top+caixa.height//2))
    alvo=w.WindowFromPoint(ponto)
    return bool(alvo and w.IsChild(pagina,alvo) and w.IsWindowEnabled(alvo)
                and w.IsWindowVisible(alvo) and w.IsWindowEnabled(pagina))
