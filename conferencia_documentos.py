"""Sondas de leitura da árvore superior. Ausência exige inventário completo."""
import re
import unicodedata
from cnj_digitalizacao import numero_completo


class Inconclusivo(RuntimeError):
    pass


def normal(texto):
    return ' '.join(''.join(c for c in unicodedata.normalize('NFD', texto.upper())
                            if not unicodedata.combining(c)).split())


def raiz_correta(texto, esperado):
    numero = numero_completo(texto)
    if not numero:
        raise Inconclusivo('Raiz sem CNJ completo.')
    if numero != numero_completo(esperado):
        raise Inconclusivo('CNJ da árvore diferente do processo em execução.')


def classificar(nomes):
    if not nomes or any(not nome.strip() for nome in nomes):
        raise Inconclusivo('Lista vazia ou com rótulo ilegível.')
    for nome in nomes:
        texto = normal(nome)
        if re.fullmatch(r'PECAS SIGILOSAS(?:\s*\(\d+\))?', texto):
            return True
        if 'SIGIL' in texto or len(texto) < 3 or texto.startswith(('CARREGANDO','AGUARDE')):
            raise Inconclusivo('Rótulo ambíguo na árvore.')
    return False


def inventario(hwnd, processo, somente_raiz=False):
    import win32gui as w
    from pywinauto.controls.common_controls import TreeViewWrapper
    classe = w.GetClassName(hwnd).upper()
    if classe not in ('SYSTREEVIEW32','TTREEVIEW') and ('VIRTUAL' in classe or 'TREE' not in classe):
        return None
    total = w.SendMessage(hwnd, 0x1105, 0, 0)
    if not 1 < total <= 20000:
        return None
    arvore = TreeViewWrapper(hwnd)
    raizes = arvore.roots()
    if len(raizes) != 1:
        raise Inconclusivo('Raiz da árvore ambígua.')
    raiz = raizes[0]
    raiz_correta(raiz.text(), processo)
    if somente_raiz:
        return True
    filhos = raiz.children()
    nomes = tuple(item.text() for item in filhos)
    if (not nomes or len(nomes) >= total or w.SendMessage(hwnd, 0x1105, 0, 0) != total
            or len(raiz.children()) != len(nomes)):
        raise Inconclusivo('Árvore incompleta ou em atualização.')
    raiz_correta(raiz.text(), processo)
    return nomes


def verificar_fim(motor, painel):
    import win32gui as w
    achado = motor.identificar_arvore_superior_agora()
    if not achado or tuple(achado[1]) != tuple(painel):
        raise Inconclusivo('Árvore mudou de posição ou perdeu o foco.')
    hwnd = achado[0]
    if w.GetWindowLong(hwnd, -16) & 0x00200000:
        barra = motor.barra_documentos(hwnd)
        if not barra or not (barra['sem_rolagem'] or barra['posicao'] >= barra['limite']):
            raise Inconclusivo('Fim da rolagem não confirmado.')
    return hwnd


def conferir_ausencia(motor, painel, regiao, processo):
    hwnd = verificar_fim(motor, painel)
    leitura = None
    for pausa in (.15, .25):
        motor.aguardar(pausa)
        if verificar_fim(motor, painel) != hwnd:
            raise Inconclusivo('Árvore substituída durante a leitura.')
        grupo = motor.localizar_grupo_sigilo(regiao, tempo=0, opcional=True)
        if grupo is not None:
            if not motor.saj_disponivel(grupo):
                raise Inconclusivo('Grupo indisponível.')
            return True
        try:
            atual = inventario(hwnd, processo)
        except Inconclusivo:
            raise
        except (OSError, AttributeError, NotImplementedError):
            atual = None
        if atual is None:
            break
        if classificar(atual):
            return True
        if leitura is not None and leitura != atual:
            raise Inconclusivo('Conteúdo da árvore mudou durante a conferência.')
        leitura = atual
    if verificar_fim(motor, painel) != hwnd:
        raise Inconclusivo('A árvore mudou após a leitura.')
    if atual is None:
        # OCR pode detectar presença, mas não comprova que todos os nós foram lidos.
        linhas = motor.ler_painel_juntada(motor.pg.screenshot(region=regiao))
        if verificar_fim(motor, painel) != hwnd:
            raise Inconclusivo('Árvore mudou durante OCR.')
        if any('PECAS SIGILOSAS' in normal(l['text']) for l in linhas):
            return True
        raise Inconclusivo('Sem inventário nativo completo. OCR não comprova ausência de sigilo.')
    return False


def arvore_da_pagina(pagina):
    import win32gui as w
    e,t,d,b = w.GetWindowRect(pagina)
    vistas = []
    def listar(h, _):
        if 'TREE' not in w.GetClassName(h).upper() or not w.IsWindowVisible(h) or not w.IsWindowEnabled(h):
            return
        x,y,r,f = w.GetWindowRect(h)
        if e <= x <= e+100 and t+60 <= y <= t+350 and 90 <= r-x <= min(500,(d-e)//2) and y+60 < f <= b:
            vistas.append((y,h))
    w.EnumChildWindows(pagina, listar, None)
    if vistas:
        topo = min(vistas)[0]
        candidatas = [h for y,h in vistas if y <= topo+3]
        if len(candidatas)==1:
            return candidatas[0]


def pronta(motor, pagina, processo):
    import win32gui as w
    hwnd = arvore_da_pagina(pagina)
    if not hwnd or inventario(hwnd, processo, somente_raiz=True) is not True:
        return False
    alvo = motor.localizar_unico('importar', tempo=0, opcional=True, confianca=.96)
    if not alvo or not motor.saj_disponivel(alvo):
        return False
    sobre = w.WindowFromPoint((int(alvo.left+alvo.width//2), int(alvo.top+alvo.height//2)))
    if not sobre or not w.IsChild(pagina,sobre) or not w.IsWindowEnabled(sobre):
        return False
    if motor.localizar('pendencias',tempo=0,opcional=True) is not None:
        return False
    return arvore_da_pagina(pagina)==hwnd and inventario(hwnd, processo, somente_raiz=True) is True
