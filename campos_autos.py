"""Reconhecimento do cabeçalho dos Autos, restrito à página já confirmada."""
import re

def contexto(pagina):
    import win32gui as w
    import win32process as p
    ativo=w.GetForegroundWindow()
    return bool(pagina and w.IsWindow(pagina) and ativo and w.IsWindowVisible(pagina)
        and w.IsWindowEnabled(pagina) and w.IsWindowEnabled(w.GetAncestor(pagina,2) or pagina)
        and (w.GetAncestor(ativo,2) or ativo)==(w.GetAncestor(pagina,2) or pagina)
        and p.GetWindowThreadProcessId(ativo)[1]==p.GetWindowThreadProcessId(pagina)[1])

def rotulo_nativo(pagina):
    import win32gui as w
    import win32process as p
    from pyscreeze import Box
    if not contexto(pagina):return None
    e,t,d,b=w.GetWindowRect(pagina);pid=p.GetWindowThreadProcessId(pagina)[1];achados=[]
    def ler(h,_):
        if (not w.IsWindowVisible(h) or p.GetWindowThreadProcessId(h)[1]!=pid
                or w.GetWindowText(h).replace('&','').strip().upper().rstrip(':')!='PROCESSO'):return
        l,y,r,z=w.GetWindowRect(h)
        if not (e<=l<min(d,e+300) and t<=y<min(b,t+220) and 8<=z-y<=40 and 20<=r-l<=300):return
        sobre=w.WindowFromPoint(((l+r)//2,(y+z)//2))
        if (sobre and (sobre==pagina or w.IsChild(pagina,sobre))
                and p.GetWindowThreadProcessId(sobre)[1]==pid):achados.append(Box(l,y,min(40,r-l),z-y))
    w.EnumChildWindows(pagina,ler,None)
    return achados[0] if len(achados)==1 else None

def texto_nativo(h):
    """WM_GETTEXT com prazo, inclusive para controles de outro processo."""
    import ctypes
    from ctypes import wintypes
    user=ctypes.WinDLL('user32',use_last_error=True)
    enviar=user.SendMessageTimeoutW
    enviar.argtypes=[wintypes.HWND,wintypes.UINT,wintypes.WPARAM,wintypes.LPARAM,wintypes.UINT,wintypes.UINT,ctypes.POINTER(ctypes.c_size_t)]
    enviar.restype=wintypes.LPARAM
    buffer=ctypes.create_unicode_buffer(128);resultado=ctypes.c_size_t()
    if not enviar(h,0x000D,len(buffer),ctypes.addressof(buffer),0x0002,250,ctypes.byref(resultado)):
        return None
    return buffer.value

def vazio_nativo(pagina,caixa):
    import win32gui as w
    import win32process as p
    if caixa is None or not contexto(pagina):return None
    h=w.WindowFromPoint((int(caixa.left+caixa.width//2),int(caixa.top+caixa.height//2)))
    if not h or not w.IsChild(pagina,h) or p.GetWindowThreadProcessId(h)[1]!=p.GetWindowThreadProcessId(pagina)[1]:return None
    classe=w.GetClassName(h).upper()
    if 'EDIT' not in classe:return None
    texto=texto_nativo(h)
    if texto is None:return None
    if re.search(r'\d',texto):return False
    # Somente EDIT padrão tem vazio nativo suficiente; controles customizados
    # sem texto exposto exigem a alternativa visual, não equivalem a campo vazio.
    if (classe=='EDIT' or texto.strip()) and re.fullmatch(r'[\s._/()\-]*',texto):return True
    return None
