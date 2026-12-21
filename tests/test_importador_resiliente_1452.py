import sys,unittest
from types import SimpleNamespace as NS
from unittest.mock import Mock,patch
import importador_resiliente as i
import saj_continuidade as continuidade

class Importador(unittest.TestCase):
 def setUp(self):
  self.ativo=7;self.visivel=True;self.clock=0.;self.foco=False;self.nome='arquivo.pdf';self.apos=0
  self.w=NS(GetForegroundWindow=lambda:self.ativo,IsWindow=lambda h:True,IsWindowVisible=lambda h:self.visivel,IsWindowEnabled=lambda h:True,GetWindowText=lambda h:'Importar arquivo',PostMessage=Mock(side_effect=lambda *a:setattr(self,'visivel',False)),GetAncestor=lambda h,f:h,GetWindowRect=lambda h:(0,0,800,600),WindowFromPoint=lambda pt:7,IsChild=lambda h,x:False,SetForegroundWindow=Mock())
  self.mods={'win32gui':self.w,'win32process':NS(GetWindowThreadProcessId=lambda h:(1,42))}
  self.janela=Mock(handle=7);self.janela.window_text.return_value='Importar arquivo';self.janela.is_visible.return_value=True;self.janela.is_enabled.return_value=True;self.janela.descendants.return_value=[]
  self.campo=Mock();self.campo.window_text.side_effect=lambda:self.nome;self.campo.has_focus.side_effect=lambda:self.foco;self.campo.is_visible.return_value=True;self.campo.is_enabled.return_value=True
  self.verificar=Mock();self.log=Mock()
 def aguardar(self,t):self.clock+=t
 def confirmar(self):
  with patch.dict(sys.modules,self.mods):return i.confirmar(self.janela,self.campo,'arquivo.pdf',self.verificar,self.aguardar,self.log)
 def test_janela_recuperada_na_segunda_tentativa(self):
  self.ativo=99
  def foco():
   self.apos+=1
   if self.apos>=2:self.ativo=7
  self.w.SetForegroundWindow.side_effect=lambda *a:foco()
  self.assertEqual(self.confirmar(),'atalho');self.janela.type_keys.assert_called_once_with('%a',set_foreground=False)
 def test_botao_abrir_quando_focus_nao_confirma(self):
  botao=Mock();botao.control_id.return_value=1;botao.class_name.return_value='Button';botao.window_text.return_value='&Abrir';self.janela.descendants.return_value=[botao]
  self.assertEqual(self.confirmar(),'botao');botao.click_input.assert_called_once();self.campo.type_keys.assert_not_called()
 def test_erro_transitorio_ao_focar_pode_recuperar(self):
  self.w.SetForegroundWindow.side_effect=RuntimeError('foco transitório')
  self.assertEqual(self.confirmar(),'atalho');self.janela.type_keys.assert_called_once()
 def test_nome_corrigido_antes_envio(self):
  self.nome='outro.pdf';self.foco=True;self.campo.set_edit_text.side_effect=lambda x:setattr(self,'nome',x)
  self.confirmar();self.campo.set_edit_text.assert_called_once_with('arquivo.pdf')
 def test_foco_do_edit_nao_e_exigido(self):
  self.foco=False
  self.assertEqual(self.confirmar(),'atalho')
  self.campo.has_focus.assert_not_called();self.janela.type_keys.assert_called_once_with('%a',set_foreground=False)
 def test_importador_filho_da_moldura_ativa(self):
  self.ativo=1;self.w.GetAncestor=lambda h,f:1;self.w.WindowFromPoint=lambda pt:8;self.w.IsChild=lambda h,x:h==7 and x==8
  self.assertEqual(self.confirmar(),'atalho')
 def test_importador_encoberto_na_mesma_moldura_nao_recebe_comando(self):
  self.ativo=1;self.w.GetAncestor=lambda h,f:1;self.w.WindowFromPoint=lambda pt:9
  with self.assertRaises(i.ImportacaoNaoEnviada):self.confirmar()
  self.janela.type_keys.assert_not_called()
 def test_nome_incorreto_impede_abrir(self):
  self.nome='outro.pdf';self.foco=True
  with self.assertRaisesRegex(i.ImportacaoNaoEnviada,'Nome do PDF'):self.confirmar()
  self.campo.type_keys.assert_not_called()
 def test_outra_janela_nao_recebe_enter(self):
  self.ativo=99;self.foco=True
  with self.assertRaises(i.ImportacaoNaoEnviada):self.confirmar()
  self.campo.type_keys.assert_not_called()
 def test_erro_apos_envio_nao_e_classificado_como_nao_enviado(self):
  self.foco=True;self.janela.type_keys.side_effect=RuntimeError('envio incerto')
  with self.assertRaisesRegex(RuntimeError,'envio incerto') as erro:self.confirmar()
  self.assertNotIsInstance(erro.exception,i.ImportacaoNaoEnviada);self.janela.type_keys.assert_called_once()
 def test_parada_manual(self):
  self.verificar.side_effect=RuntimeError('parada manual')
  with self.assertRaisesRegex(RuntimeError,'parada manual'):self.confirmar()
  self.campo.type_keys.assert_not_called()
 def test_cancelamento_confirma_fechamento(self):
  motor=NS(etapa=Mock(),verificar=Mock(),aguardar=self.aguardar,log=Mock())
  with patch.dict(sys.modules,self.mods):i.cancelar_sem_envio(motor,7,42)
  self.w.PostMessage.assert_called_once_with(7,0x0010,0,0);self.assertFalse(self.visivel)
 def test_nao_cancela_pid_diferente(self):
  with patch.dict(sys.modules,self.mods),self.assertRaises(RuntimeError):i.cancelar_sem_envio(NS(),7,99)
  self.w.PostMessage.assert_not_called()
 def test_importador_esperado_so_no_cancelamento_controlado(self):
  j=continuidade.Janela(7,42,'Importar arquivo')
  self.assertTrue(continuidade.esperada(j,'cancelar importador sem envio de PDF',True))
  self.assertFalse(continuidade.esperada(j,'limpar o campo Processo',True))

if __name__=='__main__':unittest.main()
