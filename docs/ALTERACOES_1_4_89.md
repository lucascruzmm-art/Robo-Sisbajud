## 1.4.89 para teste acompanhado

Base [1.4.88](https://github.com/lucascruzmm-art/Robo-Sisbajud/releases/tag/v1.4.88). A [1.4.84](https://github.com/lucascruzmm-art/Robo-Sisbajud/releases/tag/v1.4.84) continua disponível.

- Na Digitalização, em caso de dúvida persistente sobre o sigilo antes de liberar, o robô pode reconsultar o mesmo processo uma vez e confirmar o CNJ. A recuperação não repete a juntada nem a edição do sigilo. Se a dúvida persistir, a liberação permanece bloqueada.
- O histórico registra a região suspeita, as pontuações de texto e cadeado, o resultado do OCR localizado e o tempo da recuperação excepcional.
- A reconsulta após petições mantém a limpeza dupla e testa a busca curta de pendências com verificação da página, da árvore e do número do processo.
- Validar em lote acompanhado com e sem sigilo. Não repetir juntadas concluídas. O ganho de tempo depende do SAJ e do custo de confirmação do CNJ.
