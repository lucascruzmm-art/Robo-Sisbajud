import cv2  # Inicializar antes de simular win32gui em sys.modules.
import sys
from pathlib import Path
from unittest.mock import Mock, patch
from PIL import Image, ImageDraw
import test_fluxo_conjunto_1428 as fluxo
import conferencia_documentos as cd

m=fluxo.m


def carregar(nome):
    with Image.open(Path(__file__).resolve().parents[1]/'imagens_saj'/(nome+'.png')) as im:
        return im.convert('RGB')


class Documentos(fluxo.base.Base):
    pipeline=fluxo.Conjunto.pipeline
    rodar=fluxo.Conjunto.rodar

    def setUp(self):
        super().setUp()
        x=self.motor
        x.aguardar=Mock()
        x.log=Mock()
        x.saj_disponivel=Mock(return_value=True)
        x.identificar_arvore_superior_agora=Mock(return_value=(7,(10,10,210,210)))
        x.localizar_grupo_sigilo=Mock(return_value=None)
        x.ler_painel_juntada=Mock(side_effect=AssertionError('OCR inesperado'))
        self.img=Image.new('RGB',(200,200),'white')
        ImageDraw.Draw(self.img).text((65,40),'Certidao',fill='black')
        x.pg.screenshot=Mock(return_value=self.img)

    def conferir(self):
        gui=Mock()
        gui.GetWindowLong.return_value=0
        with patch.dict(sys.modules,win32gui=gui):
            return cd.conferir(self.motor,(10,10,210,210),(10,10,200,200),carregar,Mock())

    def test_estavel_sem_ocr(self):
        self.assertIs(self.conferir(),False)

    def test_texto(self):
        self.img.paste(carregar('sigilo_grupo'),(65,75))
        self.assertTrue(self.conferir())

    def test_cadeado(self):
        self.img.paste(carregar('sigilo_expandir_cadeado'),(30,75))
        self.assertTrue(self.conferir())

    def test_grupo_tardio(self):
        nova=self.img.copy()
        nova.paste(carregar('sigilo_grupo'),(65,75))
        self.motor.pg.screenshot.side_effect=[self.img,nova,nova,nova]
        self.assertTrue(self.conferir())

    def test_vazia(self):
        self.motor.pg.screenshot.return_value=Image.new('RGB',(200,200),'white')
        with self.assertRaises(cd.Inconclusivo):self.conferir()

    def test_instavel(self):
        self.motor.pg.screenshot.side_effect=[self.img,self.img.transpose(0)]*2
        with self.assertRaises(cd.Inconclusivo):self.conferir()

    def test_duvida(self):
        with patch.object(cd,'pontuacao',return_value=.65):
            with self.assertRaises(cd.Inconclusivo):cd.classificar(self.img,carregar,lambda i:[])
            self.assertTrue(cd.classificar(self.img,carregar,lambda i:[{'text':'Peças sigilosas'}]))

    def test_pendente(self):
        x=self.pipeline()
        x.ha_pecas_sigilosas.side_effect=m.LeituraInconclusiva('instável')
        with self.assertRaisesRegex(RuntimeError,'instável'):
            self.rodar(x,('juntada','peticoes','sigilo','liberacao','observacao'))
        x.liberar_pecas.assert_not_called()
        x.mudar_observacao.assert_not_called()

    def test_curta(self):
        x=self.motor
        with patch.object(m.MotorPrincipalAprovado,'localizar',side_effect=[None,object()]) as buscar, patch.object(m.navegacao,'localizar_pagina',return_value=5),patch.object(m.navegacao,'conferir_pagina'),patch.object(cd,'botao_disponivel',return_value=True):
            self.assertIsNone(x.pendencias_juntada(2))
            self.assertEqual(buscar.call_args_list[0].kwargs['tempo'],.5)
            self.assertEqual(x._pagina_antecipada,5)

    def test_lenta(self):
        with patch.object(m.MotorPrincipalAprovado,'localizar',side_effect=[None,'aviso']) as buscar,patch.object(m.navegacao,'localizar_pagina',return_value=None):
            self.assertEqual(self.motor.pendencias_juntada(2),'aviso')
            self.assertGreater(buscar.call_args.kwargs['tempo'],0)

    def test_modal_tardia(self):
        x=self.motor
        x._inicio_tab=1
        x._pagina_antecipada=5
        x._juntada_pendente=dict(importado=False,salvar_enviado=False)
        x._juntada_iniciada=True
        with patch.object(m.MotorPrincipalAprovado,'localizar',side_effect=[object(),'aviso']):
            with self.assertRaisesRegex(RuntimeError,'Clique cancelado'):x.localizar('importar')
        self.assertFalse(x._juntada_iniciada)
