"""Limpeza idempotente do campo Processo; nunca reutilizar para liberar/observar."""
import time

TEMPO_CLIQUE = 2
TEMPO_ATALHO = 5
INTERVALO = .1


def limpar_processo(motor, *, conferir, ler_vazio, clicar, atalho):
    """Callbacks pertencem à mesma tela; só retorna com campo vazio confirmado.

    clicar retorna 'clique' ou 'atalho'. O atalho pode ser usado diretamente
    quando o botão não está acessível. Falha/pausa nunca vira sucesso.
    """
    ultima_leitura=None
    def vazio():
        nonlocal ultima_leitura
        motor.verificar()
        conferir()
        ultima_leitura=ler_vazio()
        return ultima_leitura is True

    if vazio():
        motor.log('Campo Processo já vazio; pronto para o próximo número.')
        return
    conferir()
    via = clicar()
    if via not in ('clique', 'atalho'):
        raise RuntimeError('Via de limpeza não confirmada; próximo número ainda não preenchido.')
    limite = time.monotonic() + (TEMPO_ATALHO if via == 'atalho' else TEMPO_CLIQUE)
    while True:
        if vazio():
            motor.log('Campo Processo vazio confirmado; seguir imediatamente para o próximo número.')
            return
        restante = limite - time.monotonic()
        if restante <= 0:
            if via == 'clique':
                conferir()
                motor.log('Limpeza por clique não confirmada; tentar Alt+L uma vez no mesmo formulário.')
                atalho()
                via = 'atalho'
                limite = time.monotonic() + TEMPO_ATALHO
                continue
            motor.log('Limpeza: leitura do campo inconclusiva; não foi possível verificar o conteúdo.' if ultima_leitura is None else 'Limpeza: o campo ainda contém número ou conteúdo não vazio.')
            raise RuntimeError('Limpeza do campo Processo não confirmada após Limpar/Alt+L; próximo número ainda não preenchido.')
        motor.aguardar(min(INTERVALO, restante))
