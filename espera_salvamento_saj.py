"""Espera passiva restrita ao retorno do Salvar da importação na Digitalização."""
import time
from recuperacao_saj import normalizar


def aviso(texto):
    texto = ' '.join(normalizar(texto).split())
    return 'SALVANDO DOCUMENTOS' in texto and 'AGUARDE' in texto


def faixa(imagem):
    """Localiza o painel cinza de progresso próximo ao centro, antes do OCR."""
    import cv2
    import numpy as np
    rgb = np.asarray(imagem.convert('RGB'))
    mascara = cv2.inRange(rgb, (194,194,194), (235,235,235))
    contornos = cv2.findContours(mascara, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[-2]
    for contorno in contornos:
        x,y,l,a = cv2.boundingRect(contorno)
        if (l>=270 and a>=22 and 5<l/a<20 and
                abs(x+l/2-imagem.width/2)<imagem.width*.22 and
                cv2.contourArea(contorno)>.85*l*a):
            yield imagem.crop((x,y,x+l,y+a))


def painel_visual(motor, raiz, verificar):
    import win32gui as w
    x,y,d,b = w.GetWindowRect(raiz)
    largura,altura = d-x,b-y
    if largura<400 or altura<240 or w.IsIconic(raiz):
        return False
    area = (x+largura//8,y+altura//3,3*largura//4,altura//3)
    imagem = motor.pg.screenshot(region=area)
    for recorte in faixa(imagem):
        linhas=motor.ocr_aviso_salvamento(recorte,verificar)
        if aviso(' '.join(l['text'] for l in linhas)):
            return True
    return False


def identidade(pagina):
    import win32gui as w
    import win32process as p
    return pagina,w.GetAncestor(pagina,2) or pagina,p.GetWindowThreadProcessId(pagina)[1]


def sem_resposta(raiz):
    import ctypes
    try:
        return bool(ctypes.windll.user32.IsHungAppWindow(ctypes.c_void_p(raiz)))
    except (AttributeError, OSError):
        return False


def estado(alvo, visual=None):
    import win32gui as w
    import win32process as p
    pagina,raiz,pid=alvo
    if (not w.IsWindow(pagina) or not w.IsWindow(raiz) or identidade(pagina)!=alvo
            or p.GetWindowThreadProcessId(raiz)[1]!=pid):
        raise RuntimeError('Página alterada durante o salvamento. Não reenviar a peça.')
    if sem_resposta(raiz):
        return 'ocupado'
    ativo=w.GetForegroundWindow()
    if not ativo or p.GetWindowThreadProcessId(ativo)[1]!=pid:
        return 'fora'
    if (w.GetAncestor(ativo,2) or ativo)!=raiz:
        titulo=normalizar(w.GetWindowText(ativo))
        textos=[titulo]
        botoes=[]
        def ler(h,_):
            if not w.IsWindowVisible(h):return
            classe=w.GetClassName(h).upper()
            if 'BUTTON' in classe and w.IsWindowEnabled(h):botoes.append(h)
            if not any(k in classe for k in ('EDIT','MEMO','PASSWORD')):
                textos.append(normalizar(w.GetWindowText(h)))
        w.EnumChildWindows(ativo,ler,None)
        if botoes:return 'dialogo'
        if aviso(' '.join(textos)):return 'ocupado'
        if titulo in ('SPFORM','AGUARDE') and not any(textos[1:]) and not w.IsWindowEnabled(raiz):
            return 'ocupado'
        return 'dialogo'
    if not w.IsWindowEnabled(raiz) or not w.IsWindowEnabled(pagina):
        return 'ocupado'
    if not w.IsWindowVisible(pagina) or w.IsIconic(raiz):return 'fora'
    if visual and visual(raiz):return 'ocupado'
    return 'pronto'


def aguardar(motor, alvo, verificar, conferir_visual=False, ler=estado,
             relogio=time.monotonic, dormir=time.sleep):
    """Não chama motor.verificar recursivamente e não despacha entrada no SAJ."""
    inicio=relogio()
    proximo=inicio
    esperando=False
    prontas=0
    def visual(raiz):
        return painel_visual(motor,raiz,verificar)
    try:
        while True:
            verificar()
            situacao=ler(alvo,visual if conferir_visual or esperando else None)
            if situacao=='dialogo':
                # Falhas, confirmação e login pertencem ao supervisor normal.
                return
            if situacao=='pronto':
                if not esperando:return
                prontas+=1
                if prontas==2:
                    verificar()
                    motor.log(f'SAJ disponível após {relogio()-inicio:.1f}s. Retomar a mesma juntada sem repetir Salvar.')
                    motor.evento('fase',motor.fase)
                    return
            elif situacao=='fora' and not esperando:
                return
            else:
                prontas=0
            esperando=True
            agora=relogio()
            if agora>=proximo:
                texto=f'SAJ salvando documentos. Aguardando há {int(agora-inicio)}s, sem reenviar comandos.'
                motor.log(texto)
                motor.evento('fase',texto)
                proximo=agora+60
            ate=agora+(.3 if prontas else 1.)
            while True:
                verificar()
                restante=ate-relogio()
                if restante<=0:break
                dormir(min(.1,restante))
    finally:
        if esperando:
            motor.supervisor.descontar_salvamento(relogio()-inicio)
