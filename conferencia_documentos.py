"""Segunda leitura da lista superior, sem depender da enumeração nativa."""
import re
import unicodedata


class Inconclusivo(RuntimeError):
    pass


def pontuacao(tela, referencia, posicao=None):
    import cv2
    import numpy as np
    modelo = np.asarray(referencia.convert('L'))
    melhor = 0.
    for fator in (1., .9, 1.1, 1.25, 1.5):
        recorte = cv2.resize(modelo, None, fx=fator, fy=fator)
        if any(a>b for a,b in zip(recorte.shape,tela.shape)) or recorte.std()<5:
            continue
        mapa=cv2.matchTemplate(tela,recorte,cv2.TM_CCOEFF_NORMED)
        _,valor,_,(x,y)=cv2.minMaxLoc(mapa)
        if valor>melhor:
            melhor=float(valor)
            if posicao is not None:
                posicao[:]=[x,y,recorte.shape[1],recorte.shape[0]]
    return melhor


def classificar(imagem, carregar, ocr, log=None):
    import numpy as np
    tela = np.asarray(imagem.convert('L'))
    miolo = tela[2:-2, max(25,imagem.width//4):-18]
    if miolo.size==0 or (miolo<150).sum()<35 or miolo.std()<8:
        raise Inconclusivo('Lista vazia ou sem contraste.')
    rotulo,icone=[],[]
    texto = pontuacao(tela,carregar('sigilo_grupo'),rotulo)
    cadeado = pontuacao(tela,carregar('sigilo_expandir_cadeado'),icone)
    if texto>=.88 or cadeado>=.94:
        return True
    if texto<.54 and cadeado<.78:
        return False
    if log:
        log(f'[Sigilo] Leitura ambígua no painel. Rótulo {texto:.3f} em {rotulo}, cadeado {cadeado:.3f} em {icone}.')
    # Ler a faixa completa para incluir o texto ao lado do cadeado.
    zonas=[r for r,v,minimo in ((rotulo,texto,.54),(icone,cadeado,.78)) if r and v>=minimo]
    if zonas:
        topo=max(0,min(r[1] for r in zonas)-12)
        fim=min(imagem.height,max(r[1]+r[3] for r in zonas)+12)
        imagem=imagem.crop((0,topo,imagem.width,fim))
    linhas = ocr(imagem)
    nomes = ' '.join(str(l['text']) for l in linhas)
    letras = re.sub('[^A-Z]','',unicodedata.normalize('NFD',nomes.upper()))
    if log:
        log('[Sigilo] OCR localizado. '+('Grupo confirmado.' if 'PECASSIGILOSAS' in letras else 'Sem confirmação positiva.'))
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
            if dados and dados['posicao'] < dados['limite'] and getattr(motor, '_alvo_rolagem', None) is not None:
                motor.log(f"[Rolagem] Rebote durante a leitura. Posição {dados['posicao']} de {dados['limite']}.")
                raise Rebote()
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
            resultado=classificar(atual,carregar,motor.ler_painel_juntada,motor.log)
        except Inconclusivo as exc:
            if fim()!=hwnd:
                raise Inconclusivo("Árvore substituída durante a leitura.")
            motor.log(f'[Sigilo] Releitura após {intervalo:.2f}s. {exc}')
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


class Rebote(RuntimeError):
    """A leitura da lista perdeu validade antes de uma ação."""


def desacelerar(fracao):
    return 1 - (1 - min(1., fracao / .84)) ** 2


def validar_posicao(motor, alvo, ler_barra):
    import time
    import win32gui as w
    # Contar a estabilização já realizada dentro da janela de um segundo.
    instante = getattr(motor, '_ultimo_arraste_saj', None)
    if instante is not None:
        restante = instante + 1.0 - time.monotonic()
        if restante > 0:
            motor.aguardar(restante)
        motor._ultimo_arraste_saj = None
    motor.verificar()
    if motor.identificar_arvore_superior_agora() != alvo:
        raise Inconclusivo('Árvore superior mudou durante a conferência.')
    h = alvo[0]
    if not w.GetWindowLong(h, -16) & 0x00200000:
        return
    dados = ler_barra(h)
    if not dados:
        raise Inconclusivo('Posição da barra superior indisponível.')
    pos, fim = dados['posicao'], dados['limite']
    if pos > fim or pos < dados.get('minimo', 0):
        raise Inconclusivo('Posição da barra fora dos limites.')
    if pos < fim:
        motor.log(f'[Rolagem] Rebote detectado. Posição {pos} de {fim}.')
        raise Rebote()
    motor.log(f'[Rolagem] Posição {pos} de {fim} confirmada.')
