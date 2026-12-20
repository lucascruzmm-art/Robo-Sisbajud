import sys,unittest
from types import SimpleNamespace as NS
from unittest.mock import Mock,patch
from test_saj_continuidade import Base,m
import cnj_digitalizacao as cnj

class Numeros(unittest.TestCase):
 def test_cnj_exato_sem_corrigir_digitos(self):
  self.assertEqual(cnj.numero_completo('1614023-76.2018.8.26.0090'),'16140237620188260090')
  self.assertIsNone(cnj.numero_completo('614023-76.2018.8.26.0090'))
  self.assertIsNone(cnj.numero_completo('1614023762018826009000000'))
 def test_campos_divididos_com_sufixo(self):
  self.assertEqual(cnj.numeros_dos_campos([(1,20,'1614023-76.2018'),(140,20,'8.26.0090'),(220,20,'00000')]),{'16140237620188260090'})

class Raiz(Base):
 def preparar(self,texto):
  x=self.motor;x.pg=NS(press=Mock(),screenshot=Mock());x.aguardar=Mock()
  c=Mock();c.class_name.return_value='SysTreeView32';c.is_visible.return_value=True;c.is_enabled.return_value=True
  c.rectangle.return_value=NS(left=5,top=150,right=245,bottom=500,width=lambda:240,height=lambda:350)
  c.roots.return_value=[NS(text=lambda:texto)]
  desk=Mock();desk.window.return_value.descendants.return_value=[c]
  self.mods={'pywinauto':NS(Desktop=Mock(return_value=desk)),'win32gui':NS(GetWindowRect=lambda h:(0,0,1000,700))}
  return x,c
 def test_raiz_nativa_confirma_sem_nova_consulta(self):
  x,c=self.preparar('1614023-76.2018.8.26.0090')
  with patch.dict(sys.modules,self.mods),patch.object(m.navegacao,'conferir_pagina'):
   self.assertTrue(x.conferir_raiz_digitalizacao(7,'16140237620188260090'))
  x.pg.press.assert_not_called();x.pg.screenshot.assert_not_called()
 def test_divergencia_clara_bloqueia(self):
  x,c=self.preparar('1614023-76.2018.8.26.0090')
  with patch.dict(sys.modules,self.mods),patch.object(m.navegacao,'conferir_pagina'):
   with self.assertRaisesRegex(RuntimeError,'Processo divergente'):x.conferir_raiz_digitalizacao(7,'15000180720198260090')
 def test_raiz_sem_texto_usa_so_primeira_linha_da_arvore(self):
  x,c=self.preparar('');c.roots.return_value=[]
  with patch.dict(sys.modules,self.mods),patch.object(m.navegacao,'conferir_pagina'),patch.object(m,'ler_arvore_com_ocr_windows',return_value=[{'text':'1614023-76.2018.8.26.0090'}]):
   self.assertTrue(x.conferir_raiz_digitalizacao(7,'16140237620188260090'))
  x.pg.screenshot.assert_called_once_with(region=(6,151,238,32))

class Entrada(Base):
 def test_falha_ocr_dos_campos_pode_ser_confirmada_pela_raiz(self):
  x=self.motor;x.verificar=Mock()
  x.fechar_dialogo_pendencias_sem_encerrar=Mock()
  x.localizar_rotulo_processo=Mock(return_value=NS(left=5,top=130))
  x.pg=NS(size=lambda:(1280,720),screenshot=Mock())
  x.conferir_raiz_digitalizacao=Mock(return_value=True)
  desk=Mock();desk.window.return_value.descendants.return_value=[]
  with patch.dict(sys.modules,pywinauto=NS(Desktop=Mock(return_value=desk))),patch.object(m.navegacao,'localizar_pagina',return_value=7),patch.object(m.navegacao,'conferir_pagina'),patch.object(m,'ler_arvore_com_ocr_windows',return_value=[{'left':0,'top':0,'text':'1500018-07.2019.8.26.0090'}]):
   x.conferir_processo_recuperado({'processo':'1614023-76.2018.8.26.0090'},autos=False)
  x.conferir_raiz_digitalizacao.assert_called_once_with(7,'16140237620188260090')
  self.assertFalse(x._exigir_reconferencia)
 def test_rotulo_ambiguo_tambem_permite_raiz(self):
  x=self.motor;x.fechar_dialogo_pendencias_sem_encerrar=Mock()
  x.localizar_rotulo_processo=Mock(side_effect=RuntimeError('Mais de um alvo'))
  x.conferir_raiz_digitalizacao=Mock(return_value=True)
  with patch.dict(sys.modules,pywinauto=NS(Desktop=Mock())),patch.object(m.navegacao,'localizar_pagina',return_value=7),patch.object(m.navegacao,'conferir_pagina'):
   x.conferir_processo_recuperado({'processo':'1614023-76.2018.8.26.0090'},autos=False)
  x.conferir_raiz_digitalizacao.assert_called_once_with(7,'16140237620188260090')
  self.assertFalse(x._exigir_reconferencia)
if __name__=='__main__':unittest.main()
