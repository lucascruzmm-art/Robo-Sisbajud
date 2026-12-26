import unittest
from unittest.mock import Mock,patch
import entrada_processo as ep

class Entrada(unittest.TestCase):
    def setUp(self):
        self.n='15000010020258260090'
        self.m=Mock(_ponto_juntada=(2,2))
        self.f=self.enterContext(patch.object(ep,'campo',return_value=1))
        self.l=self.enterContext(patch.object(ep.campos_autos,'texto_nativo'))
        self.c=self.enterContext(patch.object(ep,'colar',return_value=True))
        self.d=self.enterContext(patch.object(ep,'destino_tab',return_value=True))

    def executar(self):
        ep.preencher(self.m,self.n,Mock())

    def test_ano(self):
        self.l.side_effect=['',self.n[:5],self.n[:-1],self.n[:13]]
        self.executar()
        self.m.pg.write.assert_called_with(self.n[:13],interval=.08)
        self.assertEqual(self.m.limpar_para_proximo.call_count,3)

    def test_sem_foco(self):
        self.f.return_value=None
        with self.assertRaises(RuntimeError): self.executar()
        self.m.pg.write.assert_not_called()
        self.c.assert_not_called()

    def test_divergente(self):
        self.l.return_value='9'*20
        with self.assertRaises(RuntimeError):self.executar()
        self.d.assert_not_called()

    def test_outra_unidade(self):
        self.n=self.n[:-1]+'1'
        self.l.return_value=''
        with self.assertRaises(RuntimeError): self.executar()
        self.assertEqual(self.m.pg.write.call_count,2)

    def test_foco_perdido(self):
        self.l.return_value=self.n
        self.d.return_value=False
        with self.assertRaises(RuntimeError):self.executar()

    def test_parada(self):
        self.m.verificar.side_effect=InterruptedError
        with self.assertRaises(InterruptedError):self.executar()
        self.m.pg.write.assert_not_called()
