"""Retentativas somente antes de abrir o PDF; envio de abertura nunca é repetido."""
import time

class ImportacaoNaoEnviada(RuntimeError):
    def __init__(self,mensagem,hwnd,pid):
        super().__init__(mensagem);self.hwnd=hwnd;self.pid=pid

def dialogo_ativo(hwnd):
    """Aceita o importador filho da moldura ativa; não atravessa outra página."""
    import win32gui as w
    import win32process as p
    ativo=w.GetForegroundWindow()
    if not ativo or not w.IsWindow(hwnd) or not w.IsWindowVisible(hwnd) or not w.IsWindowEnabled(hwnd):return False
    if p.GetWindowThreadProcessId(ativo)[1]!=p.GetWindowThreadProcessId(hwnd)[1]:return False
    raiz=w.GetAncestor(hwnd,2) or hwnd
    if (w.GetAncestor(ativo,2) or ativo)!=raiz:return False
    if not w.IsWindowEnabled(raiz):return False
    e,t,d,b=w.GetWindowRect(hwnd)
    sobre=w.WindowFromPoint((int((e+d)//2),int((t+b)//2)))
    return bool(sobre and (sobre==hwnd or w.IsChild(hwnd,sobre)))

def confirmar(janela,campo,nome,verificar,aguardar,registrar,antes_abrir=None):
    import win32gui as w
    import win32process as p
    h=int(janela.handle);pid=p.GetWindowThreadProcessId(h)[1]
    def conferir():
        verificar()
        if (not w.IsWindow(h) or p.GetWindowThreadProcessId(h)[1]!=pid
                or janela.window_text().strip().casefold()!='importar arquivo'
                or not janela.is_visible() or not janela.is_enabled()
                or not campo.is_visible() or not campo.is_enabled()):
            raise ImportacaoNaoEnviada('Importador/campo indisponível; abertura do PDF não enviada.',h,pid)
    for tentativa in range(1,4):
        conferir()
        try:
            if not dialogo_ativo(h):
                w.SetForegroundWindow(w.GetAncestor(h,2) or h)
            if campo.window_text()!=nome:campo.set_edit_text(nome)
        except (RuntimeError,OSError,getattr(w,'error',OSError)):
            registrar('Importador: janela/nome temporariamente indisponível; abertura ainda não enviada.')
        aguardar(.1);conferir()
        if dialogo_ativo(h) and campo.window_text()==nome:
            botoes=[b for b in janela.descendants() if b.control_id()==1
                    and 'BUTTON' in b.class_name().upper() and b.is_visible() and b.is_enabled()
                    and b.window_text().replace('&','').strip().casefold() in ('abrir','open')]
            if len(botoes)>1:
                raise ImportacaoNaoEnviada('Mais de um botão Abrir; abertura não enviada.',h,pid)
            conferir()
            if not dialogo_ativo(h) or campo.window_text()!=nome:continue
            registrar('PDF conferido: '+nome)
            if botoes:
                registrar('Importador: confirmar pelo botão Abrir, sem exigir foco no campo Nome.')
                if antes_abrir:antes_abrir()
                botoes[0].click_input()
                return 'botao'
            registrar('Importador: botão Abrir não localizado; confirmar por Alt+A no importador conferido.')
            if antes_abrir:antes_abrir()
            janela.type_keys('%a',set_foreground=False)
            return 'atalho'
        registrar('Importador: conferir janela e nome novamente — tentativa '+str(tentativa)+'/3; abertura ainda não enviada.')
    motivo=('Nome do PDF não confere' if campo.window_text()!=nome else 'Importador não está visível na janela ativa')
    raise ImportacaoNaoEnviada(motivo+' após três tentativas; abertura não enviada.',h,pid)

def cancelar_sem_envio(motor,hwnd,pid,tempo=3):
    import win32gui as w
    import win32process as p
    if not w.IsWindow(hwnd) or not w.IsWindowVisible(hwnd):return
    if (p.GetWindowThreadProcessId(hwnd)[1]!=pid
            or w.GetWindowText(hwnd).strip().casefold()!='importar arquivo'):
        raise RuntimeError('A janela do importador mudou; cancelamento não enviado.')
    motor.etapa('cancelar importador sem envio de PDF')
    motor.verificar()
    if not dialogo_ativo(hwnd):
        raise RuntimeError('Importador não está ativo ou está bloqueado; cancelamento não enviado.')
    w.PostMessage(hwnd,0x0010,0,0)
    limite=time.monotonic()+tempo
    while w.IsWindow(hwnd) and w.IsWindowVisible(hwnd):
        motor.verificar()
        if time.monotonic()>=limite:raise RuntimeError('Importador não fechou após cancelar; navegação permanece bloqueada.')
        motor.aguardar(.1)
    motor.log('Importador cancelado e fechamento confirmado antes de recuperar o mesmo processo; abertura do PDF não havia sido enviada.')


def recuperar_abertura(desktop, identificado, preparar, verificar, aguardar, registrar, campo_indisponivel):
    """Reconstrói os controles somente antes do primeiro comando Abrir."""
    import win32gui as w
    import win32process as p
    h,pid=identificado
    iniciado=False

    def marcar():
        nonlocal iniciado
        iniciado=True

    for tentativa in range(1,4):
        verificar()
        try:
            ativo=w.GetForegroundWindow()
            if w.IsWindow(h) and w.IsWindowVisible(h) and dialogo_ativo(h):
                ativo=h
            if (not ativo or not w.IsWindow(ativo)
                    or p.GetWindowThreadProcessId(ativo)[1]!=pid
                    or w.GetWindowText(ativo).strip().casefold()!='importar arquivo'
                    or not dialogo_ativo(ativo)):
                raise campo_indisponivel('Aguardando o importador ativo do mesmo SAJ.')
            if ativo!=h and w.IsWindow(h) and w.IsWindowVisible(h):
                raise campo_indisponivel('A janela original ainda está visível.')
            h=ativo
            janela=desktop.window(handle=h).wrapper_object()
            if int(janela.handle)!=h or not dialogo_ativo(h):
                raise campo_indisponivel('Importador em atualização.')
            preparar(janela,marcar)
            return janela
        except Exception as exc:
            if iniciado:
                raise
            transitorio=(isinstance(exc,(campo_indisponivel,ImportacaoNaoEnviada))
                         or type(exc).__name__ in ('InvalidWindowHandle','ElementNotFoundError','InvalidElement')
                         or getattr(exc,'winerror',None)==1400
                         or 'not a vaild window handle' in str(exc).lower()
                         or 'not a valid window handle' in str(exc).lower())
            if not transitorio:
                raise
            registrar(f'Importador {tentativa}/3 antes de Abrir: {exc}')
            if tentativa==3:
                raise ImportacaoNaoEnviada('Importador indisponível antes de Abrir: '+str(exc),h,pid) from exc
            aguardar(.5)
