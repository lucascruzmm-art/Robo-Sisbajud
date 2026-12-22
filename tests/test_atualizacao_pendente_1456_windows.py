"""Página nativa temporariamente indisponível: esperar sem reiniciar consultas."""
import sys,time,tkinter as tk
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import Mock
import win32gui as w
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import atualizacao_documental as d
import recuperacao_saj as n
root=tk.Tk();root.title('Digitalização de Peças Processuais — ENSAIO');root.state('normal');root.geometry('650x400+200+150');root.update();root.focus_force();root.update()
page=w.GetAncestor(root.winfo_id(),2)
def aguardar(s):
 limite=time.monotonic()+s
 while time.monotonic()<limite:root.update();time.sleep(.01)
x=NS(etapa=print,verificar=lambda:None,log=print,aguardar=aguardar,reativar_documentos_apos_peticoes=Mock())
try:
 w.EnableWindow(page,False);root.after(450,lambda:w.EnableWindow(page,True));inicio=time.monotonic()
 assert d.aguardar(x,page,n.conferir_pagina)==page
 assert time.monotonic()-inicio>=.35
 assert w.IsWindow(page) and w.IsWindowEnabled(page)
 assert x.reativar_documentos_apos_peticoes.call_count>0
 print('PASSOU: mesma página nativa preservada; indisponibilidade transitória aguardada sem reconsulta ou fechamento.')
finally:root.destroy()
