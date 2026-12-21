import sys, unittest
from types import SimpleNamespace as NS
from unittest.mock import Mock,patch
from collections import namedtuple
import campos_autos as c
import resultados_saj as resultados
Box=namedtuple('Box','left top width height')

class Campos(unittest.TestCase):
 def setUp(self):
  self.ativo=1;self.texto='';self.classe='EDIT'
  self.rect={1:(0,0,1000,700),2:(0,70,1000,680),3:(4,110,80,126),4:(4,130,100,154),5:(110,130,200,154)}
  self.w=NS(GetForegroundWindow=lambda:self.ativo,IsWindow=lambda h:h in self.rect,IsWindowVisible=lambda h:True,IsWindowEnabled=lambda h:True,GetAncestor=lambda h,f:1 if h in self.rect else 99,GetWindowText=lambda h:'Processo' if h==3 else '',GetWindowRect=lambda h:self.rect[h],GetClassName=lambda h:self.classe,IsChild=lambda h,x:h==2 and x in (3,4,5),WindowFromPoint=lambda pt:3 if pt[1]<130 else 4,EnumChildWindows=lambda h,fn,e:[fn(x,e) for x in (3,4,5)])
  self.mods={'win32gui':self.w,'win32process':NS(GetWindowThreadProcessId=lambda h:(1,42 if h in self.rect else 99)),'pyscreeze':NS(Box=Box)}
 def ler(self):
  with patch.dict(sys.modules,self.mods),patch.object(c,'texto_nativo',return_value=self.texto):return c.vazio_nativo(2,Box(4,130,96,24))
 def test_rotulo_da_pagina_confirmada(self):
  with patch.dict(sys.modules,self.mods):self.assertEqual(c.rotulo_nativo(2),Box(4,110,40,16))
 def test_hit_test_da_legenda_pode_retornar_pagina(self):
  self.w.WindowFromPoint=lambda pt:2
  with patch.dict(sys.modules,self.mods):self.assertEqual(c.rotulo_nativo(2),Box(4,110,40,16))
 def test_campo_vazio_mesmo_com_foro_preenchido(self):self.assertTrue(self.ler())
 def test_numero_antigo_impede_proximo(self):
  self.texto='1586818-72.2018';self.assertFalse(self.ler())
 def test_mascara_sem_numero(self):
  self.classe='TMaskEdit';self.texto='       -  .    ';self.assertTrue(self.ler())
 def test_controle_customizado_sem_texto_nao_e_vazio(self):
  self.classe='TSpEdit';self.assertIsNone(self.ler())
 def test_sem_resposta_nao_e_vazio(self):
  self.texto=None;self.assertIsNone(self.ler())
 def test_outra_janela_nao_le(self):
  self.ativo=99;self.assertIsNone(self.ler())

class Colunas(unittest.TestCase):
 def test_somente_entradas_utilizadas(self):
  classe=resultados.criar_aplicativo(object,{})
  for acoes,entradas in [(('peticoes','sigilo','liberacao'),('processo',)),(('juntada',),('processo','status','codigo')),(('observacao',),('processo','status')),(('juntada','observacao'),('processo','status','codigo'))]:
   with self.subTest(acoes=acoes):
    app=object.__new__(classe);app.acoes_vars={a:NS(get=lambda a=a:a in acoes) for a in resultados.ORDEM};app.tabela=Mock();app.desenhar_resultados_saj=Mock()
    app.atualizar_colunas_saj()
    app.tabela.configure.assert_called_once_with(displaycolumns=entradas+tuple('func_'+a for a in resultados.ORDEM if a in acoes)+('resultado',))

if __name__=='__main__':unittest.main()
