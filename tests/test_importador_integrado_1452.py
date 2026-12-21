import sys,unittest,tempfile
from pathlib import Path
from unittest.mock import Mock,patch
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
if __name__=='__main__':unittest.main()
