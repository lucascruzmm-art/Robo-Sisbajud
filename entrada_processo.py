"""Recuperação limitada ao campo Processo da Digitalização, antes de Tab."""
import re
import campos_autos
import recuperacao_saj as nav
from foco_windows import ler_foco


def campo(m, ponto):
    import win32gui as w
    pagina = nav.localizar_pagina(m, 'Digitalização de Peças Processuais')
    raiz = nav.conferir_pagina(m, pagina)
    h = w.WindowFromPoint(ponto)
    info = ler_foco()
    if (not h or not info or info.active != raiz or info.focus != h
            or not w.IsChild(pagina, h) or not w.IsWindowEnabled(h)
            or 'EDIT' not in w.GetClassName(h).upper()):
        return None
    return h


def colar(m, numero, conferir):
    import win32clipboard as cb
    import win32con as con
    import ctypes
    seq = ctypes.windll.user32.GetClipboardSequenceNumber
    # Não substituir arquivos, imagens ou conteúdo formatado.
    try:
        cb.OpenClipboard()
    except cb.error:
        return False
    try:
        formato = cb.EnumClipboardFormats(0)
        while formato:
            if formato not in (con.CF_TEXT, con.CF_OEMTEXT, con.CF_UNICODETEXT, con.CF_LOCALE):
                return False
            formato = cb.EnumClipboardFormats(formato)
        antigo = cb.GetClipboardData(con.CF_UNICODETEXT) if cb.IsClipboardFormatAvailable(con.CF_UNICODETEXT) else None
        cb.EmptyClipboard()
        cb.SetClipboardText(numero, con.CF_UNICODETEXT)
    finally:
        cb.CloseClipboard()
    versao = seq()
    try:
        if not conferir() or versao != seq():
            return False
        m.pg.hotkey('ctrl','v')
        m.aguardar(.15)
        return True
    finally:
        try:
            cb.OpenClipboard()
            try:
                if seq() == versao and cb.GetClipboardData(con.CF_UNICODETEXT) == numero:
                    cb.EmptyClipboard()
                    if antigo is not None:
                        cb.SetClipboardText(antigo, con.CF_UNICODETEXT)
            finally:
                cb.CloseClipboard()
        except cb.error:
            m.log('Área de transferência indisponível para restauração.')


def preencher(m, numero, aguardar):
    if not re.fullmatch('[0-9]{20}',numero):
        raise RuntimeError('CNJ inválido para a Digitalização.')
    metodos = ['normal', 'novo foco', 'colar']
    if numero.endswith('8260090'):
        metodos.append('até o ano')
    for metodo in metodos:
        m.verificar()
        if metodo != 'normal':
            m.log('Recuperação de Processo: '+metodo)
            m.limpar_para_proximo()
            m.clicar_campo_processo()
            m.tecla('home', pausa=.2)
        ponto=m._ponto_juntada
        h=campo(m,ponto)
        if not h:
            m.log('Foco do campo Processo não confirmado. Nenhuma digitação.')
            continue
        def pronto():
            m.verificar()
            return campo(m,ponto)==h
        if metodo=='colar':
            if not colar(m,numero,pronto):
                continue
        else:
            if not pronto():
                continue
            m.pg.write(numero[:13] if metodo=='até o ano' else numero,
                       interval=.05 if metodo=='normal' else .08)
        aguardar(ponto)
        m.verificar()
        texto=campos_autos.texto_nativo(h)
        lido=re.sub(r'\D','',texto or '')
        # No SAJ o complemento pode ocupar um controle vizinho.
        if lido in (numero,numero[:13]):
            if destino_tab(m,h):
                return
        m.log('Número ou foco não confirmado antes de Tab. Dígitos lidos: '+str(len(lido)))
    raise RuntimeError('Entrada do processo não confirmada. Nenhum Tab enviado.')


def destino_tab(m,h):
    import win32gui as w
    pagina=nav.localizar_pagina(m,'Digitalização de Peças Processuais')
    raiz=nav.conferir_pagina(m,pagina)
    info=ler_foco()
    if info and info.active==raiz and info.focus and w.IsChild(pagina,info.focus):
        if info.focus==h:
            return True
        x,y,d,b=w.GetWindowRect(h)
        u,v,_,_=w.GetWindowRect(info.focus)
        if (0<=u-d<=10 and abs(v-y)<=5 and 'EDIT' in w.GetClassName(info.focus).upper()):
            return True
    return False
