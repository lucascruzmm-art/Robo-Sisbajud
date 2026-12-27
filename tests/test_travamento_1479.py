import unittest
from unittest.mock import Mock, patch
from threading import Event
import travamento_saj as tr


class Teste(unittest.TestCase):
    def setUp(self):
        tr._reinicios.clear()
        self.m = Mock(parar=Event(), concluidas=['juntada'], acao_atual='peticoes', fase='sigilo')
        self.m.supervisor.espera_travamento = 0.
        self.j = Mock()
        self.j.travada.return_value = True
        self.j.saiu.return_value = False
        self.v = tr.Vigia(self.m, {}, self.j)
        self.v.fim.wait = Mock()
        self.v.registrar = Mock()
        self.v.observar(0)

    def test_forca(self):
        self.j.forcar.side_effect = lambda: setattr(self.j.saiu, 'return_value', True)
        self.v.observar(179.99)
        self.j.fechar.assert_not_called()
        self.v.observar(180)
        self.v.registrar.assert_called_once()
        self.assertEqual(self.j.confirmar.call_count, 2)
        self.assertTrue(self.v.fechado)

    def test_normal(self):
        self.j.saiu.return_value = True
        self.v.observar(180)
        self.j.forcar.assert_not_called()
        self.assertTrue(self.v.fechado)

    def test_voltou(self):
        self.j.travada.return_value = False
        self.v.observar(175)
        self.assertFalse(self.v.ocupado.is_set())
        self.j.travada.return_value = True
        self.v.observar(180)
        self.v.observar(355)
        self.j.fechar.assert_not_called()

    def test_emergencia(self):
        self.j.fechar.side_effect = self.m.parar.set
        self.v.observar(180)
        self.j.forcar.assert_not_called()

    def test_atalho(self):
        self.j.atalho.side_effect = RuntimeError()
        with self.assertRaises(RuntimeError):
            self.v.observar(180)
        self.j.fechar.assert_not_called()

    def test_mudou(self):
        self.j.confirmar.side_effect = [None, RuntimeError()]
        with self.assertRaises(RuntimeError):
            self.v.observar(180)
        self.j.forcar.assert_not_called()

    def test_limite(self):
        for i in range(3):
            tr.reservar(i)
        with self.assertRaises(RuntimeError):
            tr.reservar(3599)
        tr.reservar(3600)

    def test_linha(self):
        v = self.v
        v.abandonar = v.fechado = True
        v.reabrir = Mock(return_value=True)
        v.executar = Mock()
        executar = Mock(side_effect=tr.InterromperLinha())
        with patch.object(tr, 'os', name='nt'), patch.object(tr,'Janela'), patch.object(tr,'Vigia',return_value=v):
            tr.os.name='nt'
            with self.assertRaises(tr.Recuperado):
                tr.proteger(self.m, {'_iid_lote':1}, ['juntada','peticoes'], executar, Exception)
        executar.assert_called_once()
        self.m.registrar_resultado_funcao.assert_called_once()
        self.assertEqual(self.m.registrar_resultado_funcao.call_args.args[1],'peticoes')
        self.assertTrue(self.m.primeiro_processo)
