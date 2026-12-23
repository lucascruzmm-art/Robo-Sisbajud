"""Tempos mínimos antes das verificações originais do editor."""
def pausa(motor,chave,anterior):
    if anterior!=1 or getattr(motor,'_consulta_observacao',False) is not True:
        return anterior
    return {'obs_limpar':.2,'obs_confirmar':.3,'obs_editar':.25,
            'obs_fechar':.35}.get(chave,anterior)
