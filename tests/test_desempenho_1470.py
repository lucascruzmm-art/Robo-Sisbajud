import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch
from PIL import Image
import espera_juntada as ej
import referencias_locais as ref


class TestDesempenho(unittest.TestCase):
    def test_calibracao(self):
        with TemporaryDirectory() as pasta:
            p = Path(pasta)/'alvo.png'
            Image.new('RGB',(15,15),'red').save(p)
            ref._decodificar.cache_clear()
            ref.abrir(p).putpixel((0,0),(1,2,3))
            self.assertEqual(ref.abrir(p).getpixel((0,0)),(255,0,0))
            self.assertEqual(ref._decodificar.cache_info().hits,1)
            Image.new('RGB',(15,15),'blue').save(p)
            self.assertEqual(ref.abrir(p).getpixel((0,0)),(0,0,255))
            p.unlink()
            with self.assertRaises(FileNotFoundError):
                ref.abrir(p)

    def test_foco(self):
        w = Mock()
        w.GetAncestor.return_value = w.GetForegroundWindow.return_value = 1
        w.GetClassName.return_value = 'MDIClient'
        w.SendMessageTimeout.return_value = (1,3)
        w.GetWindowRect.return_value = (0,0,500,300)
        w.WindowFromPoint.return_value = 3
        w.IsChild.return_value = False
        proc = Mock()
        proc.GetWindowThreadProcessId.return_value = (42,17)
        user = Mock()
        def info(thread, ptr):
            ptr._obj.active = 1
            ptr._obj.focus = foco
            return True
        user.GetGUIThreadInfo.side_effect = info
        with patch.dict(sys.modules,win32gui=w,win32process=proc), patch('ctypes.windll',create=True) as dll:
            dll.user32 = user
            foco = 3
            self.assertTrue(ej.autos_em_foco(3,2))
            foco = 5
            self.assertFalse(ej.autos_em_foco(3,2))
            foco = 3
            w.WindowFromPoint.return_value = 6
            self.assertFalse(ej.autos_em_foco(3,2))
            w.WindowFromPoint.return_value = 3
            w.GetForegroundWindow.return_value = 9
            self.assertFalse(ej.autos_em_foco(3,2))
