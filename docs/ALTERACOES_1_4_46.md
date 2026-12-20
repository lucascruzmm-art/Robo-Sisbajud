# Robô Sisbajud 1.4.46

Antes de fechar o cadastro de petições conhecido, aguarda sua disponibilidade por até 5 segundos, terminando antes quando ele está pronto. Pode devolver o foco do próprio robô ou do SAJ principal ao cadastro identificado.

A espera ocorre dentro da mesma tentativa, evitando esgotar recuperações no mesmo instante enquanto o cadastro ainda está temporariamente bloqueado. Uma mudança transitória entre a conferência e o comando de fechamento também pode usar essa espera uma vez antes de repetir Fechar.

A recuperação usa o cadastro já identificado quando disponível. São preservadas as verificações de janela/processo, a parada manual e a pausa quando a tela continua indisponível. A espera de processamento de Salvar segue com teto de 2,5 segundos no modo de teste aprovado.

Testes cobrem ocupação transitória, contexto bloqueado, limite de espera, cadastro já fechado e parada manual. Validação no SAJ real pendente.
