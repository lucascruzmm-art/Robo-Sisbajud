# Robô Sisbajud 1.4.48

A recuperação reconhece a janela “Escolha o Tipo de Documento a ser Digitalizado” também quando ela está dentro da moldura do SAJ e não aparece como uma mensagem modal. Fecha somente esse seletor, pelo comando nativo equivalente ao X, e confirma seu desaparecimento antes de continuar a navegação.

A identificação exige título exato, mesmo processo do SAJ e vínculo com a janela conhecida. Não escolhe tipo de documento, não confirma importação e não fecha a moldura principal. Se outra aplicação estiver ativa, o seletor estiver bloqueado ou não fechar, a recuperação não prossegue por trás dele.

As ações já concluídas e os resultados incertos continuam preservados. Uma juntada de resultado incerto não é reenviada automaticamente; a navegação pode ser recuperada para as funções independentes do mesmo processo. A liberação permanece condicionada à retirada de sigilo selecionada.

Testes simulados cobrem seletor filho e modal, ausência, outro processo, outra aplicação ativa, bloqueio, limite de fechamento e parada manual. O ensaio nativo no Windows verifica o fechamento de uma janela filha sem encerrar a página documental nem a moldura principal. Validação no SAJ real pendente.
