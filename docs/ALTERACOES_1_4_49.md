# Robô Sisbajud 1.4.49

Nos Autos já reconhecidos, reaprende o rótulo Processo pelos controles nativos da própria página, com OCR restrito ao cabeçalho como alternativa. A falta de posição memorizada não aciona mais a busca de imagem da Digitalização. Após o Cadastro de Petições, reativa a página documental conhecida sem procurar novamente o rótulo da Digitalização.

Na confirmação de limpeza dos Autos, prioriza o texto nativo da primeira caixa do Processo e mantém a alternativa visual. Considera máscara sem dígitos quando exposta pelo controle e mantém o foro separado. Controles customizados que não expõem texto continuam exigindo leitura visual. Número anterior ou leitura inconclusiva não autorizam digitar o próximo processo. O diagnóstico distingue essas situações.

Essas correções permitem conservar a mesma janela dos Autos no fluxo normal entre processos. Fechar e reabrir permanece como recuperação quando não for possível confirmar uma tela segura. As regras da Digitalização, sigilo, liberação e resultados incertos são preservadas.

A tabela mostra Status somente quando Alterar observação está selecionado e Código somente quando Juntar documento está selecionado. Os dados são preservados quando as colunas ficam ocultas; os resultados por função e as barras de rolagem permanecem.

Testes cobrem reaprendizado do rótulo, retorno das petições, conteúdo nativo, máscaras, leitura inconclusiva e combinações de colunas. O ensaio nativo Windows verifica descoberta do campo sem âncora memorizada, preenchimento e limpeza mantendo o foro. Validação no SAJ real pendente.
