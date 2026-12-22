"""Abertura real: maximizada, funções limpas e preferências operacionais mantidas."""
import sys,tkinter as tk,importlib.machinery,importlib.util,time
from pathlib import Path
from unittest.mock import patch
import win32gui as w
b=Path(__file__).resolve().parents[1];sys.path.insert(0,str(b))
loader=importlib.machinery.SourceFileLoader('abertura1458',str(b/'robosisbajud_integrado_5func_v1.PY'));spec=importlib.util.spec_from_loader(loader.name,loader);m=importlib.util.module_from_spec(spec);loader.exec_module(m)
r=tk.Tk();erros=[];r.report_callback_exception=lambda *e:erros.append(e)
try:
 with patch('atualizacoes.iniciar'):a=m.AplicativoVisual(r)
 for _ in range(20):r.update();time.sleep(.03)
 assert r.state()=='zoomed',r.state()
 h=w.GetAncestor(r.winfo_id(),2);assert w.GetWindowPlacement(h)[1]==3
 def valores(grupo):
  for v in grupo.values():
   if isinstance(v,dict):yield from valores(v)
   else:yield v.get()
 for nome in ('acoes_vars','sisbajud_vars','subopcoes_vars','grupos_vars','desdobrar_opcoes_vars'):assert not any(valores(getattr(a,nome))),nome
 assert not a.consulta_relacionamento.get() and not a.consulta_nome.get()
 assert a.inicio.get() and a.ignorar_erros_var.get()
 a.caixas_acoes_interface['juntada'].invoke();r.update();assert a.acoes_vars['juntada'].get()
 assert r.state()=='zoomed' and not erros,erros
 print('PASSOU: janela maximizada, funções e subfunções desmarcadas; opção operacional preservada e seleção manual funcional.')
finally:r.destroy()
