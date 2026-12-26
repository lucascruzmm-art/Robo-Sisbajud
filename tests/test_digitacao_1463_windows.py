"""Envia números fictícios ao campo nativo isolado do ensaio de colagem."""
import sys,subprocess,time
from pathlib import Path
from unittest.mock import Mock
import win32gui as w
import pyautogui as pg
from pywinauto import Desktop
from test_digitacao_1463 import m,motor
child=subprocess.Popen([sys.executable,str(Path(__file__).with_name('test_colagem_1462_windows.py')),'--campo'])
try:
    for _ in range(100):
        h=w.FindWindow('STATIC','Ensaio de colagem 1462')
        if h and w.FindWindowEx(h,0,'EDIT',None):break
        time.sleep(.05)
    desktop=Desktop(backend='win32')
    janela=desktop.window(handle=h).wrapper_object()
    assert janela.process_id()==child.pid
    janela.set_focus()
    campo=desktop.window(handle=w.GetDlgItem(h,1148)).wrapper_object()
    def limpar():
        campo.set_edit_text('')
        campo.click_input()
        assert campo.window_text()=='' and w.GetForegroundWindow()==h
    x=motor(m.TecladoProtegido(pg))
    x.limpar_para_proximo=limpar
    import entrada_processo as ep
    from unittest.mock import patch
    x._ponto_juntada=campo.rectangle().mid_point()
    x._ponto_juntada=(x._ponto_juntada.x,x._ponto_juntada.y)
    sim=patch.object(ep.nav,'localizar_pagina',return_value=h)
    sim.start()
    for numero in ('0000012-34.2025.8.26.0090','0000012-34.2025.8.26.0090','0000013-56.2025.8.26.0090'):
        x.acoes_integradas=('juntada','peticoes')
        x.carregar_processo({'processo':numero})
        assert campo.window_text()==m.principal.digitos(numero)
    limpar()
    x.garantir_pesquisar=x.preparar_regiao_resultado=x.aguardar_grade_limpa=x.verificar_foco_consulta=Mock()
    x.campo_processo=Mock(return_value=(None,(300,230)))
    x.aguardar_consulta=Mock(return_value=True)
    x.entrada_preparo=m.EntradaPreparo(x.pg)
    x.entrada_pesquisa_rapida=m.EntradaPreparo(x.pg,.02)
    x._consulta_observacao=True
    x.log=Mock()
    x.aguardar=time.sleep
    m.observacao.Motor.consultar_processo(x,{'processo':numero})
    assert campo.window_text()=='0000013562025'
finally:
    if 'sim' in globals():sim.stop()
    child.terminate()
    child.wait(timeout=10)
