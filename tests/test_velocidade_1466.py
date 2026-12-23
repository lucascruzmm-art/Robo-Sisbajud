import unittest,sys,ctypes
from unittest.mock import Mock,patch
from types import SimpleNamespace as NS
import espera_juntada as e

class Test(unittest.TestCase):
 def test_mdi(self):
  w=Mock()
  w.GetAncestor.return_value=w.GetForegroundWindow.return_value=1
  w.GetClassName.return_value='MDIClient'
  with patch.dict(sys.modules,win32gui=w):
   w.SendMessageTimeout.return_value=(1,5)
   self.assertTrue(e.foco_mdi(5,3))
   self.assertFalse(e.foco_mdi(6,3))
   w.GetForegroundWindow.return_value=2
   self.assertFalse(e.foco_mdi(5,3))
 def test_caret(self):
  info=NS(caret=4,rect=NS(left=2))
  self.assertTrue(e.inicio_confirmado(4,info,'EDIT'))
  self.assertFalse(e.inicio_confirmado(3,info,'EDIT'))
  info.rect.left=7
  self.assertFalse(e.inicio_confirmado(4,info,'CUSTOM'))
 @unittest.skipUnless(sys.platform=='win32','Windows')
 def test_nativo(self):
  import win32gui as w
  h=w.CreateWindowEx(0,'EDIT','123',0,0,0,120,30,0,0,0,None)
  try:
   info=NS(caret=h,rect=NS(left=8))
   for a,b in ((0,0),(1,1),(0,2)):
    w.SendMessage(h,0xB1,a,b)
    self.assertEqual(e.inicio_confirmado(h,info,'EDIT'),a==b==0)
  finally:w.DestroyWindow(h)
