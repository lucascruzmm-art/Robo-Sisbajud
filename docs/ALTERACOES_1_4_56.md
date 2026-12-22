# Robô Sisbajud 1.4.56

Na atualização da Digitalização após o Cadastro de Petições, aguarda a mesma página ficar disponível por até 15 segundos, terminando antes quando pronta. Pode reativar a página conhecida sem fechar outros formulários. A espera ocorre dentro da tentativa, evitando consumir recuperações imediatamente após a reconsulta.

Após cadastro fechado e todas as petições com estado identificado, preserva o ponto de atualização com referência ao mesmo registro, página e motor de petições. Guarda se a reconsulta já foi enviada e se a árvore já foi atualizada. Uma retomada não reabre o cadastro nem repete Limpar/consulta quando essa consulta já foi enviada.

A recuperação conserva a Digitalização e a juntada concluída. A contagem das retiradas salvas usa a base anterior à atualização para não somar novamente o mesmo resultado. A retomada normal continua somente com as funções selecionadas; liberação permanece dependente da conclusão do sigilo.

A parada manual, erros de sessão/conexão e indisponibilidade persistente não são convertidos em sucesso. O critério de salvamento por envio autorizado da 1.4.55 permanece.

Testes cobrem espera condicional, limite de espera, parada manual, atualização sem nova consulta, retomada sem cadastro e contagem estável. Ensaio Windows verifica página nativa temporariamente desabilitada, sem consulta ou fechamento. Validação no SAJ real pendente.
