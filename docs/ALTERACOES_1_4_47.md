# Robô Sisbajud 1.4.47

Emite um único aviso sonoro ao terminar a lista e apresentar Lote concluído, em todas as rotinas que utilizam o controle integrado de execução. O som é executado em segundo plano, sem bloquear a interface, e dispara uma vez por execução concluída.

O aviso informa o encerramento do lote; os resultados individuais continuam disponíveis na interface e na planilha. Pausas e interrupções manuais não emitem o som de conclusão. O aviso de três toques nas paradas por indisponibilidade do SAJ permanece.

Testes verificam quantidade de sinais, execução em segundo plano, indisponibilidade de áudio, ausência de som de conclusão durante pausas/interrupções e preservação do aviso de erro.
