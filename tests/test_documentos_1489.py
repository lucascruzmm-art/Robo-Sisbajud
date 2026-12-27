import cv2
from unittest.mock import Mock, patch
from PIL import Image
import test_fluxo_conjunto_1428 as fluxo
import conferencia_documentos as cd

m=fluxo.m


class Reconsulta(fluxo.base.Base):
    def setUp(self):
        super().setUp()
        x=self.motor
        x.log=Mock()
        x.aguardar=Mock()
        x.ativar_autos=Mock()
        x._origem_documentos='digitalizacao'
        x.atualizar_digitalizacao=Mock()
        x.conferir_processo_recuperado=Mock()
        x.ha_pecas_sigilosas=Mock()
        x.autos_hwnd=5
        x.identificar_arvore_superior_agora=Mock(return_value=(7,(1,2,3,4)))
        self.contexto={}
        self.duvida=m.LeituraInconclusiva('sinal ambíguo')

    def avaliar(self,*leituras):
        x=self.motor
        x.ha_pecas_sigilosas.side_effect=leituras
        return x.conferir_antes_de_liberar(x.registro_corrente,self.contexto)

    def test_normal(self):
        self.assertIs(self.avaliar(False),False)
        self.assertIs(self.avaliar(True),True)
        self.motor.atualizar_digitalizacao.assert_not_called()

    def test_recuperada(self):
        self.assertIs(self.avaliar(self.duvida,False),False)
        x=self.motor
        x.atualizar_digitalizacao.assert_called_once_with(x.registro_corrente)
        x.conferir_processo_recuperado.assert_called_once_with(x.registro_corrente,autos=False)

    def test_ainda_sigilo(self):
        self.assertIs(self.avaliar(self.duvida,True),True)

    def test_limite(self):
        for _ in range(2):
            with self.assertRaises(m.LeituraInconclusiva):
                self.avaliar(self.duvida,self.duvida)
        self.motor.atualizar_digitalizacao.assert_called_once()

    def test_gravacao_pendente(self):
        self.motor._juntada_pendente={'importado':True}
        with self.assertRaises(m.LeituraInconclusiva):
            self.avaliar(self.duvida,False)
        self.motor.atualizar_digitalizacao.assert_not_called()

    def test_divergencia(self):
        self.motor.conferir_processo_recuperado.side_effect=RuntimeError('CNJ')
        with self.assertRaisesRegex(RuntimeError,'CNJ'):
            self.avaliar(self.duvida,False)
        self.motor.ha_pecas_sigilosas.assert_called_once()

    def test_curta(self):
        x=self.motor
        with patch.object(m.MotorPrincipalAprovado,'localizar',return_value=None) as busca, patch.object(m.navegacao,'localizar_pagina',return_value=5),patch.object(m.navegacao,'conferir_pagina'):
            self.assertIsNone(x.pendencias_reconsulta(5,2))
            self.assertEqual(busca.call_args_list[0].kwargs['tempo'],.5)
            self.assertTrue(x._reconsulta_curta)

    def test_pendencia_tardia(self):
        with patch.object(m.MotorPrincipalAprovado,'localizar',side_effect=[None,'aviso']), patch.object(m.navegacao,'localizar_pagina',return_value=5),patch.object(m.navegacao,'conferir_pagina'):
            self.assertEqual(self.motor.pendencias_reconsulta(5,2),'aviso')
            self.assertFalse(getattr(self.motor,'_reconsulta_curta',False))

    def test_lenta(self):
        with patch.object(m.MotorPrincipalAprovado,'localizar',side_effect=[None,'aviso']) as busca, patch.object(m.navegacao,'localizar_pagina',return_value=None):
            self.assertEqual(self.motor.pendencias_reconsulta(5,2),'aviso')
            self.assertGreater(busca.call_args.kwargs['tempo'],0)

    def test_ocr_localizado(self):
        foto=Image.new('RGB',(200,200),'white')
        foto.paste('black',(70,70,120,80))
        def nota(tela,ref,pos):
            pos[:]=[65,65,80,20]
            return .63
        ocr=Mock(return_value=[{'text':'Peças sigilosas'}])
        with patch.object(cd,'pontuacao',side_effect=nota):
            self.assertTrue(cd.classificar(foto,Mock(),ocr,self.motor.log))
            self.assertEqual(ocr.call_args.args[0].height,44)
            with self.assertRaises(cd.Inconclusivo):
                cd.classificar(foto,Mock(),lambda i:[])
