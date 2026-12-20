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
