import sys,unittest
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import Mock,patch
sys.path.insert(0,str(Path(__file__).resolve().parent))
import test_atalhos_saj as f
import atalhos_saj as a
import juntada_pendente as j
class Envio(unittest.TestCase):
 def setUp(self):f.Alternativas.setUp(self)
 def test_clique_retorna_antes_pausa_posterior_falhar(self):
  ordem=[];self.m.pg.click.side_effect=lambda *a:ordem.append('entrada')
  self.m.aguardar.side_effect=RuntimeError('contexto posterior')
  with self.assertRaisesRegex(RuntimeError,'contexto posterior'):
   a.acionar(self.m,'Salvar',10,lambda:self.box,depois=lambda via:ordem.append('retorno '+via))
  self.assertEqual(ordem,['entrada','retorno clique'])
 def test_atalho_retorna_antes_pausa_posterior_falhar(self):
  depois=Mock();self.m.aguardar.side_effect=RuntimeError('contexto posterior')
  with self.assertRaisesRegex(RuntimeError,'contexto posterior'):a.acionar(self.m,'Salvar',10,lambda:None,depois=depois)
  depois.assert_called_once_with('atalho');self.m.pg.hotkey.assert_called_once_with('alt','s')
 def test_erro_no_envio_nao_dispara_retorno(self):
  depois=Mock();self.m.pg.click.side_effect=RuntimeError('falha no envio')
  with self.assertRaises(a.EnvioIncerto):a.acionar(self.m,'Salvar',10,lambda:self.box,depois=depois)
  depois.assert_not_called()
 def test_contexto_anterior_nao_dispara_retorno(self):
  depois=Mock();self.w.ativo=20
  with self.assertRaises(RuntimeError):a.acionar(self.m,'Salvar',10,lambda:self.box,depois=depois)
  depois.assert_not_called();self.m.pg.click.assert_not_called()
 def test_recuperacao_assume_apos_envio_sem_reler_contexto_botao(self):
  r={'processo':'1','pdf':'arquivo.pdf','codigo':'938'}
  motor=NS(_juntada_pendente=dict(r,importado=True,pagina=7,envio_concluido=True),verificar=Mock(),log=Mock())
  proibido=Mock(side_effect=AssertionError('Não reler interface após envio concluído'))
  detalhe=j.concluir(motor,r,proibido,proibido,proibido)
  self.assertIn('salvamento assumido após envio',detalhe);self.assertIsNone(motor._juntada_pendente);proibido.assert_not_called()
if __name__=='__main__':unittest.main()
