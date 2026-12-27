import os
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch
import travamento_saj as tr

APP = r'C:\Softplan\SAJ\sajpg5app.exe'
INICIO = r'C:\Softplan\SAJ\Sajpg5.exe'


class Instancia(unittest.TestCase):
    def setUp(self):
        self.d = SimpleNamespace(hwnd=77, pid=5696)
        self.j = j = tr.Janela.__new__(tr.Janela)
        j.h = None
        j.api, j.gui, j.event, j.proc = Mock(), Mock(), Mock(), Mock()
        j.gui.GetForegroundWindow.return_value = 77
        j.gui.GetWindowText.return_value = 'SAJ/PG5 - erro na aplicação'
        j.proc.GetWindowThreadProcessId.return_value = (12,5696)
        j.event.WaitForSingleObject.return_value = 258
        j.caminho_processo = Mock(return_value=APP)

    def test_modal_sem_moldura(self):
        self.j.vincular(self.d)
        self.assertEqual(self.j.pid,5696)
        self.j.gui.EnumWindows.assert_not_called()
        self.j.forcar()
        self.j.api.OpenProcess.assert_called_with(1,False,5696)
        self.j.api.TerminateProcess.assert_called_once()

    def test_outro_programa(self):
        self.j.caminho_processo.return_value = APP+'.exe'
        with self.assertRaises(RuntimeError):
            self.j.vincular(self.d)

    def test_troca_instancia(self):
        self.j.vincular(self.d)
        self.j.proc.GetWindowThreadProcessId.return_value = (12,987)
        with self.assertRaises(RuntimeError):
            self.j.forcar()
        self.j.api.TerminateProcess.assert_not_called()

    def test_pid_reutilizado(self):
        self.j.vincular(self.d)
        self.j.event.WaitForSingleObject.return_value = 0
        with self.assertRaises(RuntimeError):
            self.j.forcar()
        self.j.api.TerminateProcess.assert_not_called()

    def test_principal(self):
        self.j.gui.GetWindowText.return_value = 'Sistema de Automação da Justiça - Primeiro Grau'
        for exe in [APP.upper(), INICIO]:
            self.j.caminho_processo.return_value = exe
            self.assertTrue(self.j.localizar())

    def test_atalho(self):
        self.assertTrue(tr.destino_valido(APP, INICIO))
        self.assertTrue(tr.destino_valido(APP, APP.upper()))
        self.assertTrue(tr.destino_valido(INICIO, INICIO))
        for outro in [r'C:\Temp\Sajpg5.exe', 'sajpg5.exe', APP+'.bat', r'C:\Temp\sajpg5app.exe']:
            self.assertFalse(tr.destino_valido(APP, outro))

    def test_reabertura(self):
        self.j.vincular(self.d)
        self.j.proc.EnumProcesses.return_value = [42]
        self.j.abrir = Mock()
        motor = Mock()
        motor.parar.wait.return_value = False
        v = tr.Vigia(motor,{},self.j)
        nova = Mock(exe=APP,h=111)
        nova.travada.return_value = False
        ids = iter([42,42,888,888])
        def localizar():
            nova.pid = next(ids)
            return True
        nova.localizar.side_effect = localizar
        with patch.object(tr,'Janela',return_value=nova):
            self.assertTrue(v.reabrir())
        self.assertEqual(nova.localizar.call_count,4)

    @unittest.skipUnless(os.name == 'nt','Windows')
    def test_api_windows_somente_leitura(self):
        j = tr.Janela()
        pid = os.getpid()
        self.assertIn(pid,j.proc.EnumProcesses())
        handle = j.api.OpenProcess(0x101000,False,pid)
        self.assertFalse(tr.executavel_saj(j.caminho_processo(handle)))
