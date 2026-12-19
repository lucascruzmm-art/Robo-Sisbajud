# Robô Sisbajud 1.4.37

Na Digitalização, atualizar o processo passa a usar Limpar, confirmação de campo vazio e nova consulta do mesmo número. A árvore recarregada é usada para conferir decisões e liberar peças. A juntada confirmada fica preservada.

O procedimento também atende às demais chamadas de atualização da Digitalização. Nos Autos abertos pelo Fluxo, a atualização continua por F5.

Testes de reconsulta do mesmo número, bloqueio quando a limpeza falha e preservação da juntada. Validação no SAJ real permanece pendente.

Após confirmar o salvamento da última petição, o cadastro segue diretamente para Fechar/Alt+F, sem recarregar a última petição ou aguardar busca de imagem do botão Fechar. O objetivo é fechar em até 1 segundo após a confirmação, sujeito ao tempo de resposta do Windows/SAJ.
