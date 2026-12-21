"""Retentativas somente antes de abrir o PDF; envio de abertura nunca é repetido."""
import time

class ImportacaoNaoEnviada(RuntimeError):
    def __init__(self,mensagem,hwnd,pid):
        super().__init__(mensagem);self.hwnd=hwnd;self.pid=pid

def confirmar(janela,campo,nome,verificar,aguardar,registrar):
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
            janela.set_focus()
            if campo.window_text()!=nome:campo.set_edit_text(nome)
            campo.set_focus()
        except (RuntimeError,OSError):
            registrar('Importador: foco temporariamente indisponível; abertura ainda não enviada.')
        aguardar(.1);conferir()
        if w.GetForegroundWindow()==h and campo.window_text()==nome and campo.has_focus():
            # Depois desta linha, uma falha tem resultado incerto: nunca reabrir automaticamente.
            registrar('PDF conferido: '+nome)
            campo.type_keys('{ENTER}',set_foreground=False)
            return 'enter'
        registrar('Importador: conferir foco e nome novamente — tentativa '+str(tentativa)+'/3; abertura ainda não enviada.')
        if tentativa<3:
            try:campo.click_input()
            except (RuntimeError,OSError):pass
            aguardar(.1)
    # O botão Abrir dispensa foco no Edit, mas exige nome exato e diálogo ativo.
    conferir()
    if w.GetForegroundWindow()==h and campo.window_text()==nome:
        botoes=[b for b in janela.descendants() if b.control_id()==1
                and b.class_name().upper()=='BUTTON' and b.is_visible() and b.is_enabled()
                and b.window_text().replace('&','').strip().casefold() in ('abrir','open')]
        if len(botoes)==1:
            conferir()
            if w.GetForegroundWindow()==h and campo.window_text()==nome:
                registrar('PDF conferido: '+nome+'; confirmar pelo botão Abrir do importador.')
                botoes[0].click_input()
                return 'botao'
    motivo=('Nome do PDF não confere' if campo.window_text()!=nome else 'Foco do campo Nome não confirmado')
    raise ImportacaoNaoEnviada(motivo+' após três tentativas e alternativa Abrir; abertura não enviada.',h,pid)

def cancelar_sem_envio(motor,hwnd,pid,tempo=3):
    import win32gui as w
    import win32process as p
    if not w.IsWindow(hwnd) or not w.IsWindowVisible(hwnd):return
    if (p.GetWindowThreadProcessId(hwnd)[1]!=pid
            or w.GetWindowText(hwnd).strip().casefold()!='importar arquivo'):
        raise RuntimeError('A janela do importador mudou; cancelamento não enviado.')
    motor.etapa('cancelar importador sem envio de PDF')
    motor.verificar()
    if w.GetForegroundWindow()!=hwnd or not w.IsWindowEnabled(hwnd):
        raise RuntimeError('Importador não está ativo ou está bloqueado; cancelamento não enviado.')
    w.PostMessage(hwnd,0x0010,0,0)
    limite=time.monotonic()+tempo
    while w.IsWindow(hwnd) and w.IsWindowVisible(hwnd):
        motor.verificar()
        if time.monotonic()>=limite:raise RuntimeError('Importador não fechou após cancelar; navegação permanece bloqueada.')
        motor.aguardar(.1)
    motor.log('Importador cancelado e fechamento confirmado antes de recuperar o mesmo processo; abertura do PDF não havia sido enviada.')
