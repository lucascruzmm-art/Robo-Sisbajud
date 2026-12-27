"""Vigia exclusivamente a janela principal do SAJ durante uma linha do lote."""
import ctypes
import ntpath
from types import SimpleNamespace
import catalogo_saj
import json
import os
import threading
import time
from pathlib import Path

_local = threading.local()
_lock = threading.Lock()
_reinicios = []


class InterromperLinha(BaseException):
    pass


class Recuperado(RuntimeError):
    saj_reiniciado = True


def monitor_ativo():
    return getattr(_local, 'vigia', None) is not None


def verificar_catalogo(leitor, janela):
    v = getattr(_local, 'vigia', None)
    if v and v.identificar(janela, leitor):
        raise InterromperLinha()


def conferir():
    vigia = getattr(_local, 'vigia', None)
    if vigia:
        if vigia.incidente:
            raise InterromperLinha()
        while vigia.ocupado.is_set():
            if vigia.abandonar or vigia.motor.parar.is_set():
                raise InterromperLinha()
            time.sleep(.1)


def reservar(agora):
    with _lock:
        _reinicios[:] = [t for t in _reinicios if agora-t < 3600]
        if len(_reinicios) >= 3:
            raise RuntimeError('Limite de três reinícios em uma hora atingido')
        _reinicios.append(agora)


def executavel_saj(caminho):
    return ntpath.basename(caminho).casefold() in ('sajpg5app.exe', 'sajpg5.exe')


def destino_valido(exe, destino):
    exe, destino = (ntpath.normcase(ntpath.normpath(p)) for p in (exe, destino))
    if not executavel_saj(exe) or not ntpath.isabs(destino):
        return False
    return (destino == exe or
            (ntpath.basename(exe) == 'sajpg5app.exe' and
             destino == ntpath.join(ntpath.dirname(exe), 'sajpg5.exe')))


