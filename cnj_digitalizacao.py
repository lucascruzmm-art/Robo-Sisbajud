"""Confere CNJ dividido em campos vizinhos, sem aceitar apenas seu prefixo."""
import re


def encontrar_campos(campos, numero):
    esperado = re.sub(r'\D', '', str(numero))
    if len(esperado) != 20:
        return []
    for campo in campos:
        linha = sorted((c for c in campos if abs(c[1]-campo[1]) <= 8), key=lambda c:c[0])
        for inicio in range(len(linha)):
            juntos = ''
            for fim,outro in enumerate(linha[inicio:inicio+4],inicio+1):
                valor = re.sub(r'\D', '', str(outro[2]))
                if not valor:
                    break
                juntos += valor
                if juntos == esperado:
                    return linha[inicio:fim]
                if not esperado.startswith(juntos):
                    break
    return []


def confere_campos(campos, numero):
    return bool(encontrar_campos(campos, numero))


def numero_completo(texto):
    """Extrai um único CNJ completo, sem completar ou corrigir dígitos."""
    padrao = r"(?<![0-9])(?:[0-9]{7}\s*-\s*[0-9]{2}\s*\.\s*[0-9]{4}\s*\.\s*[0-9]\s*\.\s*[0-9]{2}\s*\.\s*[0-9]{4}|[0-9]{20})(?![0-9])"
    numeros = {re.sub(r"\D", "", n) for n in re.findall(padrao, str(texto))}
    return next(iter(numeros)) if len(numeros) == 1 else None


def numeros_dos_campos(campos):
    numeros = set()
    for campo in campos:
        linha = sorted((c for c in campos if abs(c[1]-campo[1]) <= 8), key=lambda c:c[0])
        for inicio in range(len(linha)):
            juntos = ""
            for outro in linha[inicio:inicio+4]:
                texto = str(outro[2]).strip()
                if not re.fullmatch(r"[0-9.\s-]+", texto):
                    break
                juntos += re.sub(r"\D", "", texto)
                if len(juntos) == 20:
                    numeros.add(juntos)
                if len(juntos) >= 20:
                    break
    return numeros


class IdentificacaoInconclusiva(RuntimeError):
    """As funções documentais compartilham o limite por processo."""


def confirmar_complemento(imagem, palavras, numero, ler):
    """Lê o campo cinza ao lado dos 13 dígitos na mesma captura."""
    if len(numero)!=20 or numero[13:]!='8260090':
        return False
    prefixos=[p for p in palavras if p['left']<40 and p['top']<55
              and re.fullmatch(r'[0-9.\s-]+',str(p['text']))
              and re.sub(r'\D','',str(p['text']))==numero[:13]]
    if len(prefixos)!=1:
        return False
    p=prefixos[0]
    largura=p.get('width',0)
    altura=p.get('height',0)
    if largura<50 or altura<5:
        return False
    x=int(p['left']+largura)
    y=int(p['top'])
    # Exclui o número principal e o campo de incidente seguinte.
    faixa=imagem.crop((x,max(0,y-3),x+round(largura*.71),y+int(altura)+4))
    from PIL import ImageOps
    faixa=ImageOps.autocontrast(faixa.convert('L')).resize((faixa.width*4,faixa.height*4))
    linhas=ler(faixa)
    textos=[str(l['text']).strip() for l in linhas if str(l['text']).strip()]
    if len(textos)!=1 or not re.fullmatch(r'[0-9.\s]+',textos[0]):
        return False
    foro=re.sub(r'\D','',textos[0])
    if len(foro)==7 and foro!=numero[13:]:
        raise RuntimeError('Complemento divergente na Digitalização: '+foro)
    return foro==numero[13:]


def entrada(numero):
    return numero[:13] if re.fullmatch(r'[0-9]{13}8260090',numero) else numero
