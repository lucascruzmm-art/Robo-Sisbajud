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

def concluir(motor,registro,localizar_pagina,conferir_pagina,comando,tempo=15):
    pendente=getattr(motor,'_juntada_pendente',None)
    if (not pendente or not pendente.get('importado') or pendente['processo']!=registro['processo']
            or pendente['pdf']!=registro['pdf']):
        raise RuntimeError('Não há importação identificada para concluir; nenhum salvamento enviado.')
    pagina=pendente['pagina'];limite=time.monotonic()+tempo
    def conferir():
        if localizar_pagina(motor,'Digitalização de Peças Processuais')!=pagina:
            raise RuntimeError('A Digitalização mudou após a importação; não salvar em outra página.')
        conferir_pagina(motor,pagina)
    while True:
        motor.verificar();conferir()
        via=reconhecer_painel(motor,pagina)
        if via:break
        if time.monotonic()>=limite:raise RuntimeError('Peça importada pendente: painel aguardando liberação não identificado; não limpar nem reimportar.')
        motor.aguardar(.2)
    motor.log('Importação identificada nesta execução; continuar pelo '+via+', sem importar o PDF novamente.')
    if pendente.get('salvar_enviado'):
        raise RuntimeError('Salvar já foi enviado para esta importação; não reenviar sem confirmação.')
    motor.aguardar(.5)
    motor.etapa('salvar a peça importada')
    conferir();motor.verificar()
    # Define antes do envio: exceção posterior não permite repetir o comando.
    pendente['salvar_enviado']=True
    motor.clicar('salvar',pausa=.5)
    # Mantém a confirmação antiga quando o estado nativo não está disponível;
    # se há botão nativo, exige que deixe de estar ativo antes de navegar.
    limite=time.monotonic()+5
    while True:
        motor.verificar();conferir()
        botao=comando(pagina,'Salvar')
        if botao is None or not botao[2]:break
        if time.monotonic()>=limite:raise RuntimeError('Salvar continua ativo após a importação; não limpar nem reimportar.')
        motor.aguardar(.1)
    motor._juntada_pendente=None
    motor._acao_gravacao_incerta=None
    motor._juntada_iniciada=False
    return 'PDF juntado e salvo; código '+str(registro['codigo'])+' informado'

def impedir_navegacao(motor):
    pendente=getattr(motor,'_juntada_pendente',None)
    if pendente and pendente.get('importado'):
        motor.pausar_indisponibilidade('Há uma peça importada com salvamento pendente de confirmação. Confira Salvar na Digitalização antes de Continuar. Nenhum Limpar, Fechar ou reimportação foi enviado.')
