"""Avisos sonoros de erro e conclusão, executados fora da interface."""
import threading
import time


def tocar_tres_vezes():
    try:
        import winsound
        for indice in range(3):
            winsound.Beep(1100, 350)
            if indice < 2:
                time.sleep(.2)
    except (ImportError, RuntimeError, OSError):
        pass


def avisar_erro():
    threading.Thread(target=tocar_tres_vezes, daemon=True).start()


def tocar_uma_vez():
    try:
        import winsound
        winsound.Beep(1100, 350)
    except (ImportError, RuntimeError, OSError):
        pass


def avisar_conclusao():
    threading.Thread(target=tocar_uma_vez, daemon=True).start()
