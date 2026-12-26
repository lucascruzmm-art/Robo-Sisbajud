import unittest
from unittest.mock import Mock
from test_digitacao_1463 import motor,m
import cnj_digitalizacao as c
from unittest.mock import patch
import entrada_processo as ep

class Test(unittest.TestCase):
 def setUp(self):
  self.enterContext(patch.object(ep,'campo',return_value=10))
  self.enterContext(patch.object(ep,'destino_tab',return_value=True))
  self.enterContext(patch.object(ep.campos_autos,'texto_nativo',side_effect=lambda h:self.x.pg.write.call_args.args[0]))
  self.x=x=motor(Mock())
  x.acoes_integradas=('juntada',)
  x.log=x.aguardar_fim_aviso=Mock()
  self.r={'processo':'1596830-48.2018.8.26.0090'}
 def test_outra_unidade(self):
  self.x.carregar_processo({'processo':'1596830-48.2018.8.26.0001'})
  self.x.pg.write.assert_called_once_with('15968304820188260001',interval=.05)
 def test_erro(self):
  self.x.pg.write.side_effect=[m.continuidade.NumeroInexistente(12),None]
  self.x.carregar_processo(self.r)
  self.assertEqual(self.x.limpar_para_proximo.call_count,2)
  self.x.conferir_processo_recuperado.assert_called_once_with(self.r,autos=False)
 def test_limite(self):
  self.x.pg.write.side_effect=m.continuidade.NumeroInexistente(12)
  with self.assertRaises(m.continuidade.NumeroInexistente):self.x.carregar_processo(self.r)
  self.assertEqual(self.x.pg.write.call_count,2)
  self.assertFalse(self.x._digitando_cnj)
 def test_divergente(self):
  self.x.pg.write.side_effect=[m.continuidade.SelecaoProcessos(12),None]
  self.x.conferir_processo_recuperado.side_effect=RuntimeError('divergente')
  with self.assertRaises(RuntimeError):self.x.carregar_processo(self.r)
 def test_aviso(self):
  self.assertTrue(m.continuidade.numero_inexistente('Número do processo inexistente'))
  self.assertFalse(m.continuidade.numero_inexistente('Deseja salvar?'))
 def test_selecao(self):
  c=m.continuidade
  j=c.Janela(1,2,'Seleção de Processos',botoes=[c.Botao(3,'OK')])
  self.assertIsNone(c.botao_dispensa(j,'desconhecida'))
  j.botoes.append(c.Botao(4,'&Fechar'))
  self.assertEqual(c.botao_dispensa(j,'desconhecida').hwnd,4)
  self.x.pg.write.side_effect=[c.SelecaoProcessos(1),None]
  self.x.carregar_processo(self.r)
  self.assertEqual(self.x.pg.write.call_count,2)
  self.x.pg.write.assert_called_with('15968304820188260090',interval=.05)
  self.x.conferir_processo_recuperado.assert_called_once()
 def test_normal(self):
  self.x.carregar_processo(self.r)
  self.x.pg.write.assert_called_once_with('15968304820188260090',interval=.05)
  self.x.conferir_processo_recuperado.assert_called_once_with(self.r,autos=False)
