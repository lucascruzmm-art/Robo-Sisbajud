import unittest
from types import SimpleNamespace as NS
from unittest.mock import Mock
import inicializacao_interface as i
class Variavel:
 def __init__(self,v):self.valor=v
 def set(self,v):self.valor=v
 def get(self):return self.valor
class Abertura(unittest.TestCase):
 def test_desmarca_funcoes_e_preserva_opcoes_operacionais(self):
  compartilhada=Variavel(True)
  app=NS(acoes_vars={'juntada':Variavel(True),'peticoes':compartilhada},sisbajud_vars={'relacionamento':Variavel(True)},subopcoes_vars={'sigilo':{'peticao':compartilhada,'decisao':Variavel(True)}},grupos_vars={'sigilo':Variavel(True)},desdobrar_opcoes_vars={'resultado':Variavel(True)},consulta_relacionamento=Variavel(True),consulta_nome=Variavel(True),inicio=Variavel(True),ignorar_erros_var=Variavel(True),root=Mock(),atualizar_opcoes=Mock())
  i.preparar(app)
  for v in [app.acoes_vars['juntada'],compartilhada,app.sisbajud_vars['relacionamento'],app.subopcoes_vars['sigilo']['decisao'],app.grupos_vars['sigilo'],app.desdobrar_opcoes_vars['resultado'],app.consulta_relacionamento,app.consulta_nome]:self.assertFalse(v.get())
  self.assertTrue(app.inicio.get());self.assertTrue(app.ignorar_erros_var.get());app.root.state.assert_called_once_with('zoomed');app.atualizar_opcoes.assert_called_once()
if __name__=='__main__':unittest.main()
