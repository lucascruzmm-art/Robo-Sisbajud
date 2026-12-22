import sys,unittest
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import Mock,patch
sys.path.insert(0,str(Path(__file__).resolve().parent))
import atualizacao_documental as d
import test_atualizacao_digital_1437 as anterior
m=anterior.m
class Espera(unittest.TestCase):
 def setUp(self):
  self.clock=0;self.motor=NS(etapa=Mock(),verificar=Mock(),log=Mock(),aguardar=self.esperar,reativar_documentos_apos_peticoes=Mock())
 def esperar(self,t):self.clock+=t
 def test_pronta_segue_sem_pausa(self):
  with patch.object(d.time,'monotonic',lambda:self.clock):self.assertEqual(d.aguardar(self.motor,7,Mock()),7)
  self.assertEqual(self.clock,0)
 def test_bloqueio_temporario_dentro_mesma_tentativa(self):
  def conferir(*a):
   if self.clock<1:raise RuntimeError('A página do SAJ está bloqueada ou outra janela está ativa; atalho não enviado.')
  with patch.object(d.time,'monotonic',lambda:self.clock):self.assertEqual(d.aguardar(self.motor,7,conferir),7)
  self.assertLess(self.clock,1.2);self.motor.reativar_documentos_apos_peticoes.assert_called_with(7)
 def test_persistente_tem_limite(self):
  with patch.object(d.time,'monotonic',lambda:self.clock),self.assertRaisesRegex(RuntimeError,'15 segundos'):
   d.aguardar(self.motor,7,Mock(side_effect=RuntimeError('A página do SAJ está bloqueada')))
  self.assertAlmostEqual(self.clock,15)
 def test_parada_manual_nao_e_absorvida(self):
  self.motor.verificar.side_effect=RuntimeError('parar')
  with self.assertRaisesRegex(RuntimeError,'parar'):d.aguardar(self.motor,7,Mock())

class Retomada(anterior.Atualizacao):
 def test_reconsulta_ja_enviada_nao_limpa_nem_digita_novamente(self):
  x=self.preparar();reg={'processo':'1500018-07.2019.8.26.0090'}
  x._atualizacao_peticoes=dict(registro=reg,pagina=7,consulta_enviada=True,atualizada=False)
  with patch.object(m.navegacao,'conferir_pagina'),patch.object(m.navegacao,'localizar_pagina',return_value=7):x.atualizar_digitalizacao(reg)
  x.limpar_para_proximo.assert_not_called();x.carregar_processo.assert_not_called();self.assertTrue(x._atualizacao_peticoes['atualizada'])
 def test_primeira_reconsulta_aguarda_contexto_sem_nova_consulta(self):
  x=self.preparar();reg={'processo':'1'};x._atualizacao_peticoes=dict(registro=reg,pagina=7,consulta_enviada=False,atualizada=False)
  x.reativar_documentos_apos_peticoes=Mock();x.aguardar=lambda t:self.clock.avancar(t)
  def conferir(*a):
   if x._atualizacao_peticoes['consulta_enviada'] and self.clock.t<1:raise RuntimeError('A página do SAJ está bloqueada')
  with patch.object(d.time,'monotonic',self.clock),patch.object(m.navegacao,'conferir_pagina',side_effect=conferir),patch.object(m.navegacao,'localizar_pagina',return_value=7):x.atualizar_digitalizacao(reg)
  x.limpar_para_proximo.assert_called_once();x.carregar_processo.assert_called_once_with(reg)
 def test_retomar_peticoes_nao_reabre_cadastro(self):
  x=self.motor;reg={'processo':'1'};pet=NS(resumo=lambda:'Petições conferidas',ativar_saj=Mock(),executar_no_processo_atual=Mock())
  x._atualizacao_peticoes=dict(registro=reg,pagina=7,motor=pet,consulta_enviada=True,atualizada=False)
  x.monitorar_pendencias=False;x.atualizar_digitalizacao=Mock();x.ativar_autos=Mock()
  with patch.object(m,'PeticoesIntegradas',side_effect=AssertionError('Não repetir cadastro')):x.retirar_sigilo_peticoes(reg)
  x.atualizar_digitalizacao.assert_called_once_with(reg);pet.executar_no_processo_atual.assert_not_called()
 def test_resumo_mesmo_motor_nao_soma_retirada_duas_vezes(self):
  x=self.motor;reg={'processo':'1'};x.resumos_acoes={};x.peticoes_correntes=NS(registro=reg,salvas=1,nao_identificadas=0,_resumo_base_atualizacao={})
  x.atualizar_resumo_acao(reg,'peticoes',None,{})
  x.atualizar_resumo_acao(reg,'peticoes',None,dict(x.resumos_acoes['peticoes']))
  self.assertEqual(x.resumos_acoes['peticoes']['quantidade'],1)
if __name__=='__main__':unittest.main()
