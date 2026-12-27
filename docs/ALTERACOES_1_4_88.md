## 1.4.88 para validação acompanhada

Base [1.4.84](https://github.com/lucascruzmm-art/Robo-Sisbajud/releases/tag/v1.4.84). Preservadas a dupla limpeza, a recuperação do SAJ, as conferências de processo da versão de referência e a rotina de observação.

- Na juntada comum, a busca inicial de pendências passa de 2 s para 0,5 s. Se a página e o botão de importação ainda não estiverem disponíveis, a busca usa o tempo restante. Uma segunda verificação antes do clique pode cancelar a antecipação.
- O histórico mede o intervalo desde o Tab até a preparação da importação e até a localização final do botão. A meta de 1 s depende da resposta do ambiente.
- A ausência de sigilo exige reconferência com árvore estável no fim da rolagem, incluindo uma busca pelo rótulo e pelo cadeado em várias escalas. O OCR local é reservado a sinais ambíguos. A ausência de inventário nativo deixou de bloquear a operação por si só. Persistindo dúvida, a liberação fica bloqueada.
- Validar em lote curto acompanhado, com e sem sigilo, antes de executar lotes longos. Conferir juntadas anteriores antes de repetir linhas.
