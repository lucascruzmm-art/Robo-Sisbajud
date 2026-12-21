import sys,unittest
from pathlib import Path
from unittest.mock import Mock,patch
sys.path.insert(0,str(Path(__file__).resolve().parent))
import test_saj_continuidade as b
import juntada_pendente as j
m=b.m
class Recuperar(b.Base):
 def test_recupera_so_salvar_e_atualiza_checkpoint(self):
  x=self.motor;x.verificar=Mock();x.registro_corrente={'processo':'1','pdf':'arquivo.pdf','codigo':'938','_iid_lote':'1'};x.acoes_integradas=('juntada','peticoes')
  x._juntada_pendente={'processo':'1','pdf':'arquivo.pdf','importado':True,'salvar_enviado':True}
  x.concluidas=[];x.tentadas=[];x.resultados_acoes=[];x.resumos_acoes={};x._falhas_funcoes={'juntada'};x.falhas_acoes=['Juntar PDF: confirmação indisponível'];x.juntar_pdf=Mock()
  def salvar(*a):x._juntada_pendente=None;return 'PDF juntado e salvo; código 938 informado'
  with patch.object(j,'concluir',side_effect=salvar),patch.object(m.principal,'gravar_historico'):
   x.recuperar_salvamento_juntada()
  self.assertIn('juntada',x.concluidas);self.assertNotIn('juntada',x._falhas_funcoes);self.assertEqual(x.falhas_acoes,[])
  x.juntar_pdf.assert_not_called();self.assertIn(('checkpoint_acao',('1','juntada',True)),self.eventos)
if __name__=='__main__':unittest.main()
