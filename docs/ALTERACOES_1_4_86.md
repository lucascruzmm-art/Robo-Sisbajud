## Versão 1.4.86 para validação acompanhada

Base [1.4.84](https://github.com/lucascruzmm-art/Robo-Sisbajud/releases/tag/v1.4.84), com o editor de observação original, a limpeza duplicada e a recuperação do SAJ.

- Antes de dispensar o tratamento de sigilo e novamente antes de liberar, o robô exige fim da lista, CNJ completo e duas leituras nativas estáveis dos rótulos da árvore quando a imagem não identifica o grupo. O OCR pode detectar o grupo em controles sem inventário acessível.
- Se a ausência continuar inconclusiva, a linha fica pendente sem liberação e o lote pode seguir. Árvores virtuais ou incompatíveis podem produzir mais pendências.
- Na juntada, a verificação de pendências pode terminar antes se a página, a raiz do processo e o botão estiverem disponíveis. O robô reconfere antes da importação e registra o tempo do Tab até a preparação do clique.
- Validar no SAJ em lote curto supervisionado com e sem sigilo. A meta de um segundo depende do ambiente. O caso original não foi reproduzido no SAJ.
