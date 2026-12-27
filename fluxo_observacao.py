"""Tempos mínimos antes das verificações originais do editor."""
def pausa(motor,chave,anterior):
    if anterior!=1 or getattr(motor,'_consulta_observacao',False) is not True:
        return anterior
    return {'obs_limpar':.08,'obs_confirmar':.12,'obs_editar':.1,
            'obs_fechar':.15}.get(chave,anterior)
