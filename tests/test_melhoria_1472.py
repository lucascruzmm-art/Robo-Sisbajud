import unittest
from unittest.mock import Mock, patch
from consulta_saj import retomar_consulta_spform, ConsultaConferida, ConsultaIndisponivel
from peticoes_sigilosas.cadastro_adaptativo import protocolo_ampliado
from recuperacao_saj import foco_nativo_apos_liberacao


class TestMelhoria72(unittest.TestCase):
    def test_protocolo(self):
        rotulo = dict(text='Protocolo:',top=5,left=120)
        valor = dict(text='WEFM.26.12345678-9',top=35,left=60)
        self.assertEqual(protocolo_ampliado([rotulo,valor]),'ocr:'+valor['text'])
        self.assertIsNone(protocolo_ampliado([rotulo,valor,valor]))
        self.assertIsNone(protocolo_ampliado([valor]))
        self.assertIsNone(protocolo_ampliado([rotulo,dict(valor,text='12345678')]))
        self.assertIsNone(protocolo_ampliado([rotulo,dict(valor,top=150)]))

    def test_fluxo(self):
        w, p = Mock(), Mock()
        p.GetWindowThreadProcessId.return_value = (10,99)
        w.GetWindow.side_effect = lambda h,k:{2:3,3:1}[h]
        w.GetWindowText.side_effect = lambda h:{2:'spForm',3:'Fluxo de Trabalho'}[h]
        w.GetForegroundWindow.side_effect = [2,1]
        self.assertTrue(retomar_consulta_spform(w,p,2,1,1,99))
        w.SetForegroundWindow.assert_called_once_with(1)
        w.GetWindowText.side_effect = lambda h:{2:'spForm',3:'Salvar'}[h]
        self.assertFalse(retomar_consulta_spform(w,p,2,1,1,99))
        w.SetForegroundWindow.assert_called_once_with(1)

    def test_foco(self):
        w,p = Mock(),Mock()
        w.GetForegroundWindow.return_value=1
        self.assertTrue(foco_nativo_apos_liberacao(w,p,1,99))
        w.GetForegroundWindow.return_value=2
        p.GetWindowThreadProcessId.return_value=(10,101)
        self.assertFalse(foco_nativo_apos_liberacao(w,p,1,99))
        w.SetForegroundWindow.assert_not_called()

    def test_transitoria(self):
        m=Mock()
        m._consulta_abertura_autos=False
        m.janela_pesquisa_conferida.side_effect=[ConsultaIndisponivel("janela ativa: 'spForm'"),42]
        with patch('consulta_saj.time.monotonic',side_effect=[0,5,5,5]):
            self.assertEqual(ConsultaConferida.verificar_foco_consulta(m),42)
