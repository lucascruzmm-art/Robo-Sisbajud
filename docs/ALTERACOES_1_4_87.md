## 1.4.87 para teste acompanhado

Base [1.4.84](https://github.com/lucascruzmm-art/Robo-Sisbajud/releases/tag/v1.4.84). Mantidos o editor de observação, a limpeza duplicada e a recuperação do SAJ.

- O inventário nativo passa a ser complementar. Quando indisponível, o robô reconfere a árvore por imagem e OCR local, verifica o CNJ, a estabilidade do painel e o último documento legível. A leitura é repetida se inconclusiva. Persistindo a dúvida, o robô bloqueia a liberação e registra a pendência para seguir o lote.
- A antecipação da importação também aceita a raiz do processo conferida visualmente. O log registra o tempo do Tab até a preparação do clique. O desempenho depende do SAJ e do OCR do Windows.
- Testar com e sem peças sigilosas em lote curto supervisionado. Não repetir juntadas já realizadas. A validação em ambiente real permanece pendente.
