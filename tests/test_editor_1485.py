"""Transições após confirmação e edição, sem comandos reais."""
import unittest
from unittest.mock import Mock, patch
from test_preparo_1460 import m
from fluxo_observacao import pausa


class Editor(unittest.TestCase):
    def setUp(self):
        x = self.x = object.__new__(m.ObservadorIntegrado)
        x._consulta_observacao = True
        for nome in ('log','etapa','verificar','localizar','aguardar','clicar',
                     'campo_processo','campo_processo_rapido','janela_pesquisa_conferida'):
            setattr(x,nome,Mock())
        p = patch.object(m.observacao.Motor,'aguardar_sumir')
        self.original = p.start()
        self.addCleanup(p.stop)

    def test_duas_capturas(self):
        self.x.localizar.return_value = None
        self.x.aguardar_sumir('obs_titulo')
        self.assertEqual(self.x.localizar.call_count,2)
        self.x.janela_pesquisa_conferida.assert_called_once()
        self.original.assert_not_called()

    def test_reapareceu(self):
        self.x.localizar.side_effect = [None,object()]
        self.x.aguardar_sumir('obs_confirmacao')
        self.original.assert_called_once()
        self.x.clicar.assert_not_called()

    def test_foco(self):
        self.x.localizar.return_value = None
        self.x.janela_pesquisa_conferida.side_effect = m.consulta_fluxo.ConsultaIndisponivel('spForm')
        self.x.aguardar_sumir('obs_confirmacao')
        self.original.assert_called_once()

    def test_recuperacao(self):
        self.x.aguardar_sumir('obs_titulo', tempo=3)
        self.original.assert_called_once_with('obs_titulo',tempo=3)

    def test_pesquisa_pronta(self):
        self.x.campo_processo_rapido.return_value = (None,(120,140))
        self.x.nova_pesquisa()
        self.x.clicar.assert_called_once_with('obs_nova',pausa=.15)
        self.x.aguardar.assert_not_called()

    def test_pesquisa_lenta(self):
        self.x.campo_processo_rapido.return_value = None
        self.x.nova_pesquisa()
        self.x.aguardar.assert_called_once()
        self.x.campo_processo.assert_called_once()
        self.x.clicar.assert_called_once()

    def test_parada(self):
        self.x.campo_processo_rapido.side_effect = m.observacao.ParadaSolicitada()
        with self.assertRaises(m.observacao.ParadaSolicitada):
            self.x.nova_pesquisa()
        self.x.campo_processo.assert_not_called()

    def test_sem_campo(self):
        self.x.campo_processo_rapido.side_effect = OSError()
        self.x.campo_processo.side_effect = RuntimeError()
        with self.assertRaises(RuntimeError):
            self.x.nova_pesquisa()
        self.x.log.assert_not_called()

    def test_salvar(self):
        self.assertEqual(pausa(self.x,'obs_salvar',1),1)
        self.x._consulta_observacao = False
        self.assertEqual(pausa(self.x,'obs_fechar',1),1)
        self.x.aguardar_sumir('obs_confirmacao')
        self.original.assert_called_once()
