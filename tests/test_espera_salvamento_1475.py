import sys
import unittest
from unittest.mock import Mock,patch
from PIL import Image,ImageDraw
import espera_salvamento_saj as espera
from saj_continuidade import Supervisor
import juntada_pendente


class Espera(unittest.TestCase):
    def setUp(self):
        self.tempo=0.
        self.m=Mock()
        self.m.fase='salvar'
        self.m.supervisor=Supervisor(self.m,'.',leitor=Mock(),relogio=self.agora)
        self.m.supervisor.leitor.ler.return_value=None
        self.verificar=Mock()

    def agora(self):
        return self.tempo

    def dormir(self,d):
        self.tempo+=d

    def rodar(self,ler):
        espera.aguardar(self.m,(1,2,3),self.verificar,ler=ler,relogio=self.agora,dormir=self.dormir)

    def test_espera_longa(self):
        self.m.supervisor.fase_observada=self.m.fase
        with self.m.supervisor.prazo('teste',15):
            self.rodar(lambda *_:'ocupado' if self.tempo<1200 else 'pronto')
            self.m.supervisor.verificar()
        self.assertGreaterEqual(self.tempo,1200)
        self.assertGreater(self.verificar.call_count,1000)
        self.m.clicar.assert_not_called()
        self.m.tecla.assert_not_called()
        self.m.pausar_indisponibilidade.assert_not_called()

    def test_parada(self):
        def parar():
            if self.tempo>=2:raise InterruptedError()
        self.verificar=parar
        with self.assertRaises(InterruptedError):self.rodar(lambda *_:'ocupado')
        self.assertLess(self.tempo,2.2)

    def test_sem_atraso(self):
        for situacao in ('pronto','dialogo','fora'):
            self.rodar(lambda *_:situacao)
        self.assertEqual(self.tempo,0)

    def test_oscilacao(self):
        estados=iter(['ocupado','pronto','ocupado','fora','pronto','pronto'])
        self.rodar(lambda *_:next(estados))
        self.assertGreater(self.tempo,3.5)

    def test_painel(self):
        im=Image.new('RGB',(1018,256),'white')
        ImageDraw.Draw(im).rectangle((272,107,745,149),fill=(217,217,217))
        self.assertEqual(len(list(espera.faixa(im))),1)
        self.assertTrue(espera.aviso('Salvando documentos. Aguarde, essa operação pode levar alguns minutos.'))
        self.assertFalse(espera.aviso('Aguarde.'))
        self.assertFalse(espera.aviso('Erro ao salvar documentos.'))

    def test_janelas(self):
        w,p=Mock(),Mock()
        p.GetWindowThreadProcessId.return_value=(0,3)
        w.GetAncestor.side_effect=lambda h,k:2 if h==1 else h
        w.GetForegroundWindow.return_value=4
        w.GetWindowText.return_value='spForm'
        w.IsWindowEnabled.return_value=False
        with patch.dict(sys.modules,win32gui=w,win32process=p),patch.object(espera,'sem_resposta',return_value=True) as travado:
            self.assertEqual(espera.estado((1,2,3)),'ocupado')
            travado.return_value=False
            self.assertEqual(espera.estado((1,2,3)),'ocupado')
            w.GetWindowText.return_value='Login'
            self.assertEqual(espera.estado((1,2,3)),'dialogo')
            w.GetForegroundWindow.return_value=2
            self.assertEqual(espera.estado((1,2,3)),'ocupado')
            w.IsWindowEnabled.return_value=True
            w.IsIconic.return_value=False
            self.assertEqual(espera.estado((1,2,3)),'pronto')
            self.assertEqual(espera.estado((1,2,3),lambda _:True),'ocupado')
            with self.assertRaises(RuntimeError):espera.estado((1,2,5))

    def test_sem_reenvio(self):
        r=dict(processo='1',pdf='arquivo.pdf',codigo=938)
        pendente=dict(r,pagina=1,importado=True,envio_concluido=True,alvo_salvamento=(1,2,3))
        self.m._juntada_pendente=pendente
        self.m.esperar_salvamento_saj.side_effect=lambda *a,**kw:self.rodar(lambda *_:'ocupado' if self.tempo<600 else 'pronto')
        juntada_pendente.concluir(self.m,r,Mock(),Mock(),Mock())
        self.assertGreaterEqual(self.tempo,600)
        self.assertIsNone(self.m._juntada_pendente)
        self.m.clicar.assert_not_called()
