"""Ensaio nativo de cabeçalho e Salvar; sem SAJ ou importação real."""
import sys,os,time,tkinter as tk
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import Mock
import win32gui as w,win32con as c,win32api
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import juntada_pendente as j
import recuperacao_saj as n
root=tk.Tk();root.title('Digitalização de Peças Processuais — ENSAIO');root.state('normal');root.geometry('700x450+200+150');root.update();root.focus_force();root.update()
page=w.GetAncestor(root.winfo_id(),2);client=root.winfo_id()
def aguardar(s):
 limite=time.monotonic()+s
 while time.monotonic()<limite:root.update();time.sleep(.01)
try:
 cab=w.CreateWindowEx(0,'STATIC','Peças aguardando liberação',c.WS_CHILD|c.WS_VISIBLE,4,230,230,20,client,0,0,None)
 salvar=w.CreateWindowEx(0,'BUTTON','Salvar',c.WS_CHILD|c.WS_VISIBLE,4,380,70,24,client,0,0,None)
 aguardar(.1)
 registro={'processo':'1500018-07.2019.8.26.0090','pdf':'ensaio.pdf','codigo':'938'}
 m=NS(_juntada_pendente=dict(registro,pagina=page,importado=True,salvar_enviado=False),_juntada_iniciada=True,verificar=lambda:None,aguardar=aguardar,log=print,etapa=print)
 m.localizar=Mock(side_effect=AssertionError('O texto nativo deve dispensar a imagem.'))
 def clicar(chave,pausa):
  assert chave=='salvar';w.EnableWindow(salvar,False)
  w.EnableWindow(page,False);root.after(800,lambda:w.EnableWindow(page,True));aguardar(pausa)
 m.clicar=Mock(side_effect=clicar)
 confirmado=[]
 def conferir(motor,pagina):
  if not w.IsWindowEnabled(pagina):confirmado.append('ocupado')
  return n.conferir_pagina(motor,pagina)
 detalhe=j.concluir(m,registro,lambda *a:page,conferir,lambda *a:(salvar,None,bool(w.IsWindowEnabled(salvar))))
 assert 'juntado e salvo' in detalhe and m._juntada_pendente is None
 m.clicar.assert_called_once_with('salvar',pausa=.5);m.localizar.assert_not_called()
 assert w.IsWindow(page) and not w.IsWindowEnabled(salvar)
 assert not confirmado,'Não conferir contexto/estado após Salvar retornar sem erro no modo autorizado.'
 print('PASSOU: texto nativo reconhecido; Salvar enviado uma vez; estado inativo lido; página preservada.')
finally:root.destroy()
