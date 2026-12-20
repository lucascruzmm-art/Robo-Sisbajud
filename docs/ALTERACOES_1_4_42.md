# Robô Sisbajud 1.4.42

Quando os campos não confirmarem o processo na recuperação da Digitalização, a rotina passa a ler o CNJ completo na raiz da árvore superior da mesma página. A leitura nativa é tentada primeiro e a primeira linha da árvore pode ser lida visualmente como alternativa.

A confirmação exige o número completo e exato. Uma raiz claramente divergente bloqueia a execução no processo incorreto. Leituras nativas completas divergentes nos campos também bloqueiam a confirmação. O texto esperado e as leituras dos campos e da raiz são registrados no log.

A janela conhecida de Pendências e Prazos é tratada antes da reconferência. Se nenhum caminho confirmar o processo, permanece a recuperação controlada com checkpoints e resultados por função.

Testes de raiz exata/divergente, ausência de número completo, leitura visual restrita à árvore e entrada normal da recuperação com OCR dos campos não conferido. Validação no SAJ real pendente.
