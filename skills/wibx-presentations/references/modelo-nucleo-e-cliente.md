# Modelo de pitch: núcleo e cliente

O modelo de pitch sai dos decks mais novos, nunca de um arquivo antigo tido como padrão. O que se repete de um cliente para o outro é o núcleo; o que não se repete foi feito para aquele pitch.

## Como atualizar

1. No Wibx Creative, exporte em HTML o deck mais novo de cada cliente (a exportação traz as edições do time). Guarde numa pasta de trabalho **fora do git**: há nome e proposta de cliente.
2. Escreva o `decks.json` com o cliente e a data de cada arquivo. Sem ele, a data é a do arquivo baixado, que não diz qual deck é o mais novo.
3. `python3 scripts/compare_decks.py <pasta>` e leia o `report.md`.
4. Uma pessoa do comercial confere os três grupos antes de o modelo mudar. O script compara palavras e desenho; não sabe se um slide comum ficou velho.

## Os três grupos

| Grupo | O que é | No modelo |
|---|---|---|
| `core` | mesmo slide em pelo menos 60% dos decks (`--share`) | entra pronto, na versão do deck mais novo |
| `adapted` | mesmo desenho, texto que muda por cliente; costuma ser a proposta de valor | entra o desenho, com o texto a preencher |
| `client` | aparece em poucos decks | não entra; fica o lugar para um slide feito para o pitch |

O `outline.json` traz essa ordem: slides do núcleo, slides de preencher e lugares do cliente entre eles.

## Lugares do cliente que todo pitch tem

- **Proposta de valor:** o texto vem do módulo comercial.
- **O app na mão do cliente:** `templates/qr-slide.html`, com o QR do mockup. Depois da proposta e antes de preço.

## O que o script não vê

- Texto dentro de imagem: dois slides feitos só de imagem são iguais quando o arquivo da imagem é o mesmo.
- Slide comum reescrito por inteiro: sai como dois slides, um de cada deck. Se um slide do núcleo que você conhece não apareceu em `core`, procure-o em "Feitos para um cliente".
