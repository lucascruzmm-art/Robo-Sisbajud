"""Importador filho nativo: moldura ativa, Abrir e Alt+A sem foco no Edit."""
import sys,time,tkinter as tk
from pathlib import Path
from unittest.mock import Mock
import win32gui as w,win32con as c,win32api
from pywinauto import Desktop
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import importador_resiliente as i
root=tk.Tk();root.title('Sistema de Automação da Justiça — ENSAIO');root.state('normal');root.geometry('900x650+100+80');root.update();root.focus_force();root.update()
client=root.winfo_id();raiz=w.GetAncestor(client,2);pressionados=[]
def wnd(h,msg,wp,lp):
 if msg==c.WM_COMMAND and (wp&0xffff)==1:pressionados.append('abrir')
 return w.DefWindowProc(h,msg,wp,lp)
wc=w.WNDCLASS();wc.lpszClassName='EnsaioImportador1453';wc.lpfnWndProc=wnd;wc.hInstance=win32api.GetModuleHandle(None);w.RegisterClass(wc)
def aguardar(s):
 limite=time.monotonic()+s
 while time.monotonic()<limite:root.update();time.sleep(.01)
try:
 h=w.CreateWindow(wc.lpszClassName,'Importar arquivo',c.WS_CHILD|c.WS_VISIBLE,80,70,650,440,client,0,wc.hInstance,None)
 edit=w.CreateWindowEx(0,'EDIT','arquivo.pdf',c.WS_CHILD|c.WS_VISIBLE|c.WS_BORDER,100,340,350,24,h,1148,wc.hInstance,None)
 abrir=w.CreateWindowEx(0,'BUTTON','&Abrir',c.WS_CHILD|c.WS_VISIBLE,480,340,100,26,h,1,wc.hInstance,None)
 aguardar(.15)
 janela=Desktop(backend='win32').window(handle=h).wrapper_object();campo=Desktop(backend='win32').window(handle=edit).wrapper_object()
 # O foco do campo não participa da decisão de abertura.
 campo.has_focus=Mock(side_effect=AssertionError('Não exigir foco no Edit.'))
 import os
 def preparar(atual,marcar):
  assert atual.handle==h
  assert i.confirmar(atual,campo,'arquivo.pdf',lambda:None,aguardar,print,marcar)=='botao'
 i.recuperar_abertura(Desktop(backend='win32'),(h,os.getpid()),preparar,lambda:None,aguardar,print,ValueError)
 aguardar(.2);assert pressionados==['abrir'],pressionados
 w.ShowWindow(abrir,c.SW_HIDE);root.focus_force();aguardar(.1)
 enviar=janela.type_keys;janela.type_keys=Mock(wraps=enviar)
 assert i.confirmar(janela,campo,'arquivo.pdf',lambda:None,aguardar,print)=='atalho'
 janela.type_keys.assert_called_once_with('%a',set_foreground=False)
 campo.has_focus.assert_not_called()
 print('PASSOU: moldura ativa aceita; botão Abrir e Alt+A enviados sem exigir foco no Edit.')
finally:root.destroy()
