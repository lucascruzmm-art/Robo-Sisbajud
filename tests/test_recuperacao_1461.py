import sys, unittest
from unittest.mock import Mock, patch, call
from PIL import Image
import test_importador_resiliente_1452 as base
import test_proximo_autos_1422 as integrado
import importador_resiliente as i
m=integrado.m
cnj=m.cnj_digitalizacao

class Ensaios(unittest.TestCase):
 def setUp(self):
  self.b=base.Importador()
  self.b.setUp()
  self.d=Mock()
  self.d.window.return_value.wrapper_object.return_value=self.b.janela
  self.wait=Mock()
 def abrir(self,f):
  with patch.dict(sys.modules,self.b.mods):
   return i.recuperar_abertura(self.d,(7,42),f,self.b.verificar,self.wait,self.b.log,ValueError)
 def test_invalido(self):
  f=Mock(side_effect=[RuntimeError('Handle 42 is not a vaild window handle'),None])
  self.assertIs(self.abrir(f),self.b.janela)
  self.assertEqual(self.d.window.call_count,2)
  self.wait.assert_called_once_with(.5)
 def test_apos_abrir(self):
  def falha(j,marcar):
   marcar()
   raise RuntimeError('not a valid window handle')
  with self.assertRaisesRegex(RuntimeError,'valid window'):self.abrir(falha)
  self.assertEqual(self.d.window.call_count,1)
  self.wait.assert_not_called()
 def test_outra_instancia(self):
  self.b.mods['win32process'].GetWindowThreadProcessId=lambda h:(1,43)
  f=Mock()
  with self.assertRaises(i.ImportacaoNaoEnviada):self.abrir(f)
  f.assert_not_called()
 def test_limite(self):
  f=Mock(side_effect=ValueError('Nome'))
  with self.assertRaises(i.ImportacaoNaoEnviada):self.abrir(f)
  self.assertEqual(f.call_count,3)
  self.assertEqual(self.wait.call_args_list,[call(.5),call(.5)])
 def test_parada(self):
  with self.assertRaises(m.principal.ParadaSolicitada):self.abrir(Mock(side_effect=m.principal.ParadaSolicitada('parada')))
  self.wait.assert_not_called()
 def test_foro(self):
  def conferir(foro,numero='15649677920158260090'):
   return cnj.confirmar_complemento(Image.new('RGB',(640,85)),[dict(left=10,top=20,width=84,height=12,text='1564967-792015')],numero,lambda img:[dict(text=foro)])
  self.assertTrue(conferir('8.26.0090'))
  self.assertFalse(conferir(''))
  self.assertFalse(conferir('8.26.0090','15649677920158260091'))
  self.assertFalse(conferir('8.26.0090','15649677920168260090'))
  with self.assertRaisesRegex(RuntimeError,'divergente'):conferir('8.26.0091')
 def test_tres_por_processo(self):
  x=object.__new__(m.MotorIntegrado)
  x.pg=Mock(FailSafeException=KeyboardInterrupt)
  x.registrar_resultado_funcao=x.log=x.recuperar_apos_erro=Mock()
  x.resumos_acoes={}
  x.executar_acao=Mock(side_effect=[cnj.IdentificacaoInconclusiva('cnj')]*3+[None])
  x.processo_integrado({'processo':'15649677920158260090'},('juntada','peticoes','sigilo','liberacao','observacao'))
  self.assertEqual([c.args[2] for c in x.executar_acao.call_args_list],['juntada']*3+['observacao'])
