import sys,unittest
from types import SimpleNamespace as NS
from unittest.mock import Mock,patch
from collections import namedtuple
from test_consulta_fluxo_textual import c,Box

class Original:
 def campo_processo(self):
  self.buscas_completas+=1
  return 'completa',(50,100)

class Motor(c.ConsultaConferida,Original):
 pass

class Rapido(unittest.TestCase):
 def preparar(self):
  x=Motor();x.buscas_completas=0;x.log=Mock()
  x.pg=NS(size=lambda:(1000,700))
  x.api_consulta=NS(ParadaSolicitada=type('Parada',(RuntimeError,),{}),
      janela_saj_no_ponto=Mock(return_value=NS(handle=7)),
      carregar_referencia=Mock(return_value=NS(height=12)),
      normalizar_regiao=lambda area,tamanho:area)
  x.regiao_janela=Mock(return_value=(0,0,1000,700))
  x.leitor=NS(conferir=Mock(return_value=(7,42)),visivel=Mock(return_value=True))
  x.leitor_consulta=lambda:x.leitor
  x.localizar=Mock(side_effect=[Box(200,80,80,20),Box(40,110,50,12)])
  return x
 def test_tela_pronta_usa_busca_imediata(self):
  x=self.preparar()
  with patch.dict(sys.modules,pyscreeze=NS(Box=Box)):
   resultado=x.campo_processo()
  self.assertEqual(resultado,(None,(65,130)))
  self.assertEqual(x.buscas_completas,0)
  self.assertTrue(all(ch.kwargs['tempo']==0 for ch in x.localizar.call_args_list))
 def test_sem_aba_usa_procedimento_completo(self):
  x=self.preparar();x.localizar.side_effect=[None]
  self.assertEqual(x.campo_processo()[0],'completa')
  self.assertEqual(x.buscas_completas,1)
 def test_janela_mudou_nao_reaproveita_ponto(self):
  x=self.preparar();x.leitor.conferir.side_effect=[(7,42),(8,99)]
  with patch.dict(sys.modules,pyscreeze=NS(Box=Box)):
   self.assertEqual(x.campo_processo()[0],'completa')
  self.assertEqual(x.buscas_completas,1)
 def test_campo_encoberto_usa_busca_completa(self):
  x=self.preparar();x.leitor.visivel.return_value=False
  self.assertEqual(x.campo_processo()[0],'completa')
 def test_parada_manual_prevalece(self):
  x=self.preparar();x.localizar.side_effect=x.api_consulta.ParadaSolicitada()
  with self.assertRaises(x.api_consulta.ParadaSolicitada):x.campo_processo()
if __name__=='__main__':unittest.main()
