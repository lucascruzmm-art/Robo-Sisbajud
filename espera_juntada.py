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
        return inicio_confirmado(h,info,gui.GetClassName(h).upper())
    if modo=='edicao':
        return info.caret==h
    texto=texto_nativo(h)
    if not texto:
        return False
    if modo=='processo':
        return ''.join(x for x in texto if x.isdigit())==valor
    return texto.strip()==valor


def inicio_confirmado(h,info,classe):
    if info.caret!=h:
        return False
    if 0<=info.rect.left<=3:
        return True
    if classe not in ('EDIT','TEDIT','TMASKEDIT','TDBEDIT'):
        return False
    # Campos com margem interna podem ter o cursor inicial além do pixel 3.
    import ctypes as c
    from ctypes import wintypes as w
    enviar=c.WinDLL('user32').SendMessageTimeoutW
    enviar.argtypes=[w.HWND,w.UINT,w.WPARAM,w.LPARAM,w.UINT,w.UINT,c.POINTER(c.c_size_t)]
    enviar.restype=w.LPARAM
    a,b=c.c_uint(1),c.c_uint(1)
    retorno=c.c_size_t()
    return bool(enviar(h,0xB0,c.addressof(a),c.addressof(b),2,60,c.byref(retorno))
                and a.value==b.value==0)


def foco_mdi(pagina,pai):
    import win32gui as w
    try:
        raiz=w.GetAncestor(pagina,2)
        return bool(pai and raiz and raiz==w.GetForegroundWindow()
                    and 'MDICLIENT' in w.GetClassName(pai).upper()
                    and w.IsWindowEnabled(pagina) and w.IsWindowVisible(pagina)
                    and w.SendMessageTimeout(pai,0x229,0,0,2,60)[1]==pagina
                    and raiz==w.GetForegroundWindow())
    except (OSError,AttributeError,TypeError,IndexError):
        return False


def autos_em_foco(hwnd, pai):
    """Só dispensa reativação quando os autos já recebem comandos."""
    import win32gui as w
    try:
        raiz = w.GetAncestor(hwnd, 2)
        if not raiz or not w.IsWindowEnabled(raiz) or not foco_mdi(hwnd, pai):
            return False
        x, y, direita, baixo = w.GetWindowRect(hwnd)
        ponto = (x + min(200, (direita-x)//2), y+12)
        sobre = w.WindowFromPoint(ponto)
        if baixo <= y+12 or direita <= x or not sobre or (sobre != hwnd and not w.IsChild(hwnd, sobre)):
            return False
        import win32process
        import ctypes
        from ctypes import wintypes
        class Info(ctypes.Structure):
            _fields_ = [('cbSize', wintypes.DWORD), ('flags', wintypes.DWORD),
                        ('active', wintypes.HWND), ('focus', wintypes.HWND),
                        ('resto', wintypes.HWND * 4), ('rect', wintypes.RECT)]
        info = Info()
        info.cbSize = ctypes.sizeof(info)
        thread = win32process.GetWindowThreadProcessId(hwnd)[0]
        return bool(thread and ctypes.windll.user32.GetGUIThreadInfo(thread, ctypes.byref(info))
                    and info.active == raiz and info.flags in (0, 1)  # GUITHREADINFO permite somente o cursor piscando
                    and (info.focus == hwnd or (info.focus and w.IsChild(hwnd, info.focus)))
                    and w.GetForegroundWindow() == raiz)
    except Exception:
        return False
