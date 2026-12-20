# Robô Sisbajud 1.4.45

A localização do campo Processo no Fluxo tenta reconhecer imediatamente a aba Pesquisar ativa e o rótulo Processo na região esperada da tela atual. Confere a visibilidade do rótulo e do ponto do campo, a janela e o processo do Windows antes de fornecer a posição para preenchimento.

Se essa tentativa não confirmar o campo, executa a busca completa existente, incluindo posicionamento do painel. Os pontos são calculados a partir do reconhecimento atual.

Testes cobrem localização rápida, ausência da aba, campo encoberto, mudança de janela e prioridade da parada manual. O ganho de tempo no SAJ real depende do reconhecimento da tela.
