import sys
import unittest
from unittest.mock import Mock, patch
from types import SimpleNamespace as NS
from retorno_fluxo import resultado_unico,tentar
from editor_observacao import EditorConferido
from PIL import Image

CNJ='1234567-89.2025.8.26.0090'
linha=dict(text=CNJ,top=20,left=30,width=110,height=10)
rodape=dict(text='Mostrando 1 de 1',top=80,left=55,width=65,height=10)


class TestRetorno(unittest.TestCase):
    def test_resultado(self):
        self.assertTrue(resultado_unico([linha,rodape],CNJ))
        for l in [[linha,linha,rodape],[linha,dict(rodape,text='Mostrando 1 de 10')],
                  [dict(linha,text=CNJ[:-1]),rodape],[rodape]]:
            self.assertIsNone(resultado_unico(l,CNJ))

    def test_tela(self):
        w,p,m=Mock(),Mock(),Mock()
        m.pid_saj=23
        m.janela_consulta.handle=1
        m.area_linha_resultado=(10,10,200,100)
        m._processo_consulta=CNJ
        m.pg.screenshot.return_value=Image.new('RGB',(200,100))
        m.ler_ocr_consulta.return_value=[linha,rodape]
        p.GetWindowThreadProcessId.return_value=(10,23)
        w.GetForegroundWindow.return_value=2
        w.GetWindowText.return_value='spForm'
        w.GetAncestor.return_value=1
        w.WindowFromPoint.return_value=1
        w.GetWindow.return_value=0
        w.SetForegroundWindow.side_effect=lambda h:setattr(w.GetForegroundWindow,'return_value',h)
        with patch.dict(sys.modules,win32gui=w,win32process=p):
            w.IsWindowEnabled.return_value=False
            self.assertFalse(tentar(m))
            w.IsWindowEnabled.return_value=True
            w.EnumChildWindows.side_effect=lambda h,cb,k:cb(3,None)
            self.assertFalse(tentar(m))
            w.EnumChildWindows.side_effect=None
            w.SetForegroundWindow.assert_not_called()
            self.assertTrue(tentar(m))
            w.SetForegroundWindow.assert_called_once_with(1)
            m.pg.click.assert_not_called()

    def test_retomada(self):
        m=Mock()
        r=dict(processo=CNJ,status='A',_progresso_obs={},_iid_lote=2)
        m.verificar_foco_consulta.side_effect=[RuntimeError('sem foco'),None,None]
        with self.assertRaises(RuntimeError):
            EditorConferido.processar(m,r)
        m.clicar.reset_mock()
        EditorConferido.processar(m,r)
        self.assertEqual(m.consultar_processo.call_count,2)
        self.assertEqual(m.selecionar_processo.call_count,2)
        self.assertEqual(m.clicar.call_args_list[0].args[0],'obs_editar')
        r['status']='B'
        m.clicar.reset_mock()
        EditorConferido.processar(m,r)
        self.assertEqual(m.clicar.call_args_list[0].args[0],'obs_limpar')

    def test_mesmo_texto_outro_processo_nao_reutiliza_limpeza(self):
        m=Mock()
        estado={}
        r=dict(processo=CNJ,status='A',_progresso_obs=estado,_iid_lote=3)
        m.verificar_foco_consulta.side_effect=[RuntimeError('sem foco'),None]
        with self.assertRaises(RuntimeError):
            EditorConferido.processar(m,r)
        m.clicar.reset_mock()
        r['processo']='1234567-89.2024.8.26.0090'
        EditorConferido.processar(m,r)
        self.assertEqual(m.clicar.call_args_list[0].args[0],'obs_limpar')

    def test_preparar_proximo(self):
        import test_saj_continuidade as base
        motor=Mock()
        motor._acao_gravacao_incerta=None
        motor.observador._processo_consulta=CNJ
        motor.supervisor.leitor.ler.return_value=None
        motor.observador.leitor_editor.editor.return_value=None
        recuperar=base.m.MotorIntegrado.fluxo_seguro_apos_spform
        self.assertFalse(recuperar(motor,dict(processo='outro')))
        motor._acao_gravacao_incerta='observacao'
        self.assertFalse(recuperar(motor,dict(processo=CNJ)))
        motor.observador.nova_pesquisa.assert_not_called()
        motor._acao_gravacao_incerta=None
        self.assertTrue(recuperar(motor,dict(processo=CNJ)))
        motor.observador.nova_pesquisa.assert_called_once()
