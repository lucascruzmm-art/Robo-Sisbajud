"""Relógio simulado, sem interagir com aplicações abertas."""
import unittest
from threading import Event
from unittest.mock import Mock, patch
import travamento_saj as tr


class Monitor(unittest.TestCase):
    def setUp(self):
        self.agora = 0.
        self.motor = Mock(parar=Event())
        self.motor.supervisor.espera_travamento = 0.
        self.j = Mock(h=42)
        self.j.erro_ativo.return_value = None
        self.v = tr.Vigia(self.motor, {}, self.j)
        self.v.fim.wait = self.esperar
        self.v.reiniciar = Mock()
        self.sondas = []

    def esperar(self, pausa):
        self.agora += pausa
        if self.agora > 190 or len(self.sondas)>500:
            self.motor.parar.set()

    def simular(self, pronta, ate, custo=0):
        def resposta():
            self.sondas.append(self.agora)
            if self.agora >= ate:
                self.motor.parar.set()
            if self.agora < pronta:
                self.agora += custo
                return True
            return False
        self.j.travada.side_effect = resposta
        with patch.object(tr.time,'monotonic',side_effect=lambda:self.agora):
            self.v.executar()
        self.assertEqual(self.v.erro,'')

    def test_normal(self):
        self.simular(0,10)
        self.assertEqual(self.sondas,[0,5,10])

    def test_transitoria(self):
        self.simular(.1,5.25)
        self.assertEqual(self.sondas,[0,.25,5.25])
        self.assertEqual(self.motor.supervisor.espera_travamento,.25)
        self.assertFalse(self.v.ocupado.is_set())
        self.v.reiniciar.assert_not_called()

    def test_windows_lento(self):
        self.simular(.6,5.75,.5)
        self.assertEqual(self.sondas,[0,.75,5.75])
        self.assertEqual(self.motor.supervisor.espera_travamento,.25)

    def test_faixas(self):
        self.simular(40,45)
        for inicio, intervalo in [(0,.25),(3,.5),(10,1),(30,5),(40,5)]:
            self.assertEqual(self.sondas[self.sondas.index(inicio)+1],inicio+intervalo)
        self.assertEqual(self.motor.supervisor.espera_travamento,40)

    def test_travamento(self):
        self.simular(200,185,.5)
        self.assertEqual(self.sondas[-1],180)
        self.v.reiniciar.assert_called_once_with(180)

    def test_recuperou_no_limite(self):
        self.simular(180,185)
        self.v.reiniciar.assert_not_called()
        self.assertEqual(self.motor.supervisor.espera_travamento,180)

    def test_parada(self):
        self.simular(100,.5)
        self.assertEqual(self.sondas,[0,.25,.5])
        self.v.reiniciar.assert_not_called()

    def test_mensagem_durante_sonda(self):
        def dialogo():
            self.v.incidente=('SAJ-001',None,None)
            self.v.ocupado.set()
            return False
        self.j.travada.side_effect=dialogo
        self.v.observar(1)
        self.assertTrue(self.v.ocupado.is_set())
