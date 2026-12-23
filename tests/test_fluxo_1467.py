import unittest
from types import SimpleNamespace as NS
from fluxo_observacao import pausa
class Tempos(unittest.TestCase):
 def test_editor(self):
  x=NS(_consulta_observacao=True)
  for chave in ['obs_limpar','obs_confirmar','obs_editar','obs_fechar']:
   self.assertTrue(0<pausa(x,chave,1)<1)
   self.assertEqual(pausa(x,chave,0),0)
   self.assertEqual(pausa(NS(),chave,1),1)
 def test_preservar(self):
  for chave in ['obs_nova','obs_salvar','obs_fluxo']:
   self.assertEqual(pausa(NS(_consulta_observacao=True),chave,1),1)
