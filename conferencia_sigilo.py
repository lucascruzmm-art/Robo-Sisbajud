"""A imagem pode indicar presença. Para ausência, exigir árvore completa e estável."""
import re
import unicodedata
from collections import namedtuple
from cnj_digitalizacao import numero_completo

Caixa = namedtuple('Caixa','left top width height')


def normalizar(texto):
    ascii_ = unicodedata.normalize('NFKD', str(texto)).encode('ascii','ignore').decode()
    return re.sub('[^A-Z0-9]', '', ascii_.upper())


def analisar_rotulos(rotulos):
    for nome in rotulos:
        if re.fullmatch(r'PECASSIGILOSAS[0-9]*', nome):
            return True
    if not rotulos or any(not n or 'SIGIL' in n or n.startswith('PECASSIG') for n in rotulos):
        return None
    return False


def inventario(arvore, total, esperado, verificar):
    if not 2 <= total <= 20000 or len(esperado)!=20:
        return None
    raizes=list(arvore.roots())
    if len(raizes)!=1 or numero_completo(raizes[0].text())!=esperado:
        return None
    fila=list(raizes[0].children())
    nomes=[]
    while fila:
        if len(nomes)>=total-1:
            return None
        if len(nomes)%20==0:
            verificar()
        item=fila.pop()
        nome=normalizar(item.text() or '')
        nomes.append(nome)
        if re.fullmatch(r'PECASSIGILOSAS[0-9]*',nome):
            return True
        fila.extend(item.children())
    if len(nomes)!=total-1 or analisar_rotulos(nomes) is not False:
        return None
    return tuple(nomes)


def quantidade(h):
    import ctypes as c
    from ctypes import wintypes as w
    valor=c.c_size_t()
    enviar=c.WinDLL('user32').SendMessageTimeoutW
    enviar.argtypes=[w.HWND,w.UINT,w.WPARAM,w.LPARAM,w.UINT,w.UINT,c.POINTER(c.c_size_t)]
    enviar.restype=w.LPARAM
    if not enviar(h,0x1105,0,0,2,500,c.byref(valor)):
        return 0
    return valor.value


def nativo(motor, h, esperado):
    import win32gui as w
    from pywinauto.controls.common_controls import TreeViewWrapper
    classe=w.GetClassName(h).lower()
    if 'tree' not in classe or 'virtual' in classe:
        return None
    total=quantidade(h)
    if not total:
        return None
    leitura=inventario(TreeViewWrapper(h),total,esperado,motor.verificar)
    return leitura if quantidade(h)==total else None


def interpretar_ocr(linhas, regiao):
    x,y,largura,altura=regiao
    caixas=[]
    suspeita=False
    legivel=False
    for linha in linhas:
        texto=normalizar(linha['text'])
        legivel |= len(re.sub('[0-9]', '',texto))>=4
        suspeita |= 'SIGIL' in texto or 'PECASSIG' in texto
        palavras=linha.get('words') or [linha]
        for i,p in enumerate(palavras):
            nome=normalizar(p['text'])
            if nome=='PECAS' and i+1<len(palavras):
                nome+=normalizar(palavras[i+1]['text'])
            if re.fullmatch(r'PECASSIGILOSAS[0-9]*',nome):
                e,t,l,a=(int(p[k]) for k in ('left','top','width','height'))
                if 0<=e<largura and 0<=t<altura and l>0 and a>0 and e+l<=largura and t+a<=altura:
                    caixas.append(Caixa(x+e,y+t,l,a))
    if len(caixas)==1:
        return True,caixas[0]
    return (None if suspeita or caixas or not legivel else False),None


def contexto(motor,regiao):
    import win32gui as w
    atual=motor.identificar_arvore_superior_agora()
    if not atual:
        return None
    h,rect=atual
    x,y,l,a=regiao
    if tuple(rect)!=(x,y,x+l,y+a):
        return None
    for dy in (10,a//2,a-12):
        sobre=w.WindowFromPoint((x+min(80,l//2),y+dy))
        if sobre!=h and not w.IsChild(h,sobre):
            return None
    return h


def conferir(motor,regiao,ocr,parada):
    h=contexto(motor,regiao)
    if not h:
        return None,None
    registro=getattr(motor,'registro_corrente',None) or {}
    esperado=re.sub(r'\D','',str(registro.get('processo','')))
    def ler():
        try:
            return nativo(motor,h,esperado)
        except parada:
            raise
        except motor.pg.FailSafeException:
            raise
        except Exception as exc:
            motor.log('Leitura nativa inconclusiva: '+str(exc)[:150])
            return None
    antes=ler()
    motor.verificar()
    captura=motor.pg.screenshot(region=regiao)
    linhas=ocr(captura,motor.verificar,tempo=6)
    visual,caixa=interpretar_ocr(linhas,regiao)
    motor.verificar()
    if contexto(motor,regiao)!=h:
        return None,None
    if captura.tobytes()!=motor.pg.screenshot(region=regiao).tobytes():
        return None,None
    if visual is True or antes is True:
        motor.log('Peças sigilosas identificado por '+('OCR.' if visual else 'leitura nativa.'))
        return True,caixa
    if antes is None or visual is None:
        return None,None
    depois=ler()
    if depois is True:
        return True,None
    if isinstance(antes,tuple) and antes and depois==antes and contexto(motor,regiao)==h:
        motor._prova_sem_sigilo=(h,regiao,esperado,antes)
        motor.log(f'Árvore do processo conferida com {len(antes)} itens estáveis e leitura visual sem indício de sigilo.')
        return False,None
    return None,None


def revalidar(motor,prova):
    if not prova:
        return False
    h,regiao,esperado,nomes=prova
    registro=getattr(motor,'registro_corrente',None) or {}
    if re.sub(r'\D','',str(registro.get('processo','')))!=esperado:
        return False
    if contexto(motor,regiao)!=h:
        return False
    atual=nativo(motor,h,esperado)
    return isinstance(atual,tuple) and bool(atual) and atual==nomes and contexto(motor,regiao)==h
