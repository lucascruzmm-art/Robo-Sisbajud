## SAJ-001 — encerramento direto

O monitor verifica a janela ativa antes da primeira consulta e durante cada linha, mesmo quando o SAJ ainda responde ao Windows. A combinação do título “SAJ/PG5 - erro na aplicação” com a mensagem “Variant or safe array index out of bounds” aciona o encerramento forçado direto da instância identificada. Não depende do botão OK, do fechamento normal ou do prazo de 180 segundos.

**Alterações não salvas podem ser perdidas.** Use o SAJ exclusivamente para o lote. O atalho Sajpg5.lnk na área de trabalho deve apontar para o Sajpg5.exe em execução. Se a identidade, o atalho, a saída ou a reabertura não forem confirmados, o robô pausa. Limite compartilhado de três tentativas por hora por execução do robô.

Após confirmar a nova janela, o robô segue para a próxima linha. Confira as ações interrompidas no relatório antes de repeti-las. Os demais travamentos mantêm o tratamento anterior.

Testes de recuperação simulados. Validação com o erro real do SAJ pendente.

[Referência estável 1.4.78](https://github.com/lucascruzmm-art/Robo-Sisbajud/releases/tag/v1.4.78) · [Versão anterior 1.4.80](https://github.com/lucascruzmm-art/Robo-Sisbajud/releases/tag/v1.4.80)
