## Recuperação de pausas curtas do SAJ

Com o SAJ disponível, a verificação normal continua a cada cinco segundos. Se o programa deixar de responder, o monitor reduz a pausa entre consultas ao Windows para 0,25 s nos primeiros três segundos, 0,5 s até dez segundos, 1 s até trinta segundos e 5 s depois disso. Cada consulta pode levar até 0,5 s. O histórico registra a duração da suspensão dos comandos.

O monitor volta à frequência normal quando o SAJ responde. O limite de 180 segundos de travamento contínuo, o tratamento do SAJ-001, a limpeza duplicada e as verificações de sigilo foram preservados. O ganho de tempo depende da duração das indisponibilidades no lote.

[Versão aprovada 1.4.83](https://github.com/lucascruzmm-art/Robo-Sisbajud/releases/tag/v1.4.83)
