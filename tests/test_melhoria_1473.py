import sys
import unittest
from unittest.mock import Mock,patch
from peticoes_sigilosas.cadastro_adaptativo import protocolo_ampliado
import recuperacao_saj as rec
import tempos_consulta as tc


class TestAjustes(unittest.TestCase):
    def test_protocolo_fragmentado(self):
        def palavra(texto,x,y):
            return dict(text=texto,left=x,top=y)
        dados=[palavra('Protocolo',100,5),palavra('WEFM.26.',30,30),
               palavra('12345678',125,32),palavra('–9',210,31)]
        self.assertEqual(protocolo_ampliado(dados),'ocr:WEFM.26.12345678-9')
        self.assertIsNone(protocolo_ampliado(dados[:-1]))
        self.assertIsNone(protocolo_ampliado(dados+[palavra('WEFM.26.12345678-0',30,60)]))

    def test_espera(self):
        log=Mock()
        with patch.object(tc.time,'perf_counter',side_effect=[0,.1,.4,.5,.7]),patch.object(tc.time,'sleep'):
            with tc.medir(log,'Fluxo'):
                tc.dormir(.3)
                tc.marcar('consulta')
        self.assertIn('consulta 0.500s (pausas 0.300s)',log.call_args.args[0])
        self.assertIsNone(tc._atual.get())

    def foco(self,retorno):
        w=Mock()
        p=Mock()
        t=[0.]
        m=Mock(autos_hwnd=2)
        w.GetAncestor.side_effect=lambda h,k:1 if h==2 else h
        w.GetForegroundWindow.side_effect=lambda:1 if t[0]>=retorno else 9
        p.GetWindowThreadProcessId.return_value=(1,42)
        m.aguardar.side_effect=lambda d:t.__setitem__(0,t[0]+d)
        with patch.dict(sys.modules,win32gui=w,win32process=p),patch.object(rec.time,'monotonic',side_effect=lambda:t[0]):
            if retorno>6:
                with self.assertRaises(RuntimeError):
                    rec.retornar_autos_apos_liberacao(m)
                m.ativar_autos.assert_not_called()
            else:
                rec.retornar_autos_apos_liberacao(m)
                m.ativar_autos.assert_called_once()
        return t[0],w.SetForegroundWindow.call_count

    def test_retorno_entre_pedidos(self):
        self.assertEqual(self.foco(.2),(.2,1))

    def test_foco_bloqueado(self):
        t,pedidos=self.foco(10)
        self.assertLessEqual(pedidos,11)
        self.assertAlmostEqual(t,6,delta=.11)
