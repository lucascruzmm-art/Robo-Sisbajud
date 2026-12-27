import sys
from unittest.mock import Mock, patch
import test_fluxo_conjunto_1428 as fluxo
import conferencia_documentos as cd


class Documentos(fluxo.base.Base):
    pipeline = fluxo.Conjunto.pipeline
    rodar = fluxo.Conjunto.rodar

    def ler(self, leituras, grupos=(None,None), ocr=()):
        x = self.motor
        x.aguardar = Mock()
        x.localizar_grupo_sigilo = Mock(side_effect=grupos)
        x.saj_disponivel = Mock(return_value=True)
        x.pg.screenshot = Mock()
        x.ler_painel_juntada = Mock(return_value=ocr)
        with patch.object(cd,'verificar_fim',return_value=1), patch.object(cd,'inventario',side_effect=leituras):
            return x.confirmar_ausencia_documental((),())

    def test_estavel(self):
        self.assertIs(self.ler([('Petição',)]*2),False)

    def test_visual_tardio(self):
        self.assertTrue(self.ler([('Carta',)],(None,object())))

    def test_presenca_nativa(self):
        self.assertTrue(self.ler([('Carta','Peças sigilosas')]))

    def test_ocr(self):
        self.assertTrue(self.ler([None],ocr=[{'text':'Peças sigilosas'}]))

    def test_inconclusivo(self):
        for itens in [[None],[()], [('Carta',),('Decisão',)], [('Peças sigil',)], [('',)]]:
            with self.assertRaises(fluxo.m.LeituraInconclusiva):
                self.ler(itens)

    def test_cnj(self):
        with self.assertRaises(cd.Inconclusivo):
            cd.raiz_correta('1500001-00.2026.8.26.0091','1500001-00.2026.8.26.0090')

    def test_pendente_sem_liberacao(self):
        x=self.pipeline()
        x.ha_pecas_sigilosas.side_effect=fluxo.m.LeituraInconclusiva('árvore ilegível')
        with self.assertRaisesRegex(RuntimeError,'ilegível'):
            self.rodar(x,('juntada','peticoes','sigilo','liberacao','observacao'))
        x.juntar_pdf.assert_called_once()
        x.liberar_pecas.assert_not_called()
        x.mudar_observacao.assert_not_called()

    def test_pronta(self):
        x=Mock()
        x.localizar_unico.return_value=Mock(left=1,top=1,width=10,height=10)
        x.localizar.return_value=None
        with patch.dict(sys.modules,win32gui=Mock()), patch.object(cd,'arvore_da_pagina',return_value=5), patch.object(cd,'inventario',return_value=True) as dados:
            self.assertTrue(cd.pronta(x,1,'cnj'))
            x.localizar.return_value=object()
            self.assertFalse(cd.pronta(x,1,'cnj'))
            dados.return_value=None
            x.localizar.return_value=None
            self.assertFalse(cd.pronta(x,1,'cnj'))
