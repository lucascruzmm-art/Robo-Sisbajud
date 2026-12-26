"""Leitura de foco sem modificar a assinatura global compartilhada de user32."""
import ctypes as c
from ctypes import wintypes as w
from functools import lru_cache


class GUITHREADINFO(c.Structure):
    _fields_ = [('size', w.DWORD), ('flags', w.DWORD), ('active', w.HWND),
                ('focus', w.HWND), ('capture', w.HWND), ('menu', w.HWND),
                ('move', w.HWND), ('caret', w.HWND), ('rect', w.RECT)]


@lru_cache(maxsize=1)
def _leitor():
    # O acesso por índice cria um ponteiro de função privado no Windows.
    user = c.windll.user32
    ler = user['GetGUIThreadInfo'] if isinstance(user, c.CDLL) else user.GetGUIThreadInfo
    ler.argtypes = [w.DWORD, c.POINTER(GUITHREADINFO)]
    ler.restype = w.BOOL
    return ler


def ler_foco(thread=0):
    info = GUITHREADINFO()
    info.size = c.sizeof(info)
    if _leitor()(thread, c.byref(info)):
        return info
    return None
