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
    pendente.setdefault('estado','enviado' if pendente.get('salvar_enviado') else 'nao_enviado')
    def conferir():
        atual=localizar_pagina(motor,'Digitalização de Peças Processuais')
        if atual is not None and atual!=pagina:
            raise RuntimeError('A Digitalização mudou após a importação; não salvar em outra página.')
        conferir_pagina(motor,pagina)
    def contexto():
        try:conferir()
        except RuntimeError as exc:
            mensagem=str(exc)
            if not mensagem.startswith(('A página do SAJ está bloqueada','Outra janela está ativa ou o formulário está bloqueado','A página do SAJ não ficou ativa')):raise
            if not pendente.get('avisou_contexto'):
                motor.log('Juntada: contexto temporariamente indisponível; aguardar e reativar a mesma página, sem reimportar.')
                pendente['avisou_contexto']=True
            reativar=getattr(motor,'reativar_juntada_pendente',None)
            if callable(reativar):reativar(pagina)
            return False
        return True
    def confirmado(motivo):
        pendente['estado']='confirmado'
        motor.log('Juntada: salvamento confirmado — '+motivo+'. Seguir para as funções selecionadas.')
        motor._juntada_pendente=None;motor._acao_gravacao_incerta=None;motor._juntada_iniciada=False
        return 'PDF juntado e salvo; código '+str(registro['codigo'])+' informado'
    painel=bool(pendente.get('painel_confirmado'))
    retorno_sem_erro=False;ultimo='contexto';avisou_envio=False
    while True:
        motor.verificar()
        if contexto():
            botao=comando(pagina,'Salvar')
            if botao is not None and not botao[2]:return confirmado('botão Salvar inativo na página identificada')
            if not painel:
                via=reconhecer_painel(motor,pagina)
                if via:
                    painel=True;pendente['painel_confirmado']=True
                    motor.log('Importação identificada nesta execução; continuar pelo '+via+', sem importar o PDF novamente.')
                else:ultimo='painel'
            if painel:
                if not pendente.get('salvar_enviado'):
                    motor.etapa('salvar a peça importada')
                    if contexto():
                        motor.aguardar(.5)
                        try:
                            motor.clicar('salvar',pausa=.5)
                        except RuntimeError as exc:
                            if any(c.__name__ in ('ParadaSolicitada','FailSafeException','FalhaEtapa') for c in type(exc).__mro__):raise
                            transitora=str(exc).startswith(('A página do SAJ está bloqueada','Outra janela está ativa ou o formulário está bloqueado','A página do SAJ não ficou ativa')) or type(exc).__name__=='EnvioIncerto'
                            if pendente.get('salvar_enviado') and transitora:
                                motor.log('Juntada: Salvar já enviado; recuperar apenas a confirmação. '+str(exc))
                            elif str(exc).startswith(('A página do SAJ está bloqueada','Outra janela está ativa ou o formulário está bloqueado','A página do SAJ não ficou ativa')):
                                motor.log('Juntada: Salvar ainda não enviado; aguardar contexto antes de tentar o comando.')
                            else:raise
                        else:
                            # O callback de envio real registra antes do clique/atalho.
                            pendente['salvar_enviado']=True;pendente['estado']='enviado';retorno_sem_erro=True
                if pendente.get('salvar_enviado'):
                    motor.etapa('aguardar salvamento da peça importada')
                    if not avisou_envio:
                        motor.log('Juntada: comando Salvar enviado; aguardar confirmação sem reenviar nem importar o PDF novamente.')
                        avisou_envio=True
                    if contexto():
                        botao=comando(pagina,'Salvar')
                        if botao is not None and not botao[2]:return confirmado('botão Salvar inativo na página identificada')
                        if botao is None and retorno_sem_erro:
                            return confirmado('comando retornou sem erro, conforme critério anterior; estado nativo não disponível')
                        ultimo='salvar'
        if time.monotonic()>=limite:
            if ultimo=='painel':raise RuntimeError('Peça importada pendente: painel aguardando liberação não identificado; não limpar nem reimportar.')
            if ultimo=='salvar':raise RuntimeError('Salvar continua ativo ou não foi confirmado após a importação; não limpar nem reimportar.')
            raise RuntimeError('Contexto da Digitalização não ficou disponível para confirmar o salvamento; não limpar nem reimportar.')
        motor.aguardar(.1)

def impedir_navegacao(motor):
    pendente=getattr(motor,'_juntada_pendente',None)
    if pendente and pendente.get('importado'):
        motor.pausar_indisponibilidade('Há uma peça importada com salvamento pendente de confirmação. Confira Salvar na Digitalização antes de Continuar. Nenhum Limpar, Fechar ou reimportação foi enviado.')
