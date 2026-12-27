## Catálogo de erros do SAJ

**SAJ-001** — Na janela “SAJ/PG5 - erro na aplicação”, a mensagem “Variant or safe array index out of bounds” aciona a recuperação imediata. O robô procura o texto nos controles da janela e, se necessário, usa o OCR local do Windows. Outros erros mantêm o tratamento anterior.

O robô registra a ocorrência, aciona OK e solicita o fechamento da instância identificada. Se ela permanecer aberta por dez segundos, poderá forçar o encerramento mesmo que o aplicativo esteja respondendo. **Alterações não salvas podem ser perdidas.** Use uma sessão exclusiva do SAJ e o atalho Sajpg5.lnk apontando diretamente para Sajpg5.exe.

Após confirmar a reabertura, registra a linha interrompida e segue para a próxima sem repetir ações incertas. Confira a linha no relatório. O limite de três tentativas por hora é compartilhado com a recuperação de travamentos de 180 segundos. Se não for possível validar a janela ou a reabertura, o lote pausa.

A recuperação foi simulada. A validação com o erro real do SAJ continua pendente.

[Versão de referência 1.4.78](https://github.com/lucascruzmm-art/Robo-Sisbajud/releases/tag/v1.4.78) · [Versão anterior 1.4.79](https://github.com/lucascruzmm-art/Robo-Sisbajud/releases/tag/v1.4.79)
