import unittest
from unittest.mock import Mock,patch
import espera_juntada as e

class TestEspera(unittest.TestCase):
    def setUp(self):
        self.t=0
        self.log=Mock()
        self.clock=patch.object(e.time,'monotonic',lambda:self.t)
        self.clock.start()
        self.addCleanup(self.clock.stop)
    def avancar(self,s):
        self.t+=s
    def executar(self,pronto,verificar=lambda:None):
        e.esperar('teste',1,pronto,verificar,self.avancar,self.log)
    def test_imediata(self):
        self.executar(lambda:True)
        self.assertEqual(self.t,0)
        self.log.assert_called_once()
    def test_lenta(self):
        self.executar(lambda:self.t>=.3)
        self.assertAlmostEqual(self.t,.3)
    def test_referencia(self):
        self.executar(lambda:False)
        self.assertAlmostEqual(self.t,1)
    def test_indisponivel(self):
        self.executar(Mock(side_effect=OSError()))
        self.assertAlmostEqual(self.t,1)
    def test_parada(self):
        with self.assertRaises(RuntimeError):
            self.executar(lambda:False,Mock(side_effect=RuntimeError()))
        self.assertEqual(self.t,0)
