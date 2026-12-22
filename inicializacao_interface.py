"""Estado inicial da interface; não altera opções operacionais ou motores."""

def preparar(app):
    import tkinter as tk
    vistos=set()
    def limpar(valor):
        if isinstance(valor,dict):
            for item in valor.values():limpar(item)
        elif valor is not None and id(valor) not in vistos:
            vistos.add(id(valor));valor.set(False)
    for nome in ('acoes_vars','sisbajud_vars','subopcoes_vars','grupos_vars','desdobrar_opcoes_vars'):
        limpar(getattr(app,nome,{}))
    for nome in ('consulta_relacionamento','consulta_nome'):
        limpar(getattr(app,nome,None))
    app.atualizar_opcoes()
    try:app.root.state('zoomed')
    except tk.TclError:
        try:app.root.attributes('-zoomed',True)
        except tk.TclError:
            from exibicao_adaptavel import area_util
            x,y,w,h=area_util(app.root)
            app.root.geometry(f'{w}x{h}{x:+d}{y:+d}')
