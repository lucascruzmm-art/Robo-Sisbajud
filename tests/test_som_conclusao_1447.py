import sys, unittest
from types import SimpleNamespace as NS
from unittest.mock import Mock, patch
import aviso_sonoro as som
import controle_execucao as controle

class SomConclusao(unittest.TestCase):
    def setUp(self):
        classe=controle.criar_aplicativo(object,{'tk':NS(),'principal':NS(ttk=NS())})
        self.app=object.__new__(classe)
        self.app.executando=False
        self.app.parar=NS(motivo='',pendentes=lambda:[])
        self.app.estado=Mock()
        self.app.mostrar_aviso=Mock()
        self.app.fechar_aviso_controle=Mock()
        self.app.atualizar_botao_retomar=Mock()
        self.app.mostrar_escolha_continuacao=Mock()

    def test_um_sinal(self):
        beep=Mock()
        with patch.dict(sys.modules,winsound=NS(Beep=beep)):
            som.tocar_uma_vez()
        beep.assert_called_once_with(1100,350)

    def test_thread_sem_bloquear_interface(self):
        with patch.object(som.threading,'Thread') as thread:
            som.avisar_conclusao()
        thread.assert_called_once_with(target=som.tocar_uma_vez,daemon=True)
        thread.return_value.start.assert_called_once()

    def test_audio_indisponivel(self):
        with patch.dict(sys.modules,winsound=NS(Beep=Mock(side_effect=RuntimeError('sem áudio')))):
            som.tocar_uma_vez()

    def test_uma_notificacao_por_lote(self):
        with patch.object(som,'avisar_conclusao') as fim,patch.object(som,'avisar_erro') as erro:
            self.app._apos_encerramento('CONCLUIDO')
            self.app._apos_encerramento('CONCLUIDO')
            fim.assert_called_once()
            erro.assert_not_called()
            self.app._controle_alerta_conclusao_emitido=False
            self.app._apos_encerramento('CONCLUIDO')
            self.assertEqual(fim.call_count,2)

    def test_pausa_e_interrupcao_sem_som_de_conclusao(self):
        with patch.object(som,'avisar_conclusao') as fim:
            for estado in ('PAUSADO','INTERROMPIDO'):
                self.app._apos_encerramento(estado)
            fim.assert_not_called()

    def test_erro_mantem_aviso_triplo(self):
        self.app.parar.motivo='SAJ'
        with patch.object(som,'avisar_conclusao') as fim,patch.object(som,'avisar_erro') as erro:
            self.app._apos_encerramento('INTERROMPIDO')
            erro.assert_called_once()
            fim.assert_not_called()

    def test_em_execucao_nao_avisa(self):
        self.app.executando=True
        with patch.object(som,'avisar_conclusao') as fim:
            self.app._apos_encerramento('CONCLUIDO')
            fim.assert_not_called()

if __name__=='__main__':unittest.main()
