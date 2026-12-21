# Robô Sisbajud 1.4.53

Corrige a verificação restritiva de janela ativa do importador da 1.4.52: aceita o importador como janela filha da moldura ativa do mesmo SAJ, desde que esteja visível, habilitado e sem outra página sobre sua área central. Essa verificação também vale para cancelar uma abertura explicitamente não enviada.

Com o nome exato do PDF conferido, clica diretamente no botão Abrir. Se o botão não for identificado, envia Alt+A ao importador conferido. O foco do campo Nome não é exigido e Enter não é utilizado nessa confirmação.

As tentativas se limitam à preparação da janela e do nome. Após clique ou Alt+A, uma falha de resultado incerto não autoriza repetir a abertura. Outra aplicação ativa, importador encoberto, nome incorreto ou botão ambíguo continuam impedindo envio.

Testes cobrem importador filho, janela encoberta, clique em Abrir, Alt+A, nome e envio único. O ensaio nativo Windows cria o importador dentro de uma moldura e verifica clique e envio do atalho sem consulta ao foco do Edit. Validação no SAJ real pendente.
