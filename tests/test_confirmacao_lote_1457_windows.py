"""Confirmação modal real: Não cancela; Sim prepara reinício, sem executar robôs."""
import sys,os,time,tkinter as tk
from tkinter import messagebox
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import Mock
import win32gui as w,win32process as p
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import controle_execucao as c
root=tk.Tk();root.title('Ensaio de confirmação do lote');root.state('normal');root.geometry('450x180+200+150');root.update();root.focus_force();root.update()
class Base:
 def iniciar(self,lote,retomar=False):self.chamados.append((lote,retomar,self._reinicio_lote_confirmado))
classe=c.criar_aplicativo(Base,{'tk':tk,'principal':NS(ttk=NS(),messagebox=messagebox)})
a=object.__new__(classe);a.root=root;a._controle_pronto=True;a.executando=False;a.parar=NS(estado='INATIVO');a._controle_pedido=None;a.estado=Mock();a.chamados=[]
erros=[]
def responder(id_botao,limite):
 encontrados=[]
 def ler(h,_):
  if w.IsWindowVisible(h) and w.GetWindowText(h)=='Iniciar lote desde o início' and p.GetWindowThreadProcessId(h)[1]==os.getpid():encontrados.append(h)
 w.EnumWindows(ler,None)
 if len(encontrados)==1:
  botao=w.GetDlgItem(encontrados[0],id_botao)
  if botao:w.PostMessage(botao,0x00F5,0,0);return
 if time.monotonic()>limite:
  erros.append('Diálogo não reconhecido');root.destroy();return
 root.after(100,lambda:responder(id_botao,limite))
try:
 root.after(150,lambda:responder(7,time.monotonic()+5));a.iniciar(True)
 assert not erros and not a.chamados
 root.after(150,lambda:responder(6,time.monotonic()+5));a.iniciar(True)
 assert not erros and a.chamados==[(True,False,True)]
 assert a._reinicio_lote_confirmado is False
 print('PASSOU: diálogo nativo confirmou reinício por Sim e cancelou por Não; nenhum robô executado.')
finally:
 try:root.destroy()
 except tk.TclError:pass
