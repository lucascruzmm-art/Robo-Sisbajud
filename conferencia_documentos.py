"""Conferência de documentos por imagem, leitura nativa e OCR local."""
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
    titulo = raiz.text()
    if not numero_completo(titulo):
        return None
    raiz_correta(titulo, processo)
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
        motor.aguardar(.2)
        if verificar_fim(motor,painel)!=hwnd:
            raise Inconclusivo('Árvore substituída.')
        grupo=motor.localizar_grupo_sigilo(regiao,tempo=0,opcional=True)
        if grupo is not None:
            if not motor.saj_disponivel(grupo):
                raise Inconclusivo('Grupo indisponível.')
            return True
        for tentativa in range(2):
            try:
                return conferir_visual(motor,painel,regiao,processo,hwnd)
            except Inconclusivo as exc:
                if tentativa:
                    raise
                motor.log('Repetir leitura visual. '+str(exc))
                motor.aguardar(.3)
                if verificar_fim(motor,painel)!=hwnd:
                    raise Inconclusivo('Árvore substituída.')
    return False


def avaliar_lista(imagem, linhas):
    """Exigir documento reconhecido no fim e rejeitar linhas de texto sem leitura."""
    import numpy as np
    textos = [normal(l['text']) for l in linhas]
    if any('PECAS SIGILOSAS' in t for t in textos):
        return True
    if any(re.search(r'SIGI|GILOS|PECAS|CARREGANDO|AGUARDE', t) for t in textos):
        raise Inconclusivo('Rótulo suspeito ou lista em carregamento.')
    tipos = r'\b(PETICAO|PETICOES|CERTIDAO|DECISAO|DESPACHO|ATO ORDINATORIO|MOVIMENTO PROCESSUAL|CARTA|AVISO DE RECEBIMENTO|MANDADO|OFICIO|SENTENCA|RESULTADO|PRIMEIRO PEDIDO|DOCUMENTO|PAGINA|INTIMACAO|MANIFESTACAO|CONCLUSAO)\b'
    rotulos = [l for l,t in zip(linhas,textos) if re.search(tipos,t)]
    if not rotulos:
        raise Inconclusivo('Nenhum documento legível no fim da árvore.')
    ultimo = max(rotulos,key=lambda l:l['top'])
    largura, altura = imagem.size
    # Ignorar margem, ícones à esquerda e barra à direita.
    cinza = np.asarray(imagem.convert('L'))
    miolo = cinza[2:-2, max(24,int(largura*.28)):-19]
    if miolo.size == 0:
        raise Inconclusivo('Área de leitura insuficiente.')
    tinta = (miolo < 170).sum(axis=1) >= 5
    if not tinta.any():
        raise Inconclusivo('Painel vazio.')
    coberta = np.zeros_like(tinta)
    for linha in linhas:
        a = max(0,int(linha['top'])-5)
        b = int(linha['top']+linha['height']+3)
        coberta[a:b] = True
    if (tinta & ~coberta).sum() >= 4:
        raise Inconclusivo('Linhas sem cobertura pelo OCR.')
    limite = int(ultimo['top']+ultimo['height']+2)
    if tinta[limite:].sum() >= 2:
        raise Inconclusivo('Há conteúdo abaixo do último documento reconhecido.')
    if any(l['top'] > ultimo['top']+ultimo['height'] for l in linhas if len(l['text'].strip())>=3):
        raise Inconclusivo('Último rótulo não identificado.')
    return False


def conferir_visual(motor, painel, regiao, processo, hwnd):
    import win32gui as w
    from PIL import Image
    import cnj_digitalizacao as cnj
    e,t,d,b = w.GetWindowRect(motor.autos_hwnd)
    x,y,_,_ = painel
    if not (e<=x and t<y and y-t<=360):
        raise Inconclusivo('Cabeçalho fora da página documental.')
    cab = (e,t,min(360,d-e),y-t)
    topo = motor.pg.screenshot(region=cab)
    lista = motor.pg.screenshot(region=regiao)
    corte = topo.height+16
    foto = Image.new('RGB',(max(topo.width,lista.width),corte+lista.height),'white')
    foto.paste(topo)
    foto.paste(lista,(0,corte))
    linhas = motor.ler_painel_juntada(foto)
    motor.verificar()
    if verificar_fim(motor,painel)!=hwnd or lista.tobytes()!=motor.pg.screenshot(region=regiao).tobytes():
        raise Inconclusivo('Árvore mudou durante o OCR.')
    palavras = [(p['left'],p['top'],p['text']) for l in linhas if l['top']<topo.height
                for p in (l.get('words') or [l])]
    numero = numero_completo(processo)
    docs = [dict(l,top=l['top']-corte) for l in linhas if l['top']>=corte]
    identificados = cnj.numeros_dos_campos(palavras)
    raizes = {numero_completo(l['text']) for l in docs if l['top']<22} - {None}
    if not numero or (identificados|raizes)-{numero}:
        raise Inconclusivo('Identificação divergente na página documental.')
    if numero not in raizes and not cnj.confere_campos(palavras,numero):
        raise Inconclusivo('CNJ não confirmado visualmente.')
    if topo.tobytes()!=motor.pg.screenshot(region=cab).tobytes():
        raise Inconclusivo('Cabeçalho alterado durante a leitura.')
    resultado=avaliar_lista(lista,docs)
    motor.log('Fim da árvore e CNJ conferidos por imagem e OCR local.')
    return resultado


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
    if not hwnd:
        motor.log('Antecipação indisponível. Árvore superior não identificada.')
        return False
    alvo = motor.localizar_unico('importar', tempo=0, opcional=True, confianca=.96)
    if not alvo or not motor.saj_disponivel(alvo):
        motor.log('Antecipação indisponível. Botão de importação sem confirmação.')
        return False
    sobre = w.WindowFromPoint((int(alvo.left+alvo.width//2), int(alvo.top+alvo.height//2)))
    if not sobre or not w.IsChild(pagina,sobre) or not w.IsWindowEnabled(sobre):
        return False
    if motor.localizar('pendencias',tempo=0,opcional=True) is not None:
        return False
    try:
        nativa = inventario(hwnd, processo, somente_raiz=True)
    except (AttributeError, OSError, NotImplementedError):
        nativa = None
    if nativa is True:
        return arvore_da_pagina(pagina)==hwnd and inventario(hwnd, processo, somente_raiz=True) is True
    e,t,d,b = w.GetWindowRect(hwnd)
    regiao = (e+1,t+1,d-e-2,min(32,b-t-2))
    foto = motor.pg.screenshot(region=regiao)
    chave = (pagina,hwnd,processo,regiao,foto.tobytes())
    if getattr(motor,'_raiz_rapida',None)!=chave:
        linhas = motor.ler_painel_juntada(foto)
        motor.verificar()
        texto = ' '.join(l['text'] for l in linhas if l['top']<16)
        if not numero_completo(texto):
            motor.log('Antecipação indisponível. Raiz sem CNJ legível.')
            return False
        raiz_correta(texto,processo)
        motor._raiz_rapida=chave
    return (arvore_da_pagina(pagina)==hwnd
            and motor.pg.screenshot(region=regiao).tobytes()==chave[-1]
            and motor.localizar('pendencias',tempo=0,opcional=True) is None)
