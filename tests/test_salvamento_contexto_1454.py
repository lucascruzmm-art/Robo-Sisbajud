import sys,unittest
from pathlib import Path
from unittest.mock import Mock,patch
sys.path.insert(0,str(Path(__file__).resolve().parent))
from test_juntada_pendente_1451 import Pendente
import saj_continuidade as c
class Contexto(Pendente):
 def test_bloqueio_transitorio_depois_do_envio(self):
  def conferir(*a):
   if self.enviado and self.clock<.9:raise RuntimeError('A página do SAJ está bloqueada ou outra janela está ativa; atalho não enviado.')
  self.conferir.side_effect=conferir
  self.assertIn('juntado e salvo',self.concluir());self.x.clicar.assert_called_once();self.assertLess(self.clock,.9)
 def test_bloqueio_antes_envio_permite_tentar_salvar(self):
  vezes=[0]
  def clicar(*a,**k):
   vezes[0]+=1
   if vezes[0]==1:raise RuntimeError('Outra janela está ativa ou o formulário está bloqueado; atalho não enviado.')
   self.enviado=True
  self.x.clicar.side_effect=clicar
  self.assertIn('juntado e salvo',self.concluir());self.assertEqual(vezes[0],2)
 def test_falha_posterior_nao_reenvia_salvar(self):
  def clicar(*a,**k):
   self.enviado=True;self.x._juntada_pendente['salvar_enviado']=True;self.x._juntada_pendente['envio_concluido']=True
   raise RuntimeError('A página do SAJ está bloqueada ou outra janela está ativa; atalho não enviado.')
  self.x.clicar.side_effect=clicar
  self.assertIn('juntado e salvo',self.concluir());self.x.clicar.assert_called_once()
 def test_botao_ja_inativo_dispensa_novo_comando(self):
  self.enviado=True
  self.assertIn('juntado e salvo',self.concluir());self.x.clicar.assert_not_called()
 def test_parada_posterior_ao_envio_nao_e_absorvida(self):
  class ParadaSolicitada(RuntimeError):pass
  def clicar(*a,**k):
   self.x._juntada_pendente['salvar_enviado']=True
   raise ParadaSolicitada('parar')
  self.x.clicar.side_effect=clicar
  with self.assertRaises(ParadaSolicitada):self.concluir()
 def test_progresso_sem_texto_apenas_na_espera_de_salvamento(self):
  j=c.Janela(7,42,'spForm')
  self.assertTrue(c.esperada(j,'aguardar salvamento da peça importada'))
  self.assertFalse(c.esperada(j,'iniciar ação: Juntar PDF'))
if __name__=='__main__':unittest.main()
