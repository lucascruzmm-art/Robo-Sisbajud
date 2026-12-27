import unittest, sys
from unittest.mock import Mock, patch
from types import SimpleNamespace as NS
import test_fluxo_conjunto_1428 as fluxo
import conferencia_documentos as cd

m = fluxo.m
painel = (10,10,210,210)
alvo = (7,painel)

class Rolagem(unittest.TestCase):
    def setUp(self):
        x = self.x = object.__new__(m.MotorIntegrado)
        x.log, x.verificar, x.aguardar, x.etapa = Mock(), Mock(), Mock(), Mock()
        x.identificar_arvore_superior_agora = Mock(return_value=alvo)
        x.preparar_foco_arvore = Mock(return_value=alvo)
        self.arraste = self.enterContext(patch.object(m.MotorPrincipalAprovado,
            'arrastar_documentos_ate_fim',return_value=painel))
        self.gui = Mock()
        self.gui.GetWindowLong.return_value = 0x00200000
        self.enterContext(patch.dict(sys.modules,win32gui=self.gui))
        self.barra = self.enterContext(patch.object(m.principal,'ler_barra_vertical'))
        x.localizar_grupo_sigilo = Mock(return_value=None)
        x.confirmar_ausencia_documental = Mock(return_value=False)
        x.saj_disponivel = Mock(return_value=True)

    def pos(self,*valores):
        self.barra.side_effect = [dict(posicao=v,limite=37,sem_rolagem=False) for v in valores]

    def test_rebote_apos_leitura(self):
        self.pos(37,36,37,37)
        self.x.localizar_grupo_sigilo.side_effect = [None,object()]
        self.assertTrue(self.x.ha_pecas_sigilosas())
        self.assertFalse(self.x.sem_pecas_sigilosas)
        self.assertEqual(self.arraste.call_count,2)

    def test_instabilidade_persistente(self):
        self.pos(36,36,36)
        with self.assertRaises(m.LeituraInconclusiva):
            self.x.ha_pecas_sigilosas()
        self.assertEqual(self.arraste.call_count,3)
        self.x.localizar_grupo_sigilo.assert_not_called()

    def test_rebote_durante_ocr(self):
        self.pos(37,37,37,36,37,37)
        x=self.x
        x.pg=Mock()
        x.ler_painel_juntada=Mock()
        x.localizar_grupo_sigilo.side_effect=[None,None,object()]
        del x.confirmar_ausencia_documental
        with patch.object(cd,'classificar',side_effect=cd.Inconclusivo('ambígua')):
            self.assertTrue(x.ha_pecas_sigilosas())
        self.assertEqual(self.arraste.call_count,2)

    def test_sem_barra(self):
        self.gui.GetWindowLong.return_value=0
        self.assertFalse(self.x.ha_pecas_sigilosas())
        self.barra.assert_not_called()

    def test_apos_selecao(self):
        self.pos(37,37,36)
        x=self.x
        self.assertFalse(x.ha_pecas_sigilosas())
        x.selecionar_todas=Mock(return_value=painel)
        x.clicar=Mock()
        with self.assertRaises(m.LeituraInconclusiva):
            x.liberar_pecas()
        x.clicar.assert_not_called()

    def test_arvore_substituida(self):
        self.x.identificar_arvore_superior_agora.return_value=(8,painel)
        with self.assertRaises(m.LeituraInconclusiva):
            self.x.ha_pecas_sigilosas()

    def test_tardia(self):
        self.pos(36,37,37)
        self.arraste.side_effect=lambda: (setattr(self.x,'_ultimo_arraste_saj',10),painel)[1]
        with patch('time.monotonic',return_value=10.5):
            self.assertFalse(self.x.ha_pecas_sigilosas())
        self.x.aguardar.assert_called_with(.5)

    def test_reter_mouse(self):
        self.assertEqual(cd.desacelerar(0),0)
        self.assertGreater(cd.desacelerar(.5),.5)
        self.assertEqual(cd.desacelerar(.85),1)
