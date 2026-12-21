import sys, unittest
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import Mock,patch
sys.path.insert(0,str(Path(__file__).resolve().parent))
import test_proximo_autos_1422 as anterior
import campos_autos
m=anterior.m;Box=anterior.Box

class Continuidade(unittest.TestCase):
 def test_reaprende_rotulo_sem_busca_digitalizacao(self):
  x=object.__new__(m.MotorIntegrado);x.tela_atual='autos';x.autos_hwnd=2;x.autos_rotulo_relativo=None;x.verificar=Mock();x.aguardar=Mock()
  w=NS(IsWindow=lambda h:True,GetForegroundWindow=lambda:1,GetWindowRect=lambda h:(0,70,1000,680),IsWindowVisible=lambda h:True,IsWindowEnabled=lambda h:True,GetAncestor=lambda h,f:1,WindowFromPoint=lambda pt:3,IsChild=lambda h,x:True)
  with patch.dict(sys.modules,win32gui=w,win32process=NS(GetWindowThreadProcessId=lambda h:(1,42)),pyscreeze=NS(Box=Box)),patch.object(campos_autos,'rotulo_nativo',return_value=Box(4,110,40,16)),patch.object(m.MotorIntegrado.__mro__[1],'localizar_rotulo_processo',side_effect=AssertionError('não buscar imagem da Digitalização')):
   self.assertEqual(x.localizar_rotulo_processo(tempo=0),Box(4,110,40,16))
   self.assertEqual(x.autos_rotulo_relativo,(4,40,40,16))
 def test_retorno_peticoes_mantem_pagina_sem_procurar_campo(self):
  for origem in ('autos','digitalizacao'):
   with self.subTest(origem=origem):
    x=object.__new__(m.MotorIntegrado);x._origem_documentos=origem;x.autos_hwnd=7;x.monitorar_pendencias=True;x.log=Mock();x.ativar_autos=Mock();x.localizar_rotulo_processo=Mock(side_effect=AssertionError('não reler número/rotulo após cadastro'))
    peticao=NS(ativar_saj=Mock(),executar_no_processo_atual=Mock(),resumo=lambda:'Petição salva')
    with patch.object(m,'PeticoesIntegradas',return_value=peticao):self.assertEqual(x.retirar_sigilo_peticoes({'processo':'1'}),'Petição salva')
    x.ativar_autos.assert_called_once();self.assertEqual(x.autos_hwnd,7);self.assertEqual(x.tela_atual,'autos')

if __name__=='__main__':unittest.main()
