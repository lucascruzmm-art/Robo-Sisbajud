import unittest
from unittest.mock import Mock,call
from test_preparo_1460 import m

def motor(pg):
    x=object.__new__(m.MotorIntegrado)
    x._ponto_juntada=(20,20)
    x.log=Mock()
    x.pg=pg
    x.verificar=x.etapa=x.aguardar=x.tecla=x.clicar_campo_processo=Mock()
    x.limpar_para_proximo=Mock()
    x.conferir_processo_recuperado=Mock()
    x.localizar=Mock(return_value=None)
    x.tela_atual='digitalizacao'
    x.pendencias_vistas=1
    return x

from unittest.mock import patch
import entrada_processo as ep

class Digitacao(unittest.TestCase):
    def test_consulta_reconsulta_e_transicao(self):
        x=motor(Mock())
        self.enterContext(patch.object(ep,'campo',return_value=10))
        self.enterContext(patch.object(ep,'destino_tab',return_value=True))
        self.enterContext(patch.object(ep.campos_autos,'texto_nativo',side_effect=lambda h:x.pg.write.call_args.args[0]))
        x.acoes_integradas=('juntada','peticoes')
        eventos=Mock()
        eventos.attach_mock(x.limpar_para_proximo,'limpar')
        eventos.attach_mock(x.pg.write,'digitar')
        reg={'processo':'0000012-34.2025.8.26.0090'}
        for _ in range(2):
            x.carregar_processo(reg)
        x.acoes_integradas=('transicao','juntada')
        x.carregar_processo({'processo':'0000013-56.2025.8.26.0090'})
        self.assertEqual(eventos.mock_calls,
            [call.limpar(),call.digitar('00000123420258260090',interval=.05)]*2+
            [call.limpar(),call.digitar('00000135620258260090',interval=.05)])
