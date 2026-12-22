# Robô Sisbajud 1.4.57

Ao iniciar um novo lote pelo controle integrado, pergunta se o usuário confirma executar toda a lista desde a primeira linha. O diálogo informa que ações anteriores poderão ser repetidas e orienta usar Continuar para retomar. A resposta padrão é Não.

Sim autoriza o reinício completo; no SAJ, processos com histórico anterior de juntada não são mais excluídos silenciosamente desse reinício confirmado. As validações de entrada continuam. A opção Não cancela o início e mantém o ponto de retomada. Continuar, Repetir erros e Seleção mantêm seus tratamentos próprios e não abrem a confirmação de reinício.

O reinício confirmado também pode partir de um lote pausado, desde que não haja execução ativa. A autorização é limitada à preparação desse novo lote e é limpa depois dela. O histórico anterior é preservado.

Testes cobrem confirmação, cancelamento, retomada, seleção, novos cliques e inclusão das primeiras linhas com histórico. Ensaio Windows aciona Sim e Não no diálogo nativo sem executar robôs.

A versão 1.4.56 permanece preservada como referência estável aprovada pelo usuário.
