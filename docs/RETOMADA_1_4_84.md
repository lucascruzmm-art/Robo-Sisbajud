# Retomada do Robô Sisbajud a partir da 1.4.84

Decisão do usuário — usar a 1.4.84 como base do próximo desenvolvimento. Partir do código original da tag v1.4.84 (3a9310d0cac777dc3d5fd1dff4858a1be91be63a). Esta ramificação acrescenta apenas este registro. Preservar as versões posteriores para comparação, sem reaplicá-las em bloco.

[Instalador original](https://github.com/lucascruzmm-art/Robo-Sisbajud/releases/download/v1.4.84/Instalar_Robo_Sisbajud_1.4.84.exe). SHA-256 `30280d4aeb2c973c2784fd8f8da1ef140f1949dde9ac5ab480c74bc057e7c3d3`. Ao receber o aviso de nova versão, escolher “Lembrar depois”.

## O que já existe na base

Monitor de indisponibilidade com intervalos adaptativos de 0,25 / 0,5 / 1 / 5 s, registro do tempo suspenso, tratamento de SAJ-001, limpeza dupla e verificações de sigilo da época. A referência histórica de 61,92 s veio de outra amostra. Repetir a medição com processos novos. A base antecede as defesas adicionais contra leitura incompleta da árvore.

## Inventário para reimplementação seletiva

As versões 1.4.85 a 1.4.88 experimentaram alternativas sobre a 1.4.84. Consultar cada tag e as notas docs/ALTERACOES_1_4_XX.md antes de portar código.

- 1.4.85 — Observação. Detectar cedo limpeza, abertura e fechamento do editor. Duas leituras de desaparecimento e foco confirmado. Na nova pesquisa procurar o campo após 0,15 s e manter busca convencional sem repetir clique. Medir cada etapa. Houve relato de liberação indevida nesse lote, sem causa estabelecida. Isolar mudanças de editor.
- 1.4.86 — Antecipar a importação quando página, raiz e botão estiverem disponíveis. Inventário nativo e segunda leitura com CNJ para conferir ausência de sigilo. Houve bloqueios excessivos.
- 1.4.87 — Raiz visual alternativa, inventário complementar, OCR do último documento, estabilidade e cronômetro do Tab à preparação do clique. Bloqueios persistiram.
- 1.4.88 — Na juntada, procurar pendências por 0,5 s em vez de 2 s quando possível. Confirmar página e botão, manter tempo restante em caso de dúvida e verificar modal tardia antes de clicar. Medir Tab até preparo e localização. Segunda leitura visual de sigilo com painel estável e fim confirmado. Em 12 tentativas houve 10 completos, média dos completos 66,90 s. Dois bloqueios recorrentes.
- 1.4.89 — Na reconsulta após Cadastro, preservar limpeza dupla, abreviar busca de pendências apenas com página, árvore e CNJ validados. Na Digitalização, uma reconsulta excepcional antes de liberar se leitura ambígua. Registrar pontuação e região, OCR localizado. Não alcançava a leitura inicial nem os Autos via F12. Média de 46,30 s nos dez casos coincidentes sem nova retirada de sigilo. Amostra sem sigilo não mede ganho da reconsulta.
- 1.4.90 — Em espera_juntada.py, robo_sisbajud_v9.py, robo_observacao_v12.py e recuperacao_saj.py, experimentar foco nativo do campo Nome, foco transferido após Tab com número conferido, cronômetro até envio do clique, primeiros pedidos de foco após liberação em intervalos de 0,2 e 0,4 s, consulta rápida após 0,2 s com até 0,8 s adicionais e 13 dígitos conferidos. Preservar verificações de PDF e de foco. Rolagem adaptativa de 0,25 s mais até 0,75 s, com duas imagens iguais, permitiu rebote tardio. Evitar reproduzir esse atalho.
- 1.4.91 — Em conferencia_documentos.py e no motor integrado, aproveitar registro de posição e limite, revalidar antes e depois da leitura e durante OCR, descartar leitura após recuo, até dois reposicionamentos e bloqueio após seleção se a posição mudar. Espera mínima de 1 s após soltar. Arraste de 0,82 s com desaceleração e retenção apresentou uma tentativa sem deslocamento duradouro, de 0/200 para 0/200. Preservar inicialmente o gesto original. Comparar via testes de rebote. Não atribuir o problema à curva sem medição.

## Ordem de retomada

1. Medir a base com supervisão. Usar processos novos, sem repetir PDFs. Separar casos sem sigilo, com petições e com decisão efetivamente sigilosa. Medir média e mediana de ciclos completos, erros e tempo por sucesso com bloqueios.
2. Revalidar segurança antes de acelerar. Testar rebote tardio, barra ausente, modal tardia, CNJ divergente, leitura ambígua e salvamento incerto. O índice 0,559 reapareceu em árvores diferentes. Não usá-lo para dispensar sigilo. Não repetir assinatura ou juntada. Confirmar o estado no SAJ.
3. Portar uma melhoria de cada vez. Começar por cronômetros, campo Nome, busca curta de pendências e reconsulta. Depois tratar foco, Fluxo e editor. Registrar impacto em lotes comparáveis. Não somar tempos sobrepostos. Meta inferior a 60 s com as cinco funções, 55 s como objetivo posterior.
4. Validar as rotas afetadas com e sem juntada. Na Visualização de Autos confirmar retorno ao topo antes do F5. Avaliar evitar reabertura do Fluxo somente em tela segura. Essas duas ideias ficaram pendentes. Manter revisão ampla das funções isoladas e login automático para depois, conforme solicitado.
5. Usar identificação de versão inédita na próxima publicação e documentar a origem na 1.4.84.
