import unittest,sys
from unittest.mock import Mock,patch
from types import SimpleNamespace as NS
from test_cadastro_cortado_1425 import Cadastro,m

class Fechar(Cadastro):
 def test_aguarda_ocupacao_transitoria_sem_cliques(self):
  w=sys.modules['win32gui'];original=w.IsWindowEnabled
  w.IsWindowEnabled=lambda h:self.clock>=1 if h==2 else original(h)
  self.x.aguardar_cadastro_para_fechar(2)
  self.assertGreaterEqual(self.clock,1)
  self.assertLess(self.clock,1.2)
  self.x.pg.hotkey.assert_not_called()
 def test_contexto_bloqueado_aguarda_antes_de_repetir(self):
  with patch('atalhos_saj.conferir',side_effect=lambda *a,**kw: (_ for _ in ()).throw(RuntimeError('Outra janela está ativa ou o formulário está bloqueado')) if self.clock<1 else 2):
   self.assertTrue(self.x.aguardar_cadastro_para_fechar(2))
  self.assertGreaterEqual(self.clock,1)
 def test_teto_de_espera_preserva_pausa(self):
  self.desabilitado.add(2)
  with self.assertRaisesRegex(RuntimeError,'5 segundos'):
   self.x.aguardar_cadastro_para_fechar(2)
  self.assertAlmostEqual(self.clock,5)
  self.x.pg.hotkey.assert_not_called()
 def test_cadastro_ja_fechou_dispensa_outro_comando(self):
  self.aberto=False
  self.assertFalse(self.x.aguardar_cadastro_para_fechar(2))
  self.x.pg.hotkey.assert_not_called()
 def test_parada_manual_prevalece(self):
  self.x.verificar.side_effect=m.principal.ParadaSolicitada('pausa')
  with self.assertRaises(m.principal.ParadaSolicitada):self.x.aguardar_cadastro_para_fechar(2)
if __name__=='__main__':unittest.main()
