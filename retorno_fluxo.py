"""Recuperação somente de foco, sem selecionar linhas ou enviar teclas."""
import re


def resultado_unico(linhas, numero):
    from consulta_saj import estado_rodape
    cnj = re.sub(r'\D', '', str(numero))
    if len(cnj) != 20:
        return None
    padrao = r'(?<!\d)' + r'[.\-/ ]*'.join(cnj) + r'(?!\d)'
    alvos, rodapes = [], []
    for linha in linhas:
        texto = linha['text']
        if 'MOSTRANDO' in texto.upper():
            rodapes.append(linha)
        alvos.extend([linha] * len(re.findall(padrao, texto)))
    if len(alvos)!=1 or len(rodapes)!=1 or estado_rodape(rodapes[0]['text'])!='unico':
        return None
    if alvos[0]['top'] >= rodapes[0]['top']:
        return None
    return alvos[0], rodapes[0]


def tentar(motor):
    import win32gui as w
    import win32process as p
    from consulta_saj import normalizar
    area = motor.area_linha_resultado
    janela = int(motor.janela_consulta.handle)
    raiz = w.GetAncestor(janela,2) or janela
    ativo = w.GetForegroundWindow()
    pid = motor.pid_saj
    def seguro():
        if not pid or not ativo or ativo == raiz or w.GetForegroundWindow()!=ativo:
            return False
        if normalizar(w.GetWindowText(ativo))!='SPFORM' or w.GetClassName(ativo)=='#32770':
            return False
        if not all(w.IsWindow(h) and w.IsWindowVisible(h) and w.IsWindowEnabled(h)
                   and p.GetWindowThreadProcessId(h)[1]==pid for h in (janela,raiz,ativo)):
            return False
        dono = w.GetWindow(ativo,4)
        if dono and (not w.IsWindowEnabled(dono) or p.GetWindowThreadProcessId(dono)[1]!=pid):
            return False
        filhos=[]
        w.EnumChildWindows(ativo,lambda h,_: filhos.append(h) if w.IsWindowVisible(h) else None,None)
        return not filhos
    if not seguro():
        return False
    imagem=motor.pg.screenshot(region=area)
    linhas=motor.ler_ocr_consulta(imagem)
    motor.verificar()
    alvos=resultado_unico(linhas,motor._processo_consulta)
    if not alvos or not seguro():
        return False
    atual=motor.pg.screenshot(region=area)
    for l in alvos:
        x,y=int(l['left']),int(l['top'])
        d,b=x+int(l['width']),y+int(l['height'])
        if not (0<=x<d<=imagem.width and 0<=y<b<=imagem.height):
            return False
        if imagem.crop((x,y,d,b)).tobytes()!=atual.crop((x,y,d,b)).tobytes():
            return False
        h=w.WindowFromPoint((area[0]+(x+d)//2,area[1]+(y+b)//2))
        if not h or (w.GetAncestor(h,2) or h)!=raiz or not w.IsWindowEnabled(h):
            return False
    if not seguro():
        return False
    w.SetForegroundWindow(raiz)
    return w.GetForegroundWindow()==raiz and w.IsWindowEnabled(raiz)
