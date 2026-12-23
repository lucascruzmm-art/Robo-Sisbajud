import unittest
from unittest.mock import Mock,patch
from types import SimpleNamespace as NS
import conferencia_sigilo as c
import test_funcoes_independentes_1429 as base
m=base.m
cnj='1500018-07.2019.8.26.0090'
numero='15000180720198260090'
regiao=(5,128,220,385)
def item(nome,*filhos):
 return NS(text=lambda:nome,children=lambda:list(filhos))
def arvore(*filhos):
 return NS(roots=lambda:[item(cnj,*filhos)])
def linha(texto):
 return dict(text=texto,left=60,top=362,width=86,height=13)

class Arvore(unittest.TestCase):
 def test_fim(self):
  self.assertEqual(c.interpretar_ocr([linha('Peças sigilosas')],regiao),(True,c.Caixa(65,490,86,13)))
  self.assertIsNone(c.interpretar_ocr([],regiao)[0])
  self.assertIsNone(c.interpretar_ocr([linha('Peças sigil...')],regiao)[0])
 def test_grupo_fechado(self):
  t=arvore(item('Decisão'),item('Peças sigilosas'))
  self.assertIs(c.inventario(t,3,numero,Mock()),True)
 def test_faltando(self):
  t=arvore(item('Petição'))
  self.assertIsNone(c.inventario(t,3,numero,Mock()))
  self.assertIsNone(c.inventario(t,2,'0'*20,Mock()))
  self.assertIsNone(c.inventario(arvore(item('')),2,numero,Mock()))
  self.assertEqual(c.inventario(t,2,numero,Mock()),('PETICAO',))
 def test_revalidar(self):
  x=NS(registro_corrente=dict(processo=cnj))
  prova=(4,regiao,numero,('DECISAO',))
  with patch.object(c,'contexto',return_value=4),patch.object(c,'nativo',side_effect=[('DECISAO',),True,None,('OUTRO',)]):
   self.assertTrue(c.revalidar(x,prova))
   for _ in range(3):self.assertFalse(c.revalidar(x,prova))
   x.registro_corrente['processo']='0'*20
   self.assertFalse(c.revalidar(x,prova))
 def test_nao_clica(self):
  x=object.__new__(m.MotorIntegrado)
  x.sem_pecas_sigilosas=True;x.verificar=Mock();x.clicar=Mock()
  x.selecionar_todas=Mock(return_value=regiao)
  with self.assertRaises(m.BloqueioLiberacao):x.liberar_pecas()
  x.clicar.assert_not_called()

class Pipeline(base.base.Base):
 def preparar(self):
  x=base.Funcoes.pipeline(self)
  x.ha_pecas_sigilosas=m.MotorIntegrado.ha_pecas_sigilosas.__get__(x)
  x.localizar_grupo_sigilo=Mock(return_value=None)
  x.arrastar_documentos_ate_fim=Mock(return_value=(5,128,225,513))
  x.aguardar=Mock()
  x.pg=NS(failSafeCheck=Mock(),screenshot=Mock(return_value=NS(tobytes=lambda:b'igual')),FailSafeException=KeyboardInterrupt)
  return x
 def executar(self,x,nomes,texto,acoes=('liberacao','observacao')):
  with patch.object(c,'contexto',return_value=4),patch.object(c,'nativo',return_value=nomes),patch.object(m,'ler_arvore_com_ocr_windows',return_value=[linha(texto)]):
   return base.Funcoes.executar(self,x,acoes)
 def test_ultima_linha_nao_encontrada_pela_imagem(self):
  x=self.preparar()
  r=self.executar(x,('PETICAO',),'Peças sigilosas',('juntada','peticoes','sigilo','liberacao','observacao'))
  x.retirar_sigilo_peticoes.assert_called_once();x.tratar_sigilo.assert_called_once()
  x.liberar_pecas.assert_not_called();x.mudar_observacao.assert_called_once()
  self.assertEqual(r['liberacao']['estado'],'Não concluído')
 def test_inconclusivo(self):
  x=self.preparar()
  self.executar(x,None,'Petição')
  x.liberar_pecas.assert_not_called();x.mudar_observacao.assert_called_once()
  self.assertEqual(x.aguardar.call_count,2)
 def test_nativo_veta(self):
  x=self.preparar();self.executar(x,True,'Decisão')
  x.liberar_pecas.assert_not_called()
 def test_confirmado(self):
  x=self.preparar();self.executar(x,('PETICAO',),'Petição')
  x.liberar_pecas.assert_called_once()
 def test_mudanca_antes_do_clique(self):
  x=self.preparar()
  x.sem_pecas_sigilosas=True
  x._prova_sem_sigilo=(4,regiao,numero,('DECISAO',))
  x.registro_corrente={'processo':cnj}
  x.verificar=Mock()
  x.clicar=Mock()
  x.selecionar_todas=Mock(return_value=regiao)
  with patch.object(c,'contexto',return_value=4),patch.object(c,'nativo',return_value=True) as ler,self.assertRaises(m.BloqueioLiberacao):
   m.MotorIntegrado.liberar_pecas(x)
  ler.assert_called_once()
  x.clicar.assert_not_called()
