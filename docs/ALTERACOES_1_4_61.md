# Robô Sisbajud 1.4.61

Mantém a preparação de código e pesquisa com pausas locais de 0,05 s. Após Enter no código, aguarda 1 s como na versão 1.4.58.

Se a janela ou o campo Nome estiver em atualização, o robô busca novamente os controles do mesmo SAJ até três vezes, com intervalos de 0,5 s. O reenvio automático fica bloqueado a partir do acionamento de Abrir ou Alt+A em caso de resultado incerto.

Na recuperação da Digitalização, quando o reconhecimento lê apenas os 13 primeiros dígitos, o robô tenta confirmar 8.26.0090 separadamente em uma ampliação da mesma captura. O prefixo sozinho não autoriza uma operação. A conferência pela árvore permanece disponível. Foro divergente bloqueia a operação. Em caso de divergência visual no prefixo, exige a confirmação completa pela árvore.

Após três reconferências inconclusivas do número no mesmo processo, as etapas documentais pendentes ficam registradas para revisão. A alteração de observação pode seguir com sua própria consulta.
