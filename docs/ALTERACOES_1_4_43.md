# Robô Sisbajud 1.4.43

A pausa técnica que exibe o aviso de SAJ indisponível emite três sinais sonoros na própria máquina. O áudio roda em uma thread separada e dispara uma vez por ocorrência, voltando a ser armado ao retomar a execução.

Pausas manuais, parada de emergência pelo mouse, conclusão do lote e tentativas automáticas de recuperação não disparam esse aviso. Se o dispositivo de áudio estiver indisponível, a janela e a pausa continuam funcionando normalmente.
