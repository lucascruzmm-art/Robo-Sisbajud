"""Conclui somente a importação identificada nesta execução, sem reimportar PDF."""
import time

def reconhecer_painel(motor,pagina):
    import win32gui as w
    import win32process as p
    from recuperacao_saj import normalizar
    pid=p.GetWindowThreadProcessId(pagina)[1]
    e,t,d,b=w.GetWindowRect(pagina);achados=[]
    def ler(h,_):
        if (w.IsWindowVisible(h) and p.GetWindowThreadProcessId(h)[1]==pid
                and normalizar(w.GetWindowText(h))=='PECAS AGUARDANDO LIBERACAO'):
            l,y,r,z=w.GetWindowRect(h)
            if e<=l<min(d,e+350) and t<=y<b and r>l and z>y:achados.append(h)
    w.EnumChildWindows(pagina,ler,None)
    if len(achados)==1:return 'texto nativo do cabeçalho'
    if len(achados)>1:raise RuntimeError('Mais de um painel aguardando liberação; salvamento não autorizado.')
    imagem=motor.localizar('aguardando',tempo=0,opcional=True)
    if imagem is not None and motor.saj_disponivel(imagem):return 'imagem do cabeçalho'
    # Apenas painel esquerdo: não interpretar texto do PDF como interface.
    regiao=(e,t,min(350,d-e),b-t)
    linhas=motor.ler_painel_juntada(motor.pg.screenshot(region=regiao))
    candidatos=[]
    for linha in linhas:
        texto=' '.join(str(x['text']) for x in linha.get('words',[]))
        if 'PECAS AGUARDANDO LIBERACAO' in normalizar(texto):candidatos.append(linha)
    if len(candidatos)==1:return 'OCR do cabeçalho no painel esquerdo'
    if len(candidatos)>1:raise RuntimeError('Cabeçalho aguardando liberação ambíguo; salvamento não autorizado.')
    return None

def reativar_pagina(motor,pagina):
    """Reativa só a página identificada, sem fechar modais ou outros programas."""
    import os
    import win32gui as w
    import win32process as p
    if not w.IsWindow(pagina) or not w.IsWindowVisible(pagina) or not w.IsWindowEnabled(pagina):return
    raiz=w.GetAncestor(pagina,2) or pagina
    if not w.IsWindowEnabled(raiz):return
    ativo=w.GetForegroundWindow();pid=p.GetWindowThreadProcessId(pagina)[1]
    if not ativo or p.GetWindowThreadProcessId(ativo)[1] not in (pid,os.getpid()):return
    if ativo!=raiz and p.GetWindowThreadProcessId(ativo)[1]==pid and (w.GetAncestor(ativo,2) or ativo)!=raiz:return
    try:
        if ativo!=raiz:w.SetForegroundWindow(raiz)
        pai=w.GetParent(pagina)
        if pai and 'MDICLIENT' in w.GetClassName(pai).upper():w.SendMessage(pai,0x0222,pagina,0)
    except (OSError,RuntimeError,getattr(w,'error',OSError)):
        return

def concluir(motor,registro,localizar_pagina,conferir_pagina,comando,tempo=15):
    pendente=getattr(motor,'_juntada_pendente',None)
    if (not pendente or not pendente.get('importado') or pendente['processo']!=registro['processo']
            or pendente['pdf']!=registro['pdf']):
        raise RuntimeError('Não há importação identificada para concluir; nenhum salvamento enviado.')
    pagina=pendente['pagina'];limite=time.monotonic()+tempo
    def finalizar(motivo):
        motor.log('Juntada: '+motivo+'. Seguir para as funções selecionadas, sem reimportar.')
        motor._juntada_pendente=None;motor._acao_gravacao_incerta=None;motor._juntada_iniciada=False
        return 'PDF juntado e salvo; '+motivo+'; código '+str(registro['codigo'])+' informado'
    def assumir():
        if pendente.get('alvo_salvamento'):
            motor.esperar_salvamento_saj(pendente,visual=True)
            motor._ultimo_salvamento_saj=(registro,pendente)
        pendente['estado']='assumido_apos_envio'
        return finalizar('salvamento assumido após envio de Salvar, conforme critério autorizado')
    # A recuperação pode chegar aqui após o comando retornar e a pausa posterior falhar.
    if pendente.get('envio_concluido'):
        motor.verificar()
        return assumir()
    def contexto():
        atual=localizar_pagina(motor,'Digitalização de Peças Processuais')
        if atual is not None and atual!=pagina:
            raise RuntimeError('A Digitalização mudou após a importação; não salvar em outra página.')
        try:conferir_pagina(motor,pagina)
        except RuntimeError as exc:
            if not str(exc).startswith(('A página do SAJ está bloqueada','Outra janela está ativa ou o formulário está bloqueado','A página do SAJ não ficou ativa')):raise
            reativar=getattr(motor,'reativar_juntada_pendente',None)
            if callable(reativar):reativar(pagina)
            return False
        return True
    painel=bool(pendente.get('painel_confirmado'))
    while True:
        motor.verificar()
        if contexto():
            botao=comando(pagina,'Salvar')
            if botao is not None and not botao[2]:
                return finalizar('botão Salvar já inativo na página identificada')
            if not painel:
                via=reconhecer_painel(motor,pagina)
                if via:
                    painel=True;pendente['painel_confirmado']=True
                    motor.log('Importação identificada nesta execução pelo '+via+'; preparar Salvar uma vez.')
            if painel and not pendente.get('salvar_enviado'):
                motor.etapa('salvar a peça importada')
                if contexto():
                    motor.aguardar(.5)
                    try:motor.clicar('salvar',pausa=.5)
                    except RuntimeError as exc:
                        if any(c.__name__ in ('ParadaSolicitada','FailSafeException','FalhaEtapa') for c in type(exc).__mro__):raise
                        transitora=str(exc).startswith(('A página do SAJ está bloqueada','Outra janela está ativa ou o formulário está bloqueado','A página do SAJ não ficou ativa'))
                        if pendente.get('envio_concluido') and transitora:return assumir()
                        if pendente.get('salvar_enviado') or not transitora:raise
                    else:
                        # O callback real registra o retorno da chamada de entrada;
                        # um clicar que retorna sem erro também satisfaz esse critério.
                        pendente['envio_concluido']=True
                        return assumir()
        if time.monotonic()>=limite:
            if pendente.get('salvar_enviado'):raise RuntimeError('Resultado do envio de Salvar incerto; não reimportar nem reenviar sem conferência.')
            if not painel:raise RuntimeError('Peça importada pendente: painel aguardando liberação não identificado; não limpar nem reimportar.')
            raise RuntimeError('Contexto da Digitalização não ficou disponível antes de enviar Salvar; não limpar nem reimportar.')
        motor.aguardar(.1)

def impedir_navegacao(motor):
    pendente=getattr(motor,'_juntada_pendente',None)
    if pendente and pendente.get('importado'):
        motor.pausar_indisponibilidade('Há uma peça importada com salvamento pendente de confirmação. Confira Salvar na Digitalização antes de Continuar. Nenhum Limpar, Fechar ou reimportação foi enviado.')
