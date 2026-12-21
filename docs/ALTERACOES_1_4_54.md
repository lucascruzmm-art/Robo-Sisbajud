# Robô Sisbajud 1.4.54

Distingue a preparação de Salvar, o início do envio real e a confirmação do salvamento da juntada. A flag de envio é registrada no ponto anterior ao clique/atalho, depois das verificações do formulário; um bloqueio anterior não equivale a comando enviado.

A finalização aguarda contexto e estado da página por até 15 segundos, encerrando antes quando disponível. Tenta reativar somente a página conhecida, sem fechar modais ou outras aplicações. Bloqueio temporário depois do envio não provoca reimportação nem novo Salvar. Se o botão nativo está inativo na página identificada, confirma a conclusão. Sem estado nativo, mantém o critério anterior apenas quando o comando retorna sem erro.

A recuperação pode concluir somente o salvamento da importação identificada, registrar a juntada como concluída e continuar as funções selecionadas. Resultados e checkpoints anteriores permanecem. Progresso sem texto é aguardado somente na fase de confirmação do salvamento; diálogos de erro e parada manual mantêm seus tratamentos.

Se a confirmação continuar impossível, a pendência não é descartada nem a peça reimportada. Não há garantia de operação ininterrupta em indisponibilidade persistente do SAJ ou sessão expirada.

Testes cobrem bloqueios anteriores e posteriores ao envio, comando único, botão já inativo, parada manual e recuperação do checkpoint. Ensaio Windows simula a página temporariamente desabilitada após Salvar e verifica a continuação sem novo comando. Validação no SAJ real pendente.
