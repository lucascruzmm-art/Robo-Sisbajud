"""Cria apenas uma árvore local de teste; não acessa o SAJ real."""
import sys,ctypes,importlib.util
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import Mock
if sys.platform != 'win32':
 print('IGNORADO: teste de controle nativo requer Windows.')
 raise SystemExit(0)
import win32gui
from ctypes import wintypes as w
class ICC(ctypes.Structure): _fields_=[('size',w.DWORD),('flags',w.DWORD)]
icc=ICC(ctypes.sizeof(ICC),2);ctypes.windll.comctl32.InitCommonControlsEx(ctypes.byref(icc))
class ITEM(ctypes.Structure):
 _fields_=[('mask',w.UINT),('hItem',ctypes.c_void_p),('state',w.UINT),('stateMask',w.UINT),('pszText',w.LPWSTR),('cchTextMax',ctypes.c_int),('iImage',ctypes.c_int),('iSelectedImage',ctypes.c_int),('cChildren',ctypes.c_int),('lParam',ctypes.c_ssize_t)]
class INSERT(ctypes.Structure):_fields_=[('hParent',ctypes.c_void_p),('hAfter',ctypes.c_void_p),('item',ITEM)]
api=ctypes.windll.user32.SendMessageW;api.argtypes=[w.HWND,w.UINT,ctypes.c_size_t,ctypes.c_ssize_t];api.restype=ctypes.c_ssize_t

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import conferencia_sigilo as c
root=win32gui.CreateWindowEx(0,'STATIC','Ensaio',0x10CF0000,10,10,600,500,0,0,0,None)
try:
 tree=win32gui.CreateWindowEx(0,'SysTreeView32','',0x50010007,10,10,300,400,root,0,0,None)
 def inserir(pai,texto):
  buf=ctypes.create_unicode_buffer(texto);item=ITEM();item.mask=1;item.pszText=ctypes.cast(buf,w.LPWSTR);item.cchTextMax=len(buf)
  ins=INSERT();ins.hParent=pai;ins.hAfter=ctypes.c_void_p(-65534);ins.item=item
  result=int(api(tree,0x1132,0,ctypes.addressof(ins)));assert result
  return result

 raiz=inserir(ctypes.c_void_p(-65536),'1500018-07.2019.8.26.0090')
 inserir(inserir(raiz,'Decisão'),'Página 1')
 motor=NS(verificar=Mock())
 numero='15000180720198260090'
 leitura=c.nativo(motor,tree,numero)
 assert isinstance(leitura,tuple),leitura
 assert c.nativo(motor,tree,'0'*20) is None
 inserir(raiz,'Peças sigilosas')
 assert c.nativo(motor,tree,numero) is True
finally:
 win32gui.DestroyWindow(root)
