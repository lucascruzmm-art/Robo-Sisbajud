# 1.4.90 — Desempenho do SAJ

- A rolagem pode terminar antes quando a barra está no fim e duas imagens consecutivas coincidem.
- O importador consulta também o foco nativo do campo Nome. O arquivo continua sendo conferido.
- Após Tab na juntada, o robô pode iniciar a busca de pendências assim que confirmar a mudança de foco e o número. O histórico mede até o envio do clique de importação.
- Os primeiros pedidos de foco após liberação ficam mais próximos.
- A consulta da observação pode avançar antes quando o campo ativo contém os 13 dígitos esperados.

A versão mantém o bloqueio em caso de dúvida de sigilo. Os dois bloqueios recorrentes continuam em investigação futura. Para medir desempenho, use processos novos e separe os ciclos completos com retirada de sigilo daqueles sem retirada.