class Janela:
    def __init__(self):
        import win32api, win32gui, win32process, win32event
        self.gui, self.api = win32gui, win32api
        self.proc, self.event = win32process, win32event
        self.user = ctypes.WinDLL('user32', use_last_error=True)
        self.h = None

    def localizar(self, alvo=None):
        g = self.gui
        h = alvo or g.GetForegroundWindow()
        if not h or not g.IsWindowVisible(h) or (not alvo and not g.IsWindowEnabled(h)):
            return False
        if not g.GetWindowText(h).lower().startswith('sistema de automação da justiça - primeiro grau'):
            return False
        pid = self.proc.GetWindowThreadProcessId(h)[1]
        return self.fixar(h, pid)

    def caminho_processo(self, handle):
        buf = ctypes.create_unicode_buffer(32768)
        n = ctypes.c_ulong(len(buf))
        if not ctypes.windll.kernel32.QueryFullProcessImageNameW(
                ctypes.c_void_p(int(handle)), 0, buf, ctypes.byref(n)):
            raise RuntimeError('Windows não informou o caminho do executável do SAJ')
        return os.path.normcase(buf.value)

    def fixar(self, h, pid):
        handle = self.api.OpenProcess(0x101000, False, pid)
        exe = self.caminho_processo(handle)
        if not executavel_saj(exe) or self.proc.GetWindowThreadProcessId(h)[1] != pid:
            return False
        self.h, self.pid, self.handle, self.exe = h, pid, handle, exe
        return True

    def saiu(self):
        return self.event.WaitForSingleObject(self.handle, 0) == 0

    def validar(self):
        if (self.saiu() or not self.gui.IsWindow(self.h)
                or self.proc.GetWindowThreadProcessId(self.h)[1] != self.pid):
            raise RuntimeError('Identidade da janela do SAJ mudou')

    def travada(self):
        self.validar()
        h = ctypes.c_void_p(self.h)
        ctypes.set_last_error(0)
        if self.user.SendMessageTimeoutW(h, 0, 0, 0, 3, 500, None):
            return False
        erro = ctypes.get_last_error()
        return erro == 1460 or (erro == 0 and bool(self.user.IsHungAppWindow(h)))

    def atalho(self):
        import pythoncom
        from win32com.shell import shell
        from win32com.client import Dispatch
        pythoncom.CoInitialize()
        try:
            for pasta in (16, 25):
                caminho = Path(shell.SHGetFolderPath(0, pasta, 0, 0))/'Sajpg5.lnk'
                if caminho.is_file():
                    link = Dispatch('WScript.Shell').CreateShortcut(str(caminho))
                    destino = os.path.realpath(os.path.expandvars(link.TargetPath))
                    if os.path.isfile(destino) and destino_valido(os.path.realpath(self.exe), destino):
                        atual = (str(caminho), destino, link.Arguments, link.WorkingDirectory)
                        if getattr(self, 'atalho_validado', atual) != atual:
                            raise RuntimeError('Atalho do SAJ mudou durante a recuperação')
                        self.atalho_validado = atual
                        return str(caminho)
                    break
            raise RuntimeError('Atalho Sajpg5 ausente ou destino diferente do SAJ ativo')
        finally:
            pythoncom.CoUninitialize()

    def confirmar(self):
        self.validar()
        if not self.gui.IsWindowEnabled(self.h) or not self.travada():
            raise RuntimeError('Janela bloqueada por diálogo ou voltou a responder')

    def vincular(self, dialogo):
        g = self.gui
        if (g.GetForegroundWindow() != dialogo.hwnd
                or not catalogo_saj.candidato(g.GetWindowText(dialogo.hwnd))
                or self.proc.GetWindowThreadProcessId(dialogo.hwnd)[1] != dialogo.pid):
            raise RuntimeError('Diálogo mudou antes da recuperação')
        # Diálogo modal pode ocultar a moldura principal. Fixar a instância
        # pelo HWND do próprio erro e pelo handle do processo que o criou.
        if not self.h and not self.fixar(dialogo.hwnd, dialogo.pid):
            raise RuntimeError('O processo da janela de erro não é Sajpg5App.exe ou Sajpg5.exe')
        self.validar()
        if self.pid != dialogo.pid:
            raise RuntimeError('A instância do erro difere da instância monitorada')

    def erro_ativo(self):
        g = self.gui
        h = g.GetForegroundWindow()
        if not h or not g.IsWindowVisible(h):
            return None
        titulo = g.GetWindowText(h)
        if not catalogo_saj.candidato(titulo):
            return None
        pid = self.proc.GetWindowThreadProcessId(h)[1]
        if self.h and pid != self.pid:
            return None
        textos = []
        def ler(filho, _):
            if g.IsWindowVisible(filho) and not any(c in g.GetClassName(filho).upper()
                    for c in ('EDIT','MEMO','RICH','PASSWORD')):
                textos.append(g.GetWindowText(filho))
        g.EnumChildWindows(h, ler, None)
        return SimpleNamespace(hwnd=h, pid=pid, titulo=titulo, texto=' '.join(textos),
                               retangulo=g.GetWindowRect(h), pertence_saj=True, modal=True)

    def fechar(self):
        self.gui.PostMessage(self.h, 16, 0, 0)

    def forcar(self):
        alvo = self.api.OpenProcess(1, False, self.pid)
        self.validar()
        self.api.TerminateProcess(alvo, 1)

    def abrir(self):
        os.startfile(self.atalho())


def intervalo_sondagem(segundos):
    """Pausa após a sonda do Windows. Não prolongar os limites de cada faixa."""
    if segundos is None:
        return 5.0
    for limite, pausa in ((3, .25), (10, .5), (30, 1.), (180, 5.)):
        if segundos < limite:
            return min(pausa, limite - segundos)
    return 0.


