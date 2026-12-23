from collections import namedtuple
import sys,unittest
from unittest.mock import Mock,call,patch
from types import SimpleNamespace as NS
from PIL import Image
from test_preparo_1460 import m

class Velocidade(unittest.TestCase):
 def setUp(self):
  self.t=0
  for chave,fn in [('sleep',self.avancar),('monotonic',lambda:self.t)]:
   p=patch.object(m.time,chave,fn)
   p.start();self.addCleanup(p.stop)
  self.raw=Mock(PAUSE=.25)
  self.x=x=object.__new__(m.observacao.Motor)
  x.pg=m.TecladoProtegido(self.raw)
  x.entrada_pesquisa_rapida=m.EntradaPreparo(x.pg,.02)
  x.entrada_editor=m.EntradaPreparo(x.pg)
  x.aguardar=self.avancar
  x.verificar=x.etapa=x.log=Mock()
  x.verificar_foco_consulta=Mock()
  x._consulta_observacao=True;x._aba_imediata=object()
  x.garantir_pesquisar=Mock()
  x.campo_processo=Mock(return_value=(None,(10,12)))
  x.localizar=Mock(return_value=None)
  x.aguardar_consulta=Mock(return_value=True)
  x.preparar_regiao_resultado=x.aguardar_grade_limpa=Mock()
  p=patch.object(m.observacao,'janela_saj_no_ponto',return_value=NS(handle=42))
  p.start();self.addCleanup(p.stop)
 def avancar(self,n):self.t+=n
 def test_fluxo(self):
  x=self.x
  registro={'processo':'1500018-07.2019.8.26.0090'}
  x.consultar_processo(registro)
  self.assertAlmostEqual(self.t,1.25)
  x.garantir_pesquisar.assert_not_called()
  self.raw.write.assert_called_once_with('1500018072019',interval=0.05)
  self.raw.hotkey.assert_called_once_with('alt','c')
  self.assertEqual(self.raw.PAUSE,.25)
  x.consultar_processo(registro)
  x.garantir_pesquisar.assert_called_once()
 def test_sem_foco(self):
  self.x.verificar_foco_consulta.side_effect=RuntimeError('foco')
  with self.assertRaises(RuntimeError):self.x.consultar_processo({'processo':'1500018-07.2019.8.26.0090'})
  self.raw.write.assert_not_called()
 def editor(self,leituras):
  self.raw.size.return_value=(1366,768)
  self.raw.screenshot.return_value=Image.new('RGB',(9,9),'white')
  self.x.ler_texto_observacao=Mock(side_effect=leituras)
  clip=Mock();clip.paste.return_value='antigo'
  with patch.dict(sys.modules,{'pyperclip':clip,'pyscreeze':NS(Box=namedtuple('Box','left top width height'))}):
   self.x.preencher_observacao(NS(left=100,top=100,width=300,height=30),'novo')
  clip.copy.assert_called_with('antigo')
 def test_editor_pronto(self):
  self.editor(['novo'])
  self.assertAlmostEqual(self.t,.30)
  self.assertEqual(self.raw.hotkey.call_args_list,[call('ctrl','home',_pause=False),call('ctrl','shift','end',_pause=False),call('ctrl','v',_pause=False)])
 def test_editor_lento(self):
  self.editor(['n','no','novo'])
  self.assertAlmostEqual(self.t,.50)
 def test_incompleto(self):
  with self.assertRaisesRegex(RuntimeError,'Texto completo'):self.editor(lambda p:'no')
  self.raw.press.assert_not_called()
