# Robô Sisbajud 1.4.52

No importador, tenta recuperar e conferir foco/nome do PDF até três vezes antes de abrir. Se o nome exato e o importador ativo estão confirmados, o botão Abrir padrão do próprio diálogo é alternativa ao Enter quando o campo não confirma foco.

As retentativas se limitam à preparação. Abertura enviada uma vez por Enter ou clique não é repetida automaticamente após uma falha de resultado incerto.

Falhas explicitamente anteriores ao comando de abertura ficam identificadas como não enviadas. A recuperação cancela somente o importador de HWND/PID conhecidos e confirma seu fechamento antes de retomar o mesmo processo. Essa situação pode repetir a juntada sem classificar indevidamente a abertura não enviada como importação incerta. Se o cancelamento não fechar a janela, mantém o bloqueio de navegação.

Os logs distinguem falha de foco e nome incorreto. Permanecem as proteções da versão 1.4.51 para importações já concluídas e peças pendentes de salvamento.

Testes cobrem recuperação de foco, erro transitório, correção do nome, botão Abrir, comando enviado uma vez, parada manual, cancelamento limitado e classificação da falha anterior ao envio. Validação no SAJ real pendente.
