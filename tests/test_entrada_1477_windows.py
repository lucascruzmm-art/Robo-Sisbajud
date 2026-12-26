"""Campo EDIT local e área de transferência da sessão de testes isolada."""
import sys, tkinter as tk
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import win32gui as w, win32con as c, win32clipboard as cb
from unittest.mock import patch
import entrada_processo as ep
from types import SimpleNamespace
r=tk.Tk()
try:
    r.geometry('400x180+100+100');r.update();r.focus_force();r.update()
    pagina=r.winfo_id()
    h=w.CreateWindowEx(0,'EDIT','',c.WS_CHILD|c.WS_VISIBLE|c.WS_BORDER,5,5,300,35,pagina,0,0,None)
    w.SetFocus(h);r.update()
    x,y,_,_=w.GetWindowRect(h)
    numero='15000010020258260090'
    def digitar(valor,interval):
        for ch in valor:w.SendMessage(h,c.WM_CHAR,ord(ch),0)
    def colar(*args):
        assert args==('ctrl','v')
        w.SendMessage(h,c.WM_PASTE,0,0)
    m=SimpleNamespace(_ponto_juntada=(x+8,y+8),pg=SimpleNamespace(hotkey=colar,write=digitar),
      verificar=r.update,aguardar=lambda s:r.update(),log=print,tecla=lambda *a,**k:None,
      limpar_para_proximo=lambda:w.SetWindowText(h,''),clicar_campo_processo=lambda:w.SetFocus(h))
    with patch.object(ep.nav,'localizar_pagina',return_value=pagina):
        assert ep.campo(m,m._ponto_juntada)==h
        ep.preencher(m,numero,lambda p:r.update())
        assert ep.campos_autos.texto_nativo(h)==numero
        w.SetWindowText(h,'')
        m.pg.write=lambda *a,**k:None
        assert ep.colar(m,numero,lambda:ep.campo(m,m._ponto_juntada)==h)
        assert ep.campos_autos.texto_nativo(h)==numero
        w.SetWindowText(h,'')
        ep.preencher(m,numero,lambda p:r.update())
        assert ep.campos_autos.texto_nativo(h)==numero
finally:r.destroy()
