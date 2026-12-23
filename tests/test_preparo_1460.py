import sys,unittest,tempfile,importlib.machinery,importlib.util
from pathlib import Path
from unittest.mock import Mock,patch,call
from types import SimpleNamespace as NS
b=Path(__file__).resolve().parents[1];sys.path.insert(0,str(b));loader=importlib.machinery.SourceFileLoader('integrado_1423',str(b/'robosisbajud_integrado_5func_v1.PY'));spec=importlib.util.spec_from_loader(loader.name,loader);m=importlib.util.module_from_spec(spec);loader.exec_module(m)
class Preparo(unittest.TestCase):
 def setUp(self):
  self.raw=Mock(PAUSE=.25)
  self.pg=m.TecladoProtegido(self.raw)
  p=patch.object(m.time,'sleep')
  self.pausa=p.start()
  self.addCleanup(p.stop)
 def conferir(self):
  self.assertEqual(self.pausa.call_args_list,[call(.05)]*7)
  self.assertEqual(self.raw.PAUSE,.25)
  self.assertEqual([c.kwargs for c in self.raw.method_calls[:7]],[{'_pause':False}]*7)
 def test_fluxo(self):
  x=Mock();x.pg=self.pg;x.entrada_preparo=m.EntradaPreparo(self.pg)
  x.localizar.return_value=None;x.campo_processo.return_value=(None,(12,15))
  m.observacao.Motor.consultar_processo(x,{'processo':'1500018-07.2019.8.26.0090'})
  self.conferir()
  self.raw.write.assert_called_once_with('1500018072019',interval=0.05)
  self.raw.hotkey.assert_called_once_with('alt','c')
  self.assertEqual(x.aguardar.call_args_list,[call(.25),call(.25),call(1)])
 def test_codigo(self):
  x=object.__new__(m.MotorIntegrado);x.pg=self.pg
  x.aguardar=Mock();x.conferir_foco_codigo=x.log=x.etapa=x.aguardar_importador_pdf=Mock()
  x.localizar_unico=Mock(return_value=NS(left=0,top=0,width=60,height=15))
  proc=Mock();proc.GetWindowThreadProcessId.return_value=(1,2)
  with patch.dict(sys.modules,{'pyperclip':Mock(),'win32process':proc}),patch.object(m.observacao,'janela_saj_no_ponto',return_value=NS(handle=42)),patch('espera_juntada.pausa'):
   x.preencher_codigo_documento('938')
  self.conferir()
  x.aguardar.assert_called_once_with(1)
  self.raw.hotkey.assert_called_once_with('ctrl','v')
  self.raw.press.assert_called_with('enter')
 def test_protecao(self):
  with self.assertRaises(RuntimeError):self.pg.hotkey('ctrl','a')
  self.raw.hotkey.assert_not_called()
