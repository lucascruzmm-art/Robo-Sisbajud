from unittest.mock import Mock
from test_cadastro_cortado_1425 import Cadastro

class Espera(Cadastro):
 def preparar(self):
  x=self.x;x.saj_em_primeiro_plano=Mock(return_value=True)
  x.cursor_salvamento_ocupado=Mock(return_value=False)
  return x
 def test_libera_imediatamente_quando_pronto(self):
  x=self.preparar();x.aguardar_processamento_envio()
  self.assertLess(self.clock,.3)
 def test_espera_so_enquanto_ocupado(self):
  x=self.preparar();x.cursor_salvamento_ocupado.side_effect=lambda:self.clock<1
  x.aguardar_processamento_envio()
  self.assertGreaterEqual(self.clock,1)
  self.assertLess(self.clock,1.3)
 def test_teto_25_segundos_no_modo_de_teste(self):
  x=self.preparar();x.cursor_salvamento_ocupado.return_value=True
  x.aguardar_processamento_envio()
  self.assertAlmostEqual(self.clock,2.5)
