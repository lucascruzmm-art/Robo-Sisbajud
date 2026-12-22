import sys,unittest
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import Mock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import controle_execucao as c
sys.path.insert(0,str(Path(__file__).resolve().parent))
from test_controle_execucao import Preparacao

class Confirmacao(unittest.TestCase):
 def setUp(self):
  self.api=NS(ttk=NS(),messagebox=Mock());self.api.messagebox.askyesno.return_value=True
  class Base:
   def iniciar(app,lote,retomar=False):app.chamados.append((lote,retomar,getattr(app,'_reinicio_lote_confirmado',False)))
  cls=c.criar_aplicativo(Base,{'tk':NS(),'principal':self.api})
  self.x=object.__new__(cls);self.x._controle_pronto=True;self.x.executando=False;self.x.parar=NS(estado='INATIVO');self.x._controle_pedido=None;self.x.root='raiz';self.x.estado=Mock();self.x.chamados=[]
 def test_confirmar_inicia_do_inicio_e_limpa_flag_apos_preparacao(self):
  self.x.iniciar(True);self.assertEqual(self.x.chamados,[(True,False,True)]);self.assertFalse(self.x._reinicio_lote_confirmado);self.api.messagebox.askyesno.assert_called_once()
 def test_nao_nao_inicia_nem_muda_retomada(self):
  self.api.messagebox.askyesno.return_value=False;self.x.parar.estado='PAUSADO';self.x._controle_pedido=['pendente']
  self.x.iniciar(True);self.assertFalse(self.x.chamados);self.assertEqual(self.x.parar.estado,'PAUSADO');self.assertEqual(self.x._controle_pedido,['pendente'])
 def test_continuar_nao_pergunta_reinicio(self):
  self.x.iniciar(True,True);self.assertEqual(self.x.chamados,[(True,True,False)]);self.api.messagebox.askyesno.assert_not_called()
 def test_selecao_nao_pergunta_reinicio(self):
  self.x.iniciar(False);self.assertEqual(self.x.chamados,[(False,False,False)]);self.api.messagebox.askyesno.assert_not_called()
 def test_cada_novo_lote_pergunta(self):
  self.x.iniciar(True);self.x.iniciar(True);self.assertEqual(self.api.messagebox.askyesno.call_count,2)
 def test_em_execucao_nao_inicia_outro(self):
  self.x.executando=True;self.x.iniciar(True);self.assertFalse(self.x.chamados);self.api.messagebox.askyesno.assert_not_called()
 def test_reinicio_confirmado_pode_sair_do_estado_pausado(self):
  self.x.parar.estado='PAUSADO';self.x.iniciar(True);self.assertEqual(self.x.chamados,[(True,False,True)])

class Lista(Preparacao):
 def test_lote_confirmado_inclui_primeiras_linhas_com_historico(self):
  self.app._reinicio_lote_confirmado=True;self.app.tabela.get_children.return_value=['2','3']
  self.principal.ler_historico.return_value={p['processo'] for p in self.app.registros.values()}
  tarefas,_=self.metodo(self.app,True,False,('juntada',))
  self.assertEqual([i for i,r in tarefas],['2','3']);self.principal.ler_historico.assert_not_called();self.principal.messagebox.askyesno.assert_not_called()
if __name__=='__main__':unittest.main()
