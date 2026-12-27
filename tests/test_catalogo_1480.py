import unittest
from threading import Event
from unittest.mock import Mock, patch
import catalogo_saj as cat
import travamento_saj as tr
from saj_continuidade import Janela, Botao


class Catalogo(unittest.TestCase):
    def setUp(self):
        tr._reinicios.clear()
        self.addCleanup(tr._reinicios.clear)
        self.d = Janela(123, 78, 'SAJ/PG5 - erro na aplicação',
                        'Descrição do erro:\nVariant or safe array index out of bounds.',
                        [Botao(1,'Visualizar relatório',False), Botao(2,'&OK')])
        self.j = Mock()
        self.j.erro_ativo.return_value = None
        self.j.saiu.return_value = False
        self.m = Mock(parar=Event(), fase='consulta', concluidas=['juntada'], acao_atual='sigilo')
        self.v = tr.Vigia(self.m, {}, self.j)
        self.v.registrar = Mock()
        self.v.fim.wait = Mock()
        self.leitor = Mock()
        self.v.incidente = ('SAJ-001', self.leitor, self.d)

    def test_texto(self):
        self.assertEqual(cat.avaliar(self.d,None),'SAJ-001')

    def test_ocr(self):
        self.d.texto=''
        self.assertEqual(cat.avaliar(self.d, lambda:'VARIANT OR SAFE ARRAY\nindex out of bounds.'),'SAJ-001')

    def test_outro(self):
        self.d.texto='Outro erro'
        self.assertIsNone(cat.avaliar(self.d, lambda:'Erro na aplicação'))

    def test_origem(self):
        self.d.pertence_saj=False
        self.assertIsNone(cat.avaliar(self.d,None))
        self.d.pertence_saj=True
        self.d.titulo='Informação'
        self.assertIsNone(cat.avaliar(self.d,None))

    def test_aviso_persistente_sem_ok(self):
        self.d.botoes = []
        self.j.forcar.side_effect=lambda:setattr(self.j.saiu,'return_value',True)
        self.v.reiniciar(0)
        self.v.registrar.assert_called_once()
        self.leitor.dispensar.assert_not_called()
        self.j.fechar.assert_not_called()
        self.j.forcar.assert_called_once()
        self.assertTrue(self.v.fechado)

    def test_sem_confirmar_saida(self):
        with self.assertRaises(RuntimeError):
            self.v.reiniciar(0)
        self.assertFalse(self.v.fechado)
        self.j.abrir.assert_not_called()

    def test_outra_regra(self):
        self.v.incidente = ('SAJ-002',self.leitor,self.d)
        with self.assertRaises(RuntimeError):
            self.v.reiniciar(0)
        self.j.forcar.assert_not_called()

    def test_vigia_independente(self):
        self.v.incidente = None
        self.j.erro_ativo.return_value = self.d
        self.j.forcar.side_effect=lambda:setattr(self.j.saiu,'return_value',True)
        self.v.executar()
        self.assertTrue(self.v.fechado)
        self.j.travada.assert_not_called()
        self.j.fechar.assert_not_called()
        self.j.forcar.assert_called_once()

    def test_primeira_linha(self):
        self.v.incidente = None
        self.v.reabrir = Mock(return_value=True)
        self.j.erro_ativo.return_value = self.d
        self.j.forcar.side_effect=lambda:setattr(self.j.saiu,'return_value',True)
        executar = Mock()
        with patch.object(tr,'os') as sistema, patch.object(tr,'Janela'), patch.object(tr,'Vigia',return_value=self.v):
            sistema.name='nt'
            with self.assertRaises(tr.Recuperado):
                tr.proteger(self.m, {'_iid_lote':1}, ['sigilo'], executar, Exception)
        self.j.forcar.assert_called_once()
        self.v.reabrir.assert_called_once()
        executar.assert_not_called()

    def test_emergencia(self):
        self.v.registrar.side_effect=self.m.parar.set
        self.v.reiniciar(0)
        self.j.forcar.assert_not_called()

    def test_mudou(self):
        self.j.vincular.side_effect=[None,RuntimeError()]
        with self.assertRaises(RuntimeError):
            self.v.reiniciar(0)
        self.leitor.dispensar.assert_not_called()
        self.j.fechar.assert_not_called()

        self.j.forcar.assert_not_called()

    def test_limite(self):
        tr._reinicios.extend([0,1,2])
        with self.assertRaises(RuntimeError):
            self.v.reiniciar(3)
        self.leitor.dispensar.assert_not_called()

        self.j.forcar.assert_not_called()

    def test_lote(self):
        self.v.incidente=None
        self.v.executar=Mock()
        self.v.reabrir=Mock(return_value=True)
        self.j.forcar.side_effect=lambda:setattr(self.j.saiu,'return_value',True)
        def executar(*args):
            tr.verificar_catalogo(self.leitor,self.d)
            self.fail('Ação continuou')
        with patch.object(tr,'os') as sistema, patch.object(tr,'Janela'), patch.object(tr,'Vigia',return_value=self.v):
            sistema.name='nt'
            with self.assertRaises(tr.Recuperado):
                tr.proteger(self.m,{'_iid_lote':1},['juntada','sigilo'],executar,Exception)
        self.m.registrar_resultado_funcao.assert_called_once()
        self.assertEqual(self.m.registrar_resultado_funcao.call_args.args[1],'sigilo')
        self.v.reabrir.assert_called_once()
        self.assertIsNone(self.m.observador.pid_saj)
