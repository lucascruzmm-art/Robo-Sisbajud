# Versão 1.4.74

- Se a spForm persistir ao pesquisar a observação, tenta recuperar o foco pelo Windows somente após validar o processo completo, o resultado único, a visibilidade e a estabilidade da tela. Não clica na linha durante a recuperação.
- Se as tentativas falharem e a navegação estiver novamente segura, registra a pendência e prepara a próxima pesquisa. Mantém a pausa diante de bloqueio persistente ou gravação incerta.
- Registra seleção, limpeza, abertura do editor, preenchimento, envio de Salvar e fechamento. Na mesma sessão, ao retomar a mesma linha, processo e texto, consulta e seleciona novamente antes de continuar uma edição com limpeza já confirmada.
- Remove uma chamada duplicada à supervisão da observação. Registra duração da supervisão e tempo de CPU por processo.
- Preserva a digitação do processo, as duas limpezas da Digitalização, as regras de sigilo e a liberação.
