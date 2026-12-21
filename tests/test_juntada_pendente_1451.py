import sys,unittest
from types import SimpleNamespace as NS
from unittest.mock import Mock,patch
import juntada_pendente as j

class Pendente(unittest.TestCase):
 def setUp(self):
  self.clock=0.;self.r={'processo':'1500018-07.2019.8.26.0090','pdf':'arquivo.pdf','codigo':'938'}
  self.enviado=False
  self.x=NS(_juntada_pendente=dict(self.r,pagina=7,importado=True,salvar_enviado=False),_juntada_iniciada=True,_acao_gravacao_incerta=None,verificar=Mock(),log=Mock(),etapa=Mock(),clicar=Mock(),aguardar=self.esperar,pausar_indisponibilidade=Mock(side_effect=RuntimeError('pausa')))
  self.x.clicar.side_effect=lambda *a,**k:setattr(self,'enviado',True)
  self.pagina=Mock(return_value=7);self.conferir=Mock();self.comando=Mock(side_effect=lambda *a:(9,None,not self.enviado))
 def esperar(self,t):self.clock+=t
 def concluir(self,via='texto nativo do cabeçalho'):
  with patch.object(j.time,'monotonic',lambda:self.clock),patch.object(j,'reconhecer_painel',return_value=via):return j.concluir(self.x,self.r,self.pagina,self.conferir,self.comando,tempo=1)
 def test_salva_sem_imagem_sem_reimportar(self):
  self.assertIn('juntado e salvo',self.concluir());self.x.clicar.assert_called_once_with('salvar',pausa=.5);self.assertIsNone(self.x._juntada_pendente);self.assertFalse(self.x._juntada_iniciada)
 def test_botao_demora_a_desativar(self):
  self.comando.side_effect=lambda *a:(9,None,self.clock<.8)
  self.concluir();self.assertGreaterEqual(self.clock,.8);self.x.clicar.assert_called_once()
 def test_salvar_permanece_ativo_bloqueia_navegacao(self):
  self.comando.side_effect=None;self.comando.return_value=(9,None,True)
  with self.assertRaisesRegex(RuntimeError,'Salvar continua ativo'):self.concluir()
  with self.assertRaisesRegex(RuntimeError,'pausa'):j.impedir_navegacao(self.x)
  self.x.clicar.assert_called_once()
 def test_sem_painel_nao_salva_nem_limpa(self):
  with self.assertRaisesRegex(RuntimeError,'painel aguardando'):self.concluir(None)
  self.x.clicar.assert_not_called()
  with self.assertRaisesRegex(RuntimeError,'pausa'):j.impedir_navegacao(self.x)
 def test_outro_processo_nao_salva(self):
  self.x._juntada_pendente['processo']='outro'
  with self.assertRaisesRegex(RuntimeError,'importação identificada'):self.concluir()
  self.x.clicar.assert_not_called()
 def test_outra_pagina_nao_salva(self):
  self.pagina.return_value=8
  with self.assertRaisesRegex(RuntimeError,'Digitalização mudou'):self.concluir()
  self.x.clicar.assert_not_called()
 def test_importador_nao_concluiu_nao_salva(self):
  self.x._juntada_pendente['importado']=False
  with self.assertRaisesRegex(RuntimeError,'importação identificada'):self.concluir()
  self.x.clicar.assert_not_called()
 def test_nao_reenvia_salvar(self):
  self.x._juntada_pendente['salvar_enviado']=True;self.enviado=True
  self.assertIn('juntado e salvo',self.concluir())
  self.x.clicar.assert_not_called()
 def test_parada_manual_preservada(self):
  self.x.verificar.side_effect=RuntimeError('parada manual')
  with self.assertRaisesRegex(RuntimeError,'parada manual'):self.concluir()
  self.x.clicar.assert_not_called()
 def test_reconhecimento_por_texto_nativo(self):
  w=NS(GetWindowThreadProcessId=None,GetWindowRect=lambda h:(0,80,1000,720) if h==7 else (4,520,230,540),IsWindowVisible=lambda h:True,GetWindowText=lambda h:'Peças aguardando liberação',EnumChildWindows=lambda h,fn,e:fn(9,e))
  with patch.dict(sys.modules,win32gui=w,win32process=NS(GetWindowThreadProcessId=lambda h:(1,42))):self.assertEqual(j.reconhecer_painel(self.x,7),'texto nativo do cabeçalho')
 def test_alternativa_ocr_quando_imagem_nao_confere(self):
  self.x.localizar=Mock(return_value=None);self.x.pg=NS(screenshot=Mock());self.x.ler_painel_juntada=Mock(return_value=[{'words':[{'text':'Peças aguardando liberação'}]}])
  w=NS(GetWindowRect=lambda h:(0,80,1000,720),EnumChildWindows=lambda *a:None)
  with patch.dict(sys.modules,win32gui=w,win32process=NS(GetWindowThreadProcessId=lambda h:(1,42))):self.assertEqual(j.reconhecer_painel(self.x,7),'OCR do cabeçalho no painel esquerdo')
 def test_imagem_como_alternativa_sem_ocr(self):
  self.x.localizar=Mock(return_value='imagem');self.x.saj_disponivel=Mock(return_value=True)
  w=NS(GetWindowRect=lambda h:(0,80,1000,720),EnumChildWindows=lambda *a:None)
  with patch.dict(sys.modules,win32gui=w,win32process=NS(GetWindowThreadProcessId=lambda h:(1,42))):self.assertEqual(j.reconhecer_painel(self.x,7),'imagem do cabeçalho')
 def test_sem_pendente_nao_bloqueia(self):
  self.x._juntada_pendente=None;j.impedir_navegacao(self.x);self.x.pausar_indisponibilidade.assert_not_called()

if __name__=='__main__':unittest.main()
