# Robô Sisbajud 1.4.50

A tabela mostra Status ao lado de Código sempre que Juntar documento estiver selecionado. Com Juntada e Alterar observação juntas, há apenas uma coluna Status na interface.

Na planilha de entrada, o campo pode ter o cabeçalho STATUS, RESULTADO ou OBSERVAÇÃO, com normalização de acentos e caixa. Com uma única coluna, o valor alimenta a classificação da juntada e o texto da observação; edições do Status na interface atualizam ambos. A classificação e os códigos da juntada mantêm as regras existentes.

A compatibilidade com planilhas antigas que possuem Status e uma Observação própria em colunas separadas permanece. Os resultados de execução continuam separados dos dados de entrada.

Testes com arquivos XLSX cobrem os três cabeçalhos, Juntada sozinha, Observação sozinha, funções conjuntas, edição do valor compartilhado e exibição única da coluna ao lado do código.
