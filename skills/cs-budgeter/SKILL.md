---
name: cs-budgeter
description: |
  Método de cálculo e validação de budget de campanhas Wibx para o CS. Use sempre que alguém
  precisar calcular, conferir, validar ou solicitar budget/saldo de campanha: "calcula o
  budget dessa campanha", "quanto custa essa mecânica", "quanto cadastro no Business",
  "confere o saldo dessa carteira", "monta a solicitação de saldo", "esse budget aguenta
  quantos dias?", "valida esse orçamento". Traz a ordem dos passos, a base de cálculo de cada
  mecânica, a conferência de saldo e a comparação com o histórico, e entrega a linha pronta
  para o card de Solicitação de saldo. Não guarda número nenhum: cotação, taxa e recompensa
  são lidas na hora, no Maestro ou com a pessoa. Campanha com budget insuficiente sai do ar
  no meio, e esta skill existe para evitar isso.
compatibility: Claude Desktop / claude.ai com o conector Maestro e o MCP Notion. Sem o Maestro, os valores do dia são input manual do usuário.
---

# CS Budgeter — cálculo e validação de budget

Budget mal calculado derruba campanha no ar, com pessoas engajadas reclamando em rede social.
O cálculo tem ordem certa e base diferente por mecânica. Esta skill guarda o método; os
números vêm sempre de fora, no dia.

## Regra nº 1: nenhum número de memória

Valor do ponto, cotação, taxa do Business e recompensa padrão mudam. Eles não estão nesta
skill de propósito. Para cada um, registre na resposta **o valor, a fonte e a data/hora**. Se
não houver fonte, pergunte. Nunca use um número lembrado de outra conversa, de um documento
antigo ou de um exemplo.

## De onde vem cada número

**1. Maestro conectado:** use as ferramentas abaixo. Escolha a marca com `list_brands` e
mande o `enterprise_id` dela em `profile`. As de leitura abrem uma tela; para receber o dado,
mande `text_fallback: true`.

| Ferramenta | O que devolve | Para que serve aqui |
|---|---|---|
| `list_brand_campaigns` | as campanhas da marca no Maestro: verba total em WiBX, mecânicas e a divisão em % | achar campanhas parecidas |
| `get_strategy_diagnosis` | o que segurou o resultado da marca no mês (inclusive o tamanho da verba) e o placar, com a verba reservada, usada e devolvida; número sem fonte vem `null`, não zero | ver se a verba sobra ou falta |
| `list_campaign_proposals` | as propostas que o Maestro calculou, com verba, teto por pessoa, recompensa por ação e, em `basis`, a cotação e o dia dela, a faixa e a fonte de cada entrada | usar o cálculo pronto |
| `create_brand_campaign` com `without_proposals: false` | **grava uma campanha nova** e, junto, uma proposta para cada mecânica que o Maestro consegue dimensionar | pedir o cálculo do Maestro |

Cuidados com o cálculo do Maestro:

- Ele **parte de um total que a pessoa informa**. Não inventa a verba do zero, e pode propor
  menos do que o total.
- Ele dimensiona Indica+ e Play. As outras mecânicas ficam só com a % informada.
- `create_brand_campaign` não é simulador: grava a cada chamada. Só chame quando a pessoa
  quer mesmo criar a campanha, com o resumo mostrado e um sim explícito.
- Se a cotação ou os números do app estiverem velhos, ele recusa e não grava nada. Conte o
  motivo à pessoa; não complete com valor de memória.
- Ele não soma a taxa do Business e não lê o saldo da carteira. Os dois continuam nos passos
  3 e 4.

**2. Maestro sem o número, ou não conectado:** peça à pessoa os valores do dia, de uma vez:
valor do ponto, cotação do WiBX, taxa operacional do Business, recompensa por ação e saldo da
carteira. A fonte dela é a planilha oficial e o Business. Sem resposta, pare: não há conta.

## Base de cálculo por mecânica (a pegadinha central)

| Mecânica | Base do débito no Business |
|---|---|
| **Indica+** | Recompensa **máxima em 24h × dias de campanha** |
| **Play** (music/vídeo) | **Total da campanha inteira** |

As duas usam bases diferentes. Calcular Indica+ como Play (ou o contrário) é o erro clássico.
Para as demais mecânicas (Quiz, Circuito, Clique e Responda, Shopping, Pesquisa), use
quantidade × recompensa por ação × limite por usuário, e confirme a base na planilha oficial.

<!-- TODO(time-CS): documentar aqui a base exata de débito das mecânicas além de Indica+ e
     Play, confirmada na planilha oficial. -->

## Procedimento

1. **Colete os inputs:** marca · mecânica(s) · duração (dias) · recompensa por ação ·
   quantidade/limites por usuário · carteira/perfil de destino · os números do dia, pela
   seção acima.
2. **Calcule por mecânica.** Havendo proposta do Maestro para a campanha, use a dela e mostre
   de onde saiu. Sem proposta: pontos × valor do ponto = valor em R$; valor em R$ ÷ cotação =
   WiBX; depois aplique a base de débito da tabela.
3. **Aplique a taxa.** O Business desconta uma taxa operacional do que é cadastrado. Com a
   taxa do dia: `valor a cadastrar = budget alvo ÷ (1 + taxa)`. Mostre alvo e cadastro lado a
   lado. Se a planilha oficial der um valor um pouco diferente (arredondamento), ela manda.
4. **Confira o saldo da carteira** no destino antes de aprovar o número. Budget maior que o
   saldo livre é bloqueio, não aviso. Saldo baixo (abaixo do limiar do time) entra como alerta.
   <!-- TODO(time-CS): confirmar o limiar oficial de "saldo baixo". -->
5. **Compare com o histórico:** 2–3 campanhas parecidas (mesma mecânica, perfil ou porte), em
   `list_brand_campaigns` ou no database de campanhas (`PLACEHOLDER_DB_CAMPANHAS`, campo de
   valor total). Desvio grande sem justificativa é sinal amarelo: aponte antes de seguir. Este
   passo não é opcional; sem ele, o mesmo erro de verba se repete na campanha seguinte.
6. **Saída — linha pronta para o card de Solicitação de saldo:**

   | Nome do Projeto | Hash | Valor | Data limite |
   |---|---|---|---|
   | `<projeto>` | `<hash da carteira>` | `<valor a cadastrar>` | `<data>` |

7. **Aprovação:** validação prévia com os aprovadores designados do time é obrigatória antes
   de subir (quem são está nas instruções privadas do projeto — `PLACEHOLDER_APROVADORES_BUDGET`).
   Recompensa fora do padrão vigente exige aprovação explícita de exceção.

## Verificação

- Cada número usado tem fonte e data/hora na resposta.
- A conta fecha nos dois sentidos: valor cadastrado × (1 + taxa) ≈ budget alvo.
- Base de débito usada bate com a mecânica (Indica+ = 24h × dias; Play = total).
- Saldo da carteira ≥ valor a cadastrar.
- Comparação com histórico registrada na resposta (quais campanhas, quais valores).

## Rollback

Solicitação com valor errado já enviada: corrigir no próprio card com a conta certa e avisar
os aprovadores — nunca abrir uma segunda solicitação paralela para o mesmo projeto.

## Limites

- Esta skill calcula e valida; quem cadastra no Business é humano.
- O Maestro propõe, não publica: ele não escreve no Business.