class Vigia:
    def __init__(self, motor, registro, janela):
        self.motor, self.registro, self.j = motor, registro, janela
        self.fim = threading.Event()
        self.ocupado = threading.Event()
        self.abandonar = self.fechado = False
        self.incidente = None
        self.trava = threading.Lock()
        self.erro = ''
        self.desde = None
        self.suspenso_em = None

    def identificar(self, janela, leitor=None):
        with self.trava:
            if self.incidente:
                return True
            if self.parar() or self.abandonar:
                return False
            def visual():
                if self.j.gui.GetForegroundWindow() != janela.hwnd:
                    return ''
                self.motor.log('Catálogo SAJ: conferindo descrição por OCR local.')
                return self.motor.ler_erro_visual(janela.retangulo)
            try:
                codigo = catalogo_saj.avaliar(janela, visual)
            except Exception as exc:
                self.motor.log('Leitura do catálogo indisponível. '+str(exc))
                return False
            if codigo != 'SAJ-001' or self.parar():
                return False
            self.incidente = codigo, leitor, janela
            self.ocupado.set()
            self.motor.log('SAJ-001 detectado. Comandos suspensos.')
            return True

    def sondar(self):
        try:
            janela = self.j.erro_ativo()
            if janela and self.identificar(janela):
                return True
        except Exception as exc:
            self.motor.log('Falha ao examinar diálogo do SAJ. '+str(exc))
        return bool(self.incidente)

    def parar(self):
        return self.fim.is_set() or self.motor.parar.is_set()

    def observar(self, agora):
        travada = self.j.travada()
        if self.incidente or self.parar():
            return
        if not travada:
            if self.desde is not None:
                duracao = time.monotonic() - self.suspenso_em
                self.motor.supervisor.espera_travamento += duracao
                self.motor.log(f'SAJ voltou a responder. Retomando a etapa. [Tempo] Comandos suspensos por {duracao:.3f}s')
                self.desde = self.suspenso_em = None
                self.ocupado.clear()
            return
        if self.desde is None:
            self.desde = agora
            self.suspenso_em = time.monotonic()
            self.ocupado.set()
            self.motor.log('SAJ sem resposta. Comandos suspensos.')
        elif agora-self.desde >= 180 and not self.parar():
            self.abandonar = True
            self.reiniciar(agora)

    def registrar(self):
        pasta = Path(__file__).resolve().parent/'ocorrencias_saj'
        pasta.mkdir(exist_ok=True)
        dados = dict(hora=time.strftime('%Y-%m-%d %H:%M:%S'), pid=self.j.pid, codigo=self.incidente[0] if self.incidente else 'travamento',
                     processo=self.registro['processo'], etapa=self.motor.fase,
                     concluidas=list(self.motor.concluidas))
        with (pasta/'travamentos.jsonl').open('a', encoding='utf8') as f:
            f.write(json.dumps(dados, ensure_ascii=False)+'\n')
            f.flush()
            os.fsync(f.fileno())

    def reiniciar(self, agora):
        if self.incidente:
            codigo, _, dialogo = self.incidente
            if codigo != 'SAJ-001':
                raise RuntimeError('Erro sem autorização para encerramento direto')
            self.j.vincular(dialogo)
        self.j.atalho()
        self.motor.log(f'Instância SAJ validada. PID {self.j.pid}, executável {ntpath.basename(str(self.j.exe))}.')
        self.registrar()
        if self.incidente:
            self.j.vincular(dialogo)
            if self.parar():
                return
            reservar(agora)
            self.motor.log('SAJ-001. Encerramento forçado direto do PID '+str(self.j.pid))
            if self.parar():
                return
            self.j.forcar()
            for _ in range(50):
                if self.parar():
                    return
                if self.j.saiu():
                    self.fechado = True
                    self.motor.log('SAJ-001. Encerramento confirmado.')
                    return
                self.fim.wait(.2)
            raise RuntimeError('Encerramento do SAJ não confirmado')
        self.j.confirmar()
        if self.parar():
            return
        reservar(agora)
        self.motor.log('SAJ travado por 180 s. Solicitando fechamento.')
        if self.parar():
            return
        self.j.fechar()
        for tentativa in range(2):
            for _ in range(50):
                if self.parar():
                    return
                if self.j.saiu():
                    self.fechado = True
                    return
                self.fim.wait(.2)
            if tentativa == 0 and not self.j.saiu():
                self.j.confirmar()
                if self.parar():
                    return
                self.motor.log('Encerrando somente o SAJ travado, PID '+str(self.j.pid))
                if self.parar():
                    return
                self.j.forcar()
        self.fechado = self.j.saiu()

    def executar(self):
        try:
            proxima = 0
            while not self.parar():
                if self.incidente or self.sondar():
                    self.abandonar = True
                    self.reiniciar(time.monotonic())
                    break
                agora = time.monotonic()
                if agora >= proxima and (self.j.h or self.j.localizar()):
                    self.observar(agora)
                    if self.abandonar:
                        break
                    fim_sonda = time.monotonic()
                    if self.desde is None:
                        proxima = agora + intervalo_sondagem(None)
                    else:
                        proxima = fim_sonda + intervalo_sondagem(fim_sonda - self.desde)
                # O catálogo continua sendo observado mesmo nos intervalos longos.
                espera = max(0., proxima - time.monotonic()) if self.j.h else .5
                self.fim.wait(min(.5, espera))
        except Exception as exc:
            self.erro = str(exc)
            self.abandonar = self.ocupado.is_set()
            self.motor.log('Monitor de travamento SAJ indisponível nesta linha. '+self.erro)

    def reabrir(self):
        self.motor.log('Reabrindo SAJ pelo atalho validado.')
        anteriores = set(self.j.proc.EnumProcesses())
        self.j.abrir()
        nova = Janela()
        anterior = None
        for _ in range(180):
            if self.motor.parar.wait(1):
                return False
            if (nova.localizar() and nova.pid not in anteriores and nova.exe == self.j.exe
                    and not nova.travada()):
                if anterior == (nova.h, nova.pid):
                    self.motor.log("Nova janela do SAJ confirmada.")
                    return True
                anterior = nova.h, nova.pid
            else:
                anterior = None
        return False


