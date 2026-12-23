"""Ensaio do editor com Memo nativo em processo Windows separado."""
import sys, subprocess, time
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import Mock,patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import win32gui as w,win32con as c
titulo='Ensaio de colagem 1462'
if '--campo' in sys.argv:
    h=w.CreateWindow('STATIC',titulo,c.WS_OVERLAPPEDWINDOW|c.WS_VISIBLE,100,100,640,440,0,0,0,None)
    edit=w.CreateWindow('EDIT','antigo',c.WS_CHILD|c.WS_VISIBLE|c.ES_MULTILINE,10,10,560,300,h,1148,0,None)
    w.SetFocus(edit)
    w.PumpMessages()
    sys.exit()
from test_preparo_1460 import m
import pyautogui as pg, pyperclip
from pywinauto import Desktop
child=subprocess.Popen([sys.executable,__file__,'--campo'])
try:
    for _ in range(100):
        h=w.FindWindow('STATIC',titulo)
        if h and w.FindWindowEx(h,0,"EDIT",None):break
        time.sleep(.05)
    janela=Desktop(backend='win32').window(handle=h).wrapper_object()
    janela.set_focus()
    pg.moveTo(350,250)
    x=object.__new__(m.observacao.Motor)
    x.pg=m.TecladoProtegido(pg)
    x.entrada_editor=m.EntradaPreparo(x.pg)
    x.aguardar=time.sleep
    x.verificar=x.log=x.etapa=Mock()
    clip=pyperclip.paste()
    alvo=NS(left=200,top=180,width=240,height=20)
    with patch.object(m.observacao,'janela_saj_no_ponto',return_value=janela):
        x.preencher_observacao(alvo,'Observação 1462')
    assert Desktop(backend='win32').window(handle=w.GetDlgItem(h,1148)).wrapper_object().window_text()=='Observação 1462'
    assert pyperclip.paste()==clip
finally:
    child.terminate()
    child.wait(timeout=10)
