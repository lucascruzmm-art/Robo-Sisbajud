"""Janela nativa de ensaio; não abre SAJ nem importa documentos."""
import os,sys,time
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import Mock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import win32gui as w,win32con as c,win32api
import recuperacao_saj as n
wc=w.WNDCLASS();wc.lpszClassName='EnsaioSeletor1448';wc.lpfnWndProc=w.DefWindowProc;wc.hInstance=win32api.GetModuleHandle(None)
w.RegisterClass(wc)
root=w.CreateWindow(wc.lpszClassName,'Sistema de Automação da Justiça - ENSAIO',c.WS_OVERLAPPEDWINDOW|c.WS_VISIBLE,100,100,800,600,0,0,wc.hInstance,None)
page=w.CreateWindow(wc.lpszClassName,'Digitalização de Peças Processuais',c.WS_CHILD|c.WS_VISIBLE,0,0,790,560,root,0,wc.hInstance,None)
selector=w.CreateWindow(wc.lpszClassName,'Escolha o Tipo de Documento a ser Digitalizado',c.WS_CHILD|c.WS_VISIBLE,100,100,450,300,root,0,wc.hInstance,None)
def aguardar(s):
 w.PumpWaitingMessages();time.sleep(s)
m=NS(autos_hwnd=page,observador=NS(pid_saj=os.getpid()),supervisor=NS(leitor=NS(pid=os.getpid()),registrar=Mock()),verificar=lambda:None,aguardar=aguardar,log=print)
try:
 w.SetForegroundWindow(root);aguardar(.1)
 assert n.fechar_escolha_documento(m)
 assert not w.IsWindow(selector) or not w.IsWindowVisible(selector)
 assert w.IsWindow(root) and w.IsWindow(page)
 assert not n.fechar_escolha_documento(m)
 print('Seletor filho fechado; página documental e moldura principal preservadas.')
finally:
 if w.IsWindow(root):w.DestroyWindow(root)
