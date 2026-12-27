import unittest
from types import SimpleNamespace as NS
from unittest.mock import Mock, patch, call
import test_saj_continuidade as base
m = base.m


class Fluxo(unittest.TestCase):
    def setUp(self):
        self.x = Mock()
        self.x.integrador._abrindo_para_observacao = True
        self.aba = NS(left=10,top=10,width=40,height=20)
        self.ativa = object()
        p = patch.object(m.observacao,'janela_saj_no_ponto')
        self.janela = p.start()
        self.addCleanup(p.stop)

    def executar(self,*leituras):
        self.x.localizar.side_effect = leituras
        return m.observacao.Motor.garantir_pesquisar(self.x)

    def test_ativa(self):
        self.assertIs(self.executar(self.ativa),self.ativa)
        self.x.pg.click.assert_not_called()
        self.x.aguardar.assert_not_called()

    def test_pronta(self):
        self.assertIs(self.executar(None,self.aba,self.ativa),self.ativa)
        self.x.pg.click.assert_called_once_with(30,20)
        self.x.aguardar.assert_not_called()
        self.janela.assert_has_calls([call(self.aba),call(self.ativa)])
        self.x.localizar.assert_called_with('obs_pesquisar_ativa',tempo=20)

    def test_lenta(self):
        self.assertIs(self.executar(None,None,None,self.aba,self.ativa),self.ativa)
        self.x.aguardar.assert_called_once_with(.2)
        self.x.pg.click.assert_called_once()

    def test_foco_invalido(self):
        self.janela.side_effect = RuntimeError()
        with self.assertRaises(RuntimeError):
            self.executar(None,self.aba)
        self.x.pg.click.assert_not_called()

    def test_sem_confirmacao(self):
        with self.assertRaises(RuntimeError):
            self.executar(None,self.aba,RuntimeError())
        self.x.pg.click.assert_called_once()

    def test_outras_rotas(self):
        self.x.integrador._abrindo_para_observacao = False
        self.executar(None,self.aba,self.ativa)
        self.x.aguardar.assert_called_once_with(1)


class Digitalizacao(unittest.TestCase):
    def setUp(self):
        self.x = Mock()
        self.r = {'processo':'1500001-00.2026.8.26.0090'}

    def executar(self,*leituras):
        with patch.object(m.navegacao,'localizar_pagina',side_effect=leituras), patch.object(m.navegacao,'conferir_pagina'):
            m.MotorIntegrado.preparar_documentos_na_digitalizacao(self.x,self.r)

    def test_pronta(self):
        self.executar(55)
        self.x.aguardar.assert_not_called()
        self.x.conferir_processo_recuperado.assert_not_called()

    def test_voltou(self):
        self.executar(None,None,55,55)
        self.x.conferir_processo_recuperado.assert_called_once_with(self.r,autos=False)
        self.x.memorizar_autos.assert_called_once()
        self.x.carregar_processo.assert_not_called()

    def test_ausente(self):
        with self.assertRaises(RuntimeError):
            self.executar(None,None,None,None)
        self.assertEqual(self.x.aguardar.call_count,3)
        self.x.memorizar_autos.assert_not_called()

    def test_trocou(self):
        with self.assertRaises(RuntimeError):
            self.executar(None,55,56)
        self.x.memorizar_autos.assert_not_called()

    def test_divergente(self):
        self.x.conferir_processo_recuperado.side_effect=RuntimeError()
        with self.assertRaises(RuntimeError):
            self.executar(None,55)
        self.x.memorizar_autos.assert_not_called()
