import unittest,sys
from types import SimpleNamespace as NS
from unittest.mock import Mock,patch
from test_cadastro_cortado_1425 import Cadastro,m,c

class Salvar(Cadastro):
 def test_estado_acessivel_precede_imagem_e_wrapper_nativo(self):
  box=NS(left=230,top=650,width=60,height=20)
  with patch.object(c,'salvar_acessivel',return_value=(0,box,False)):
   self.assertIsNone(self.x.localizar_em_captura('salvar',None))
 def test_aguarda_sem_pausa_fixa_quando_estado_e_explicito(self):
  with patch.object(self.x,'salvar_nativo',return_value=(6,None,False)):
   self.x.aguardar_saj_apos_salvar()
  self.assertEqual(self.clock,0)
 def test_salvar_ativo_continua_sendo_ativo(self):
  box=NS(left=230,top=650,width=60,height=20)
  with patch.object(c,'salvar_acessivel',return_value=(0,box,True)):
   self.assertIs(self.x.localizar_em_captura('salvar',None),box)
 def test_falha_do_provedor_permite_alternativa(self):
  with patch.dict(sys.modules,pywinauto=NS(Desktop=Mock(side_effect=Exception('provedor indisponível')))):
   self.assertIsNone(c.salvar_acessivel(2))
 def test_api_le_estado_desabilitado_do_botao(self):
  botao=Mock();botao.window_text.return_value='&Salvar';botao.handle=0
  botao.rectangle.return_value=NS(left=10,top=20,width=lambda:50,height=lambda:20)
  botao.is_enabled.return_value=False
  desk=Mock();desk.window.return_value.descendants.return_value=[botao]
  with patch.dict(sys.modules,pywinauto=NS(Desktop=Mock(return_value=desk))):
   self.assertFalse(c.salvar_acessivel(2)[2])

if __name__=='__main__':unittest.main()
