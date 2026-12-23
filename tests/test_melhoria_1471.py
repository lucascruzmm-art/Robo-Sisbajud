import unittest
from unittest.mock import Mock
from consulta_saj import retomar_consulta_spform
from metricas_relatorio_saj import parciais
from saj_continuidade import Supervisor


class TestMelhoria(unittest.TestCase):
    def setUp(self):
        self.w = w = Mock()
        self.p = Mock()
        self.p.GetWindowThreadProcessId.return_value = (4,5)
        w.GetWindow.return_value = 1
        w.GetForegroundWindow.side_effect = [2,1]
        w.GetWindowText.return_value = 'spForm'
        w.GetClassName.return_value = 'TForm'

    def recuperar(self):
        return retomar_consulta_spform(self.w,self.p,2,1,3,5)

    def test_retomada(self):
        self.assertTrue(self.recuperar())
        self.w.SetForegroundWindow.assert_called_once_with(1)

    def test_bloqueios(self):
        self.w.IsWindowEnabled.return_value = False
        self.assertFalse(self.recuperar())
        self.w.IsWindowEnabled.return_value = True
        self.w.EnumChildWindows.side_effect = lambda h,ler,arg: ler(99,arg)
        self.assertFalse(self.recuperar())
        self.w.EnumChildWindows.side_effect = None
        self.p.GetWindowThreadProcessId.return_value = (4,9)
        self.assertFalse(self.recuperar())
        self.w.SetForegroundWindow.assert_not_called()

    def test_resumo(self):
        linhas = [[6,'Concluído','Não concluído'],[7,'Pendente','Pendente'],
                  [8,'Concluído','Concluído'],[9,'Concluído','Pendente']]
        self.assertEqual(list(parciais(['Linha','Juntada','Alterar observação'],linhas)),
                         [('Linha 6','Alterar observação'),('Linha 9','Alterar observação')])

    def test_reconexao(self):
        s = Supervisor(Mock(),'.',leitor=Mock(),relogio=lambda:45)
        s.conexao_desde = 40
        s.recuperou()
        self.assertIsNone(s.conexao_desde)
        self.assertEqual(s.ultima_reconexao,45)
        s.motor.log.assert_called_once()
