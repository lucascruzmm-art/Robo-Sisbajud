import unittest
from unittest.mock import Mock,patch
from types import SimpleNamespace as NS
import espera_juntada as e

class Teste(unittest.TestCase):
    def barra(self, fim, muda=False):
        t=[0.]
        m=Mock()
        m.aguardar.side_effect=lambda dt:t.__setitem__(0,t[0]+dt)
        a=Mock()
        a.rectangle.return_value=NS(left=0,top=0,right=80,bottom=90)
        pixels=m.pg.screenshot.return_value.convert.return_value
        pixels.getextrema.return_value=(0,255)
        pixels.tobytes.side_effect=lambda: str(t[0]) if muda else b'igual'
        with patch.object(e.time,'monotonic',lambda:t[0]):
            e.estabilizar_barra(m,a,lambda h:dict(limite=10,posicao=10 if fim else 3))
        return t[0]
    def test_estavel(self):self.assertAlmostEqual(self.barra(True),.35)
    def test_movimento(self):self.assertAlmostEqual(self.barra(True,True),1)
    def test_fora_do_fim(self):self.assertAlmostEqual(self.barra(False),1)
    def test_foco(self):
        g=Mock()
        g.GetForegroundWindow.return_value=1
        g.IsChild.return_value=True
        g.WindowFromPoint.return_value=3
        g.GetAncestor.return_value=1
        g.GetClassName.return_value='Edit'
        info=NS(active=1,focus=2)
        with patch.dict('sys.modules',{'win32gui':g,'foco_windows':NS(ler_foco=lambda:info),'campos_autos':NS(texto_nativo=lambda h:'123-4')}):
            self.assertTrue(e.nome_ativo(NS(handle=1),Mock(handle=2)))
            self.assertFalse(e.nome_ativo(NS(handle=1),Mock(handle=3)))
            self.assertTrue(e.tab_recebido((1,2),'1234'))
            self.assertFalse(e.tab_recebido((1,2),'1235'))
            self.assertFalse(e.campo((1,2),'processo','1234'))
            info.focus=3
            self.assertTrue(e.campo((1,2),'processo','1234'))
            self.assertFalse(e.tab_recebido((1,2),'1234'))
            info.active=4
            self.assertFalse(e.campo((1,2),'processo','1234'))