def proteger(motor, registro, acoes, executar, parada):
    if os.name != 'nt' or '_iid_lote' not in registro:
        return executar(registro, acoes)
    v = Vigia(motor, registro, Janela())
    t = threading.Thread(target=v.executar, daemon=True)
    v.sondar()
    t.start()
    _local.vigia = v
    try:
        try:
            if v.incidente:
                raise InterromperLinha()
            resultado = executar(registro, acoes)
            conferir()
        except InterromperLinha:
            pass
        except Exception:
            if not v.incidente and not v.ocupado.is_set():
                raise
            try:
                conferir()
            except InterromperLinha:
                pass
            else:
                raise
    finally:
        _local.vigia = None
        if not v.abandonar and not v.incidente:
            v.fim.set()
        t.join()
    if v.incidente and not v.abandonar and not motor.parar.is_set():
        v.abandonar = True
        v.fim.clear()
        motor.log(v.incidente[0]+' detectado. Recuperação imediata sem repetir a ação.')
        try:
            v.reiniciar(time.monotonic())
        except Exception as exc:
            v.erro = str(exc)
    if motor.parar.is_set():
        raise parada('Parada solicitada durante a espera do SAJ')
    if not v.abandonar:
        return resultado
    motivo = (v.incidente[0] if v.incidente else 'Travamento do SAJ')+' na etapa '+str(motor.fase)
    for acao in acoes:
        if acao not in motor.concluidas:
            motor.registrar_resultado_funcao(registro, acao, 'Não concluído', motivo)
            if acao == motor.acao_atual:
                motor.evento('checkpoint_incerto', (registro['_iid_lote'], acao, True))
    try:
        pronto = v.fechado and v.reabrir()
    except Exception as exc:
        v.erro = str(exc)
        pronto = False
    if motor.parar.is_set():
        raise parada('Parada solicitada durante a recuperação')
    if not pronto:
        motor.pausar_indisponibilidade(motivo+'. Reinício não confirmado. '+v.erro)
    motor.primeiro_processo = motor.abrir_tela_inicial = True
    motor.tela_atual = 'desconhecida'
    motor.autos_iniciados = False
    motor.autos_hwnd = motor.autos_rotulo_relativo = None
    motor._bloqueio_recuperacao = False
    motor.supervisor.fase_observada = None
    motor.supervisor.leitor.pid = None
    motor.supervisor.conexao_desde = None
    motor.observador.pid_saj = None
    motor.observador.janela_consulta = None
    raise Recuperado(motivo+'. SAJ reiniciado. Linha interrompida sem repetição automática.')
