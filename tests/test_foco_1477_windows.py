"""Alternância real de leitores Win32 em uma janela local sem SAJ."""
import sys, tkinter as tk
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import win32gui as w, espera_juntada as ej, robo_sisbajud_v9 as robo
from editor_observacao import LeitorEditorWindows
r=tk.Tk()
try:
    entrada=tk.Entry(r);entrada.pack();r.update();entrada.focus_force();r.update()
    h=w.GetForegroundWindow()
    ponto=(entrada.winfo_rootx()+5,entrada.winfo_rooty()+5)
    for i in range(100):
        foco=robo.Motor.foco_da_janela(None,h)
        assert foco
        ej.campo(ponto)
        assert LeitorEditorWindows.foco(None,h)==foco
        ej.campo(ponto)
finally:r.destroy()
