# Robô Sisbajud 1.4.51

Depois do fechamento do importador do PDF conferido, reconhece o painel Peças aguardando liberação por texto nativo, imagem ou OCR no painel esquerdo da própria Digitalização. A divergência da imagem do cabeçalho não impede, sozinha, chegar ao Salvar.

A importação identificada fica vinculada à página, ao processo e ao PDF desta execução. Salvar é enviado uma única vez. Quando o botão nativo está disponível, aguarda sua desativação por até 5 segundos; sem estado nativo, mantém o critério anterior do comando Salvar. A rota de Alt+S mantém sua confirmação própria.

Enquanto uma importação identificada continuar pendente, não tenta Limpar ou Fechar para sair dela: pausa com orientação específica, evitando o ciclo de confirmação e cancelamento. Não reimporta o PDF e não responde Sim a confirmações genéricas. Confirmada a conclusão da juntada, segue para as demais funções selecionadas no mesmo processo.

Testes cobrem texto, imagem e OCR, salvamento único, botão ativo, mudança de página/processo, importador não concluído, parada manual e bloqueio da navegação pendente. Ensaio Windows lê cabeçalho e estado de um botão nativo de uma janela de teste. Validação no SAJ real pendente.
