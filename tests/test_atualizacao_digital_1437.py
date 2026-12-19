import unittest
from unittest.mock import Mock,patch
from types import SimpleNamespace as NS
from test_saj_continuidade import Base,m

class Atualizacao(Base):
 def preparar(self):
  x=self.motor;x._origem_documentos='digitalizacao'
  x.limpar_para_proximo=Mock();x.carregar_processo=Mock()
  x.localizar_rotulo_processo=Mock(return_value='rotulo');x.memorizar_autos=Mock()
  x.identificar_arvore_superior=Mock(return_value='arvore');x.tecla=Mock()
  x.concluidas=['juntada'];return x
 def test_limpa_consulta_mesmo_registro_e_reaproveita_pagina(self):
  x=self.preparar();reg={'processo':'1500018-07.2019.8.26.0090'};passos=[]
  x.limpar_para_proximo.side_effect=lambda:passos.append('limpar')
  x.carregar_processo.side_effect=lambda r:passos.append(('consultar',r['processo']))
  with patch.object(m.navegacao,'localizar_pagina',return_value=7),patch.object(m.navegacao,'conferir_pagina'):
   x.atualizar_processo_apos_peticoes(reg)
  self.assertEqual(passos,['limpar',('consultar',reg['processo'])])
  x.tecla.assert_not_called();self.assertEqual(x.concluidas,['juntada'])
  x.memorizar_autos.assert_called_once_with(7,'rotulo')
 def test_limpeza_sem_confirmacao_impede_consulta(self):
  x=self.preparar();x.limpar_para_proximo.side_effect=RuntimeError('ocupado')
  with patch.object(m.navegacao,'localizar_pagina',return_value=7),patch.object(m.navegacao,'conferir_pagina'):
   with self.assertRaisesRegex(RuntimeError,'ocupado'):x.atualizar_processo_apos_peticoes({'processo':'1'})
  x.carregar_processo.assert_not_called();x.tecla.assert_not_called()
if __name__=='__main__':unittest.main()
