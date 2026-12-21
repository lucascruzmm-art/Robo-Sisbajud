import sys,unittest,tempfile
from pathlib import Path
from unittest.mock import Mock,patch
from types import SimpleNamespace as NS
sys.path.insert(0,str(Path(__file__).resolve().parent))
import test_proximo_autos_1422 as a
import importador_resiliente as i
m=a.m
class Integracao(unittest.TestCase):
 def test_falha_antes_envio_nao_vira_importacao_incerta(self):
  x=object.__new__(m.MotorIntegrado);x.etapa=x.verificar=x.log=x.clicar=x.preencher_codigo_documento=Mock()
  with tempfile.NamedTemporaryFile(suffix='.pdf') as pdf,patch.object(m.navegacao,'localizar_pagina',return_value=7),patch.object(m.navegacao,'conferir_pagina'),patch.object(m.principal,'importar_pdf',side_effect=i.ImportacaoNaoEnviada('foco',9,42)):
   with self.assertRaises(i.ImportacaoNaoEnviada):x.juntar_pdf({'codigo':'938','pdf':pdf.name,'processo':'1500018-07.2019.8.26.0090'})
  self.assertFalse(x._juntada_iniciada);self.assertIsNone(x._juntada_pendente);self.assertEqual(x._importador_sem_envio,(9,42))
 def test_fase_de_cancelamento_antes_primeira_conferencia_da_recuperacao(self):
  x=object.__new__(m.MotorIntegrado);x._importador_sem_envio=(9,42);x.fase='importar o PDF correspondente'
  x.supervisor=NS(recuperando=False,recuperou=Mock(),conexao_desde=None)
  x.etapa=lambda fase:setattr(x,'fase',fase)
  def verificar():self.assertEqual(x.fase,'cancelar importador sem envio de PDF')
  x.verificar=Mock(side_effect=verificar);x.reconstruir_navegacao=Mock()
  x.recuperar_apos_erro();x.reconstruir_navegacao.assert_called_once();self.assertFalse(x.supervisor.recuperando)
if __name__=='__main__':unittest.main()
