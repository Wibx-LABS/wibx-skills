# Modelo de pitch: núcleo e cliente

O modelo de pitch sai dos decks mais novos, nunca de um arquivo antigo tido como padrão. O que se repete de um cliente para o outro é o núcleo; o que não se repete foi feito para aquele pitch.

## Como atualizar

1. No Wibx Creative, exporte em HTML o deck mais novo de cada cliente (a exportação traz as edições do time). Guarde numa pasta de trabalho **fora do git** (o script recusa gravar dentro de um repositório): há nome e proposta de cliente.
2. Escreva o `decks.json` com o cliente e a data de cada arquivo. Sem ele, a data é a do arquivo baixado, que não diz qual deck é o mais novo.
3. `python3 scripts/compare_decks.py <pasta>` e leia o `report.md`.
4. Uma pessoa do comercial confere os três grupos. O script compara palavras e desenho; não sabe se um slide comum ficou velho.
5. **Limpe cada slide antes de usar.** Todo slide do núcleo é cópia de um deck de cliente. O relatório lista o nome de cliente, as palavras que mudam entre os decks e todo número, preço e data. Tire o que é do cliente, confira os números com quem responde por eles e troque `"cleared": false` por `true` no `outline.json`.
6. `python3 scripts/compare_decks.py --check <pasta>/outline.json` tem de passar antes de o slide ir para o modelo.

## Os três grupos

| Grupo | O que é | No modelo |
|---|---|---|
| `core` | mesmo slide em pelo menos 60% dos decks (`--share`) | candidato: entra depois de limpo, na versão do deck mais novo |
| `adapted` | mesmo desenho, texto que muda por cliente ou traz o nome dele; costuma ser a capa e a proposta de valor | entra o desenho, sem o texto do cliente |
| `client` | aparece em poucos decks | não entra; fica o lugar para um slide feito para o pitch |

O `outline.json` traz essa ordem: slides do núcleo, slides de preencher e lugares do cliente entre eles.

## Lugares do cliente que todo pitch tem

- **Proposta de valor:** o texto vem do módulo comercial.
- **O app na mão do cliente:** `templates/qr-slide.html`, com o QR do mockup. Depois da proposta e antes de preço.

## O que o script não vê

- Texto dentro de imagem: logo, preço ou nome de cliente numa foto não aparecem na lista. O relatório diz quantas imagens olhar. E dois slides feitos só de imagem são iguais quando o arquivo da imagem é o mesmo.
- Slide comum reescrito por inteiro: sai como dois slides, um de cada deck. Se um slide do núcleo que você conhece não apareceu em `core`, procure-o em "Feitos para um cliente".
- Cliente citado por outro nome: o script procura as palavras do nome que está no `decks.json`. Apelido, produto ou nome de pessoa só aparecem se mudarem entre os decks.
