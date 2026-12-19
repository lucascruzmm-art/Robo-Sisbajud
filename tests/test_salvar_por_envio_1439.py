import unittest
from unittest.mock import Mock
from types import SimpleNamespace as NS
from test_cadastro_cortado_1425 import Cadastro,m

class Envio(Cadastro):
 def preparar(self):
  x=self.x;x._salvar_por_envio=True;x.integrador=NS(_acao_gravacao_incerta='peticoes')
  x.protocolo=Mock(return_value='protocolo');x.estado_sigilo=Mock(return_value=(False,None))
  x.clicar=Mock();x.aguardar_saj_apos_salvar=Mock();x.aguardar_processamento_envio=Mock()
  return x
 def test_envia_save_sem_aguardar_estado(self):
  x=self.preparar();x.salvar('protocolo')
  x.clicar.assert_called_once_with('salvar',pausa=.1)
  x.aguardar_saj_apos_salvar.assert_not_called()
  x.aguardar_processamento_envio.assert_called_once()
  self.assertTrue(x._salvamento_confirmado)
  self.assertIsNone(x.integrador._acao_gravacao_incerta)
 def test_comando_com_erro_nao_confirma(self):
  x=self.preparar();x.clicar.side_effect=RuntimeError('falha no envio')
  with self.assertRaisesRegex(RuntimeError,'falha no envio'):x.salvar('protocolo')
  self.assertFalse(getattr(x,'_salvamento_confirmado',False))
  self.assertEqual(x.integrador._acao_gravacao_incerta,'peticoes')
if __name__=='__main__':unittest.main()
