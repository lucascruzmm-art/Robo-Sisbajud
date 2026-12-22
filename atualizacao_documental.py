"""Espera condicional pela mesma página documental após o cadastro de petições."""
import time

def aguardar(motor,pagina,conferir,tempo=15):
    limite=time.monotonic()+tempo;avisou=False
    motor.etapa('aguardar Digitalização disponível para atualizar petições')
    while True:
        motor.verificar()
        try:
            conferir(motor,pagina)
            if avisou:motor.log('Digitalização disponível; continuar da atualização pendente, sem repetir cadastro ou juntada.')
            return pagina
        except RuntimeError as exc:
            if not str(exc).startswith(('A página do SAJ está bloqueada','Outra janela está ativa ou o formulário está bloqueado','A página do SAJ não ficou ativa')):raise
            if not avisou:
                motor.log('Digitalização temporariamente indisponível após petições; aguardar até '+str(tempo)+' segundos na mesma tentativa.')
                avisou=True
            reativar=getattr(motor,'reativar_documentos_apos_peticoes',None)
            if callable(reativar):reativar(pagina)
        restante=limite-time.monotonic()
        if restante<=0:raise RuntimeError('Digitalização não ficou disponível após petições em '+str(tempo)+' segundos; atualização preservada para retomar.')
        motor.aguardar(min(.1,restante))
