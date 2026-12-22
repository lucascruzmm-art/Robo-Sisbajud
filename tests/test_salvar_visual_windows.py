"""Botão desenhado branco/cinza com leituras nativa e UIA indisponíveis."""
import os,sys,time,tkinter as tk
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import Mock,patch
import win32gui,pyautogui as pg
from pyscreeze import Box
sys.path.insert(0,str(Path(__file__).resolve().parent))
from test_cadastro_cortado_1425 import m,c

root=tk.Tk()
root.title('Cadastro de Petições Intermediárias e Incidentes Processuais')
root.state('normal');root.geometry('850x620+20+20')
root.configure(bg='#eeeeee')
rodape=tk.Frame(root,bg='#2d2d2d',height=26)
rodape.pack(side='bottom',fill='x')
botao=tk.Label(rodape,text='Salvar',fg='#f5f5f5',bg='#2d2d2d',font=('Arial',11))
botao.pack(side='left',padx=6,pady=3)
cliques=[]
def salvar(event):
 cliques.append(time.monotonic())
 botao.configure(fg='#7d7d7d')
botao.bind('<Button-1>',salvar)
def aguardar(t):
 fim=time.monotonic()+t
 while time.monotonic()<fim:
  root.update();time.sleep(.005)
try:
 root.update();root.focus_force();aguardar(.2)
 caixa=Box(botao.winfo_rootx(),botao.winfo_rooty(),botao.winfo_width(),botao.winfo_height())
 pagina=win32gui.GetAncestor(root.winfo_id(),2)
 x=object.__new__(m.PeticoesIntegradas)
 x.pg=pg;x.pid=os.getpid();x.contexto=Mock(return_value=pagina)
 x.localizar_cadastro_nativo=Mock(return_value=pagina)
 x.processo_confirmado=True;x.linha=Mock(return_value='PET1')
 x.protocolo=Mock(return_value='protocolo');x.estado_sigilo=Mock(return_value=(False,None))
 x.integrador=NS();x.aguardar=aguardar;x.verificar=root.update;x.log=Mock()
 pg.moveTo(950,700)
 with patch.object(c,'botao',return_value=None),patch.object(c,'salvar_acessivel',return_value=None),patch.object(m.peticoes.Motor,'localizar',return_value=caixa):
  x.salvar('protocolo')
 assert len(cliques)==1
 assert x._salvar_inativo_confirmado and x._salvamento_confirmado
 assert x.integrador._acao_gravacao_incerta is None
 assert time.monotonic()-cliques[0]<3,'Confirmação visual demorou mais que o limite do teste'
 print('PASSOU: Salvar desenhado mudou de branco para cinza por clique real, confirmado pela imagem sem controle nativo/UIA e sem espera fixa de 3 segundos.')
finally:
 root.destroy()
