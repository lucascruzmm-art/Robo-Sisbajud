import sys,unittest
from types import SimpleNamespace as NS
from unittest.mock import Mock,patch
import aviso_sonoro as som

class Aviso(unittest.TestCase):
 def test_exatamente_tres_sinais(self):
  beep=Mock()
  with patch.dict(sys.modules,winsound=NS(Beep=beep)),patch.object(som.time,'sleep') as pausa:
   som.tocar_tres_vezes()
  self.assertEqual(beep.call_args_list,[unittest.mock.call(1100,350)]*3)
  self.assertEqual(pausa.call_count,2)
 def test_disparo_nao_bloqueia_interface(self):
  with patch.object(som.threading,'Thread') as thread:
   som.avisar_erro()
  thread.assert_called_once_with(target=som.tocar_tres_vezes,daemon=True)
  thread.return_value.start.assert_called_once()
 def test_audio_indisponivel_nao_afeta_robo(self):
  with patch.dict(sys.modules,winsound=NS(Beep=Mock(side_effect=RuntimeError('sem áudio')))):
   som.tocar_tres_vezes()
if __name__=='__main__':unittest.main()
