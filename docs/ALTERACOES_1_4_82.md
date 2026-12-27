## Recuperação do SAJ/PG5

A janela de erro SAJ-001 agora identifica a instância por seu próprio PID, inclusive com a janela principal bloqueada. O robô reconhece sajpg5app.exe e mantém a compatibilidade com Sajpg5.exe. Antes de encerrar, verifica se a janela ainda pertence ao processo identificado.

O atalho Sajpg5.lnk da área de trabalho pode apontar diretamente para o aplicativo ou para Sajpg5.exe na mesma pasta de sajpg5app.exe. A retomada exige uma nova instância do mesmo executável, com a janela principal respondendo.

**O encerramento forçado pode descartar alterações não salvas.** Use uma sessão exclusiva do SAJ. Após a recuperação, confira a linha interrompida no relatório. O limite permanece em três reinicializações por hora por execução do robô.

A recuperação foi simulada. Ainda falta validar o reinício com a mensagem real do SAJ.

[Referência estável 1.4.78](https://github.com/lucascruzmm-art/Robo-Sisbajud/releases/tag/v1.4.78) · [Anterior 1.4.81](https://github.com/lucascruzmm-art/Robo-Sisbajud/releases/tag/v1.4.81)
