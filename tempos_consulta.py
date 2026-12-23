"""Medições locais por consulta. Não atribuir todo o tempo restante ao SAJ."""
from contextlib import contextmanager
from contextvars import ContextVar
import time

_atual = ContextVar('tempos_consulta', default=None)


@contextmanager
def medir(log, nome):
    estado = {'inicio':time.perf_counter(), 'pausas':0., 'etapas':[]}
    token = _atual.set(estado)
    try:
        yield
    finally:
        marcar('final')
        _atual.reset(token)
        log('[Tempos] ' + nome + ' | ' + ' | '.join(estado['etapas']))


def marcar(etapa):
    estado = _atual.get()
    if estado is None:
        return
    agora = time.perf_counter()
    total = agora - estado['inicio']
    if total >= .001 or etapa != 'final':
        estado['etapas'].append(f"{etapa} {total:.3f}s (pausas {estado['pausas']:.3f}s)")
    estado.update(inicio=agora, pausas=0.)


def dormir(segundos):
    estado = _atual.get()
    if estado is None:
        return time.sleep(segundos)
    inicio = time.perf_counter()
    time.sleep(segundos)
    estado['pausas'] += time.perf_counter() - inicio
