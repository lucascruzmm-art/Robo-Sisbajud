"""Sondagens somente de leitura. Os validadores originais continuam obrigatórios."""
import time

def esperar(nome, limite, pronto, verificar, aguardar, log):
    inicio = time.monotonic()
    estado = 'pausa de referência'
    while True:
        verificar()
        try:
            ok = pronto()
        except Exception as erro:
            if not isinstance(erro,(ImportError, AttributeError, OSError)) and type(erro).__module__ not in ('pywintypes','win32gui'):
                raise
            ok = None
        if ok:
            estado = 'pronto'
            break
        restante = limite - (time.monotonic() - inicio)
        if restante <= 0:
            break
        aguardar(min(.1, restante) if ok is not None else restante)
        if ok is None:
            break
    log(f'[Espera juntada] {nome} | {estado} | {time.monotonic()-inicio:.3f}s')

def integrado(m):
    return getattr(m,'tela_atual',None)=='digitalizacao' and 'juntada' in getattr(m,'acoes_integradas',())

def pausa(m, nome, limite, pronto):
    esperar(nome, limite, pronto, m.verificar, m.aguardar, m.log)

def campo(ponto, modo='foco', valor=None):
    import ctypes as c
    from ctypes import wintypes as w
    import win32gui as gui
    from campos_autos import texto_nativo
    class Info(c.Structure):
        _fields_ = [('size',w.DWORD),('flags',w.DWORD),('active',w.HWND),
                    ('focus',w.HWND),('capture',w.HWND),('menu',w.HWND),
                    ('move',w.HWND),('caret',w.HWND),('rect',w.RECT)]
    info = Info()
    info.size = c.sizeof(info)
    if not c.windll.user32.GetGUIThreadInfo(0,c.byref(info)):
        return False
    h=info.focus
    if not h or not info.active or not gui.IsWindowEnabled(h):
        return False
    if gui.GetAncestor(h,2)!=info.active:
        return False
    if modo=='tab':
        return gui.WindowFromPoint(ponto)!=h and 'PENDÊNCIAS' in gui.GetWindowText(info.active).upper()
    if gui.WindowFromPoint(ponto)!=h:
        return False
    if modo=='foco':
        return True
    if 'EDIT' not in gui.GetClassName(h).upper():
        return False
    if modo=='inicio':
        return info.caret==h and 0<=info.rect.left<=3
    if modo=='edicao':
        return info.caret==h
    texto=texto_nativo(h)
    if not texto:
        return False
    if modo=='processo':
        return ''.join(x for x in texto if x.isdigit())==valor
    return texto.strip()==valor
