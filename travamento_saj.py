"""Vigia exclusivamente a janela principal do SAJ durante uma linha do lote."""
import ctypes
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


def conferir():
    vigia = getattr(_local, 'vigia', None)
    if vigia:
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


class Janela:
    def __init__(self):
        import win32api, win32gui, win32process, win32event
        self.gui, self.api = win32gui, win32api
        self.proc, self.event = win32process, win32event
        self.user = ctypes.WinDLL('user32', use_last_error=True)
        self.h = None

    def localizar(self):
        g = self.gui
        h = g.GetForegroundWindow()
        if not h or not g.IsWindowVisible(h) or not g.IsWindowEnabled(h):
            return False
        if not g.GetWindowText(h).lower().startswith('sistema de automação da justiça - primeiro grau'):
            return False
        pid = self.proc.GetWindowThreadProcessId(h)[1]
        handle = self.api.OpenProcess(0x101000, False, pid)
        buf = ctypes.create_unicode_buffer(32768)
        n = ctypes.c_ulong(len(buf))
        if not ctypes.windll.kernel32.QueryFullProcessImageNameW(
                ctypes.c_void_p(int(handle)), 0, buf, ctypes.byref(n)):
            return False
        exe = os.path.normcase(buf.value)
        if os.path.basename(exe) != 'sajpg5.exe':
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
                    destino = Dispatch('WScript.Shell').CreateShortcut(str(caminho)).TargetPath
                    if os.path.normcase(os.path.expandvars(destino)) == self.exe:
                        return str(caminho)
                    break
            raise RuntimeError('Atalho Sajpg5 ausente ou destino diferente do SAJ ativo')
        finally:
            pythoncom.CoUninitialize()

    def confirmar(self):
        self.validar()
        if not self.gui.IsWindowEnabled(self.h) or not self.travada():
            raise RuntimeError('Janela bloqueada por diálogo ou voltou a responder')

    def fechar(self):
        self.gui.PostMessage(self.h, 16, 0, 0)

    def forcar(self):
        alvo = self.api.OpenProcess(1, False, self.pid)
        self.validar()
        self.api.TerminateProcess(alvo, 1)

    def abrir(self):
        os.startfile(self.atalho())


class Vigia:
    def __init__(self, motor, registro, janela):
        self.motor, self.registro, self.j = motor, registro, janela
        self.fim = threading.Event()
        self.ocupado = threading.Event()
        self.abandonar = self.fechado = False
        self.erro = ''
        self.desde = None

    def parar(self):
        return self.fim.is_set() or self.motor.parar.is_set()

    def observar(self, agora):
        if not self.j.travada():
            if self.ocupado.is_set():
                self.motor.supervisor.espera_travamento += agora-self.desde
                self.motor.log('SAJ voltou a responder. Retomando a etapa.')
            self.desde = None
            self.ocupado.clear()
            return
        self.ocupado.set()
        if self.desde is None:
            self.desde = agora
            self.motor.log('SAJ sem resposta. Comandos suspensos.')
        elif agora-self.desde >= 180 and not self.parar():
            self.abandonar = True
            self.reiniciar(agora)

    def registrar(self):
        pasta = Path(__file__).resolve().parent/'ocorrencias_saj'
        pasta.mkdir(exist_ok=True)
        dados = dict(hora=time.strftime('%Y-%m-%d %H:%M:%S'), pid=self.j.pid,
                     processo=self.registro['processo'], etapa=self.motor.fase,
                     concluidas=list(self.motor.concluidas))
        with (pasta/'travamentos.jsonl').open('a', encoding='utf8') as f:
            f.write(json.dumps(dados, ensure_ascii=False)+'\n')
            f.flush()
            os.fsync(f.fileno())

    def reiniciar(self, agora):
        self.j.atalho()
        self.registrar()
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
            while not self.parar():
                if self.j.h or self.j.localizar():
                    self.observar(time.monotonic())
                    if self.abandonar:
                        break
                self.fim.wait(5 if self.j.h else 1)
        except Exception as exc:
            self.erro = str(exc)
            self.abandonar = self.ocupado.is_set()
            self.motor.log('Monitor de travamento SAJ indisponível nesta linha. '+self.erro)

    def reabrir(self):
        self.j.abrir()
        nova = Janela()
        anterior = None
        for _ in range(180):
            if self.motor.parar.wait(1):
                return False
            if nova.localizar() and nova.exe == self.j.exe and not nova.travada():
                if anterior == (nova.h, nova.pid):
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
    t.start()
    _local.vigia = v
    try:
        try:
            resultado = executar(registro, acoes)
            conferir()
        except InterromperLinha:
            pass
        except Exception:
            if not v.ocupado.is_set():
                raise
            try:
                conferir()
            except InterromperLinha:
                pass
            else:
                raise
    finally:
        _local.vigia = None
        if not v.abandonar:
            v.fim.set()
        t.join()
    if motor.parar.is_set():
        raise parada('Parada solicitada durante a espera do SAJ')
    if not v.abandonar:
        return resultado
    motivo = 'Travamento do SAJ na etapa '+str(motor.fase)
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
    raise Recuperado(motivo+'. SAJ reiniciado. Linha interrompida sem repetição automática.')
