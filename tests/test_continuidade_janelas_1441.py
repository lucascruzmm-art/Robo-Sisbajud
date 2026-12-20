from unittest.mock import Mock,patch
from types import SimpleNamespace as NS
import sys
from test_cadastro_cortado_1425 import Cadastro,m
from test_recuperacao_digital_1433 import Rota
import test_saj_continuidade as base

class CadastroFecha(Cadastro):
 def test_segundo_alt_f_fecha_mesmo_cadastro(self):
  tentativas=[]
  def atalho(*a):
   tentativas.append(a)
   if len(tentativas)==2:self.aberto=False
  self.x.pg.hotkey.side_effect=atalho
  self.x.clicar('fechar')
  self.assertEqual(tentativas,[('alt','f'),('alt','f')])
  self.assertFalse(self.aberto)
  self.x.integrador.atualizar_processo_apos_peticoes.assert_not_called()

class Recuperacao(Rota):
 def test_identidade_perdida_requer_reconsulta_em_vez_de_leitura_repetida(self):
  x=self.preparar();x._origem_documentos=None
  x.reconstruir_navegacao()
  self.assertFalse(x._digitalizacao_recuperada)
  self.assertFalse(x._processo_documental_preservado)
  self.assertEqual(x.concluidas,['juntada'])
  x.garantir_fluxo.assert_not_called()
 def test_foco_retorna_antes_de_fechar_digitalizacao(self):
  x=self.preparar();x._liberacao_concluida_aguarda_limpeza=True
  passos=[];aberta=[True]
  def fechar(*a,**kw):passos.append('fechar');aberta[0]=False
  with patch.dict(sys.modules,win32gui=NS(IsWindow=lambda h:True,IsWindowVisible=lambda h:aberta[0])),patch.object(base.m.navegacao,'retornar_autos_apos_liberacao',side_effect=lambda x:passos.append('retorno')),patch('atalhos_saj.acionar',side_effect=fechar):
   base.m.MotorIntegrado.fechar_digitalizacao(x)
  self.assertEqual(passos,['retorno','fechar'])
  self.assertEqual(x.concluidas,['juntada'])
