# Robô Sisbajud 1.4.55

Aplica o critério solicitado pelo usuário à juntada: depois que o importador fecha e a chamada de clique em Salvar ou Alt+S retorna sem erro de envio, considera a etapa salva e segue. Não aguarda nem relê o estado posterior do botão para permitir a continuidade.

O retorno da chamada de entrada é registrado separadamente do início do comando. Uma falha de contexto durante a pausa posterior pode ser recuperada sem reimportar ou reenviar Salvar, quando esse retorno já está registrado. Falhas antes do envio e erros de entrada de resultado incerto não são convertidos em sucesso. Paradas manuais e mensagens de erro do SAJ continuam com os tratamentos próprios.

O histórico informa salvamento assumido após envio, conforme critério autorizado; isso não representa verificação independente de persistência no SAJ. O estado Salvar já inativo na página reconhecida também permite seguir sem outro comando.

Testes cobrem retorno do clique e atalho, falha posterior, ausência de envio, envio incerto e recuperação sem leitura posterior. Os ensaios Windows e de integração permanecem obrigatórios. Validação no SAJ real pendente.
