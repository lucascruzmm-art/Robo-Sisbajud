# Robô Sisbajud 1.4.41

Após a liberação, o fechamento da Digitalização executa o retorno de foco à página documental reconhecida. Esse retorno também ativa a página quando a moldura principal do SAJ já está em primeiro plano.

Se o cadastro de petições continuar aberto após o primeiro comando Fechar, há uma tentativa adicional de Alt+F no mesmo cadastro habilitado e com contexto conferido. A função confirma o fechamento antes de atualizar o processo.

Na recuperação, o processo carregado é reaproveitado quando sua referência foi preservada. Se a identidade da página/processo se perdeu, a próxima preparação limpa e consulta o mesmo número, preservando os checkpoints das funções concluídas e evitando repetir a leitura numérica da página indefinidamente.

Testes cobrem retorno de foco antes do fechamento, alternativa de Alt+F, recuperação com identidade perdida e independência das funções. O modo de salvamento e espera de até 2,5 segundos aprovado para teste permanece vigente. Validação no SAJ real pendente.
