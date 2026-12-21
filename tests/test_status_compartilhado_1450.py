import sys,tempfile,unittest
from pathlib import Path
from openpyxl import Workbook
from unittest.mock import Mock
sys.path.insert(0,str(Path(__file__).resolve().parent))
import test_proximo_autos_1422 as anterior
import resultados_saj
m=anterior.m
PROCESSO='1506296-66.2022.8.26.0090'
class Status(unittest.TestCase):
 def test_aliases_juntada_e_observacao(self):
  with tempfile.TemporaryDirectory() as pasta:
   p=Path(pasta);(p/(PROCESSO+'.pdf')).write_bytes(b'%PDF-1.4\n')
   for cabecalho in ('STATUS','RESULTADO','OBSERVAÇÃO','Observacao'):
    for acoes in (('juntada',),('observacao',),('juntada','observacao')):
     with self.subTest(cabecalho=cabecalho,acoes=acoes):
      wb=Workbook();wb.active.append(['Processo',cabecalho]);wb.active.append([PROCESSO,'PARCIAL']);wb.save(p/'entrada.xlsx');wb.close()
      r=m.ler_planilha(p/'entrada.xlsx',pasta,acoes)[0]
      self.assertFalse(r['erro']);self.assertEqual(r['status'],'PARCIAL')
      if 'juntada' in acoes:self.assertEqual(r['codigo'],'939')
      if 'observacao' in acoes:
       self.assertEqual(r['observacao'],'PARCIAL');self.assertFalse(r['_observacao_propria'])
       editado=m.aplicar_status(r,'NEGATIVO',acoes)
       self.assertEqual(editado['observacao'],'NEGATIVO')
       if 'juntada' in acoes:self.assertEqual(editado['codigo'],'938')
 def test_coluna_unica_ao_lado_codigo(self):
  classe=resultados_saj.criar_aplicativo(object,{})
  for acoes in (('juntada',),('juntada','observacao')):
   app=object.__new__(classe);app.acoes_vars={a:Mock(get=Mock(return_value=a in acoes)) for a in resultados_saj.ORDEM};app.tabela=Mock();app.desenhar_resultados_saj=Mock();app.atualizar_colunas_saj()
   colunas=app.tabela.configure.call_args.kwargs['displaycolumns']
   self.assertEqual(colunas.count('status'),1);self.assertEqual(colunas.index('codigo'),colunas.index('status')+1)
if __name__=='__main__':unittest.main()
