# Storyline: a espinha do argumento (o que o deck diz)

Disciplina narrativa portada do `brianlee0113/hire-your-mck` (skill de decks estilo McKinsey,
ex-consultor; lida em 2026-12-10). Daqui veio **só o pensamento**: regras de argumento,
formato-agnósticas. Nada do motor dele entrou (PowerPoint, Excel de fontes, `check.py`, catálogo de
tipos de slide, temas e fontes ficaram de fora; o visual, os 90 diagramas e as marcas já são nossos).

Estas regras mandam no **conteúdo** (o que cada slide afirma e prova). Não mexem em cor, fonte, logo
nem layout: ali vale o Manual da Marca e o `frontend-slides`. Convivem com o `receitas-comerciais.md`:
aquele dá a **sequência** de um deck comercial (arco de proposta); este dá como **cada título**
carrega o argumento, qualquer que seja a sequência. Base comum: Pirâmide (resposta, argumentos,
provas) e lógica horizontal/vertical.

## Portão (Fase 0.75): trave isto antes de qualquer diagrama ou animação

1. **Pensamento governante**: uma frase, a resposta que o deck inteiro prova.
2. **Sumário executivo**: 3 a 5 marcadores "e daí"; cada um vira uma seção.
3. **Título de ação de cada slide**: a lista dos títulos, em ordem.

Portão: **tape o corpo**. Lendo só os títulos em ordem, o argumento inteiro aparece, sem buraco?
Se não, conserte a espinha antes de desenhar um único slide. Diagrama e animação servem ao
argumento, nunca o inventam.

## N · Regras de narrativa

**N1 · Pensamento governante.** O deck prova uma frase só. Resposta no topo, argumentos abaixo,
provas no corpo (Pirâmide). Não é "o tema do deck"; é a resposta à decisão em jogo.

**N2 · O sumário executivo sozinho conta a história inteira.** 3 a 5 marcadores, cada um uma frase
"e daí" completa, na ordem. Cada marcador vira **exatamente uma seção**; cada slide de conteúdo
pertence a um marcador. Lido sozinho, o sumário é o deck em miniatura. Numeração do sumário bate com
a das seções.

**N3 · Título de ação em todo slide.** Quem lê só o título entende a mensagem do slide. O corpo
**prova** o título, não o completa. Nada de rótulo ("Análise de margem", "Mercado") nem de frase sem
juízo ("A margem é importante").
- Portão (você julga): tape o corpo. Dá para afirmar a conclusão do slide só pelo título? Há no
  corpo uma conclusão que falta no título?

**N4 · O título dá a implicação, não a leitura do gráfico.** Diga o que a prova significa para a
decisão, não os números que o gráfico já mostra. Varie a forma da frase: implicação no sujeito
("Marca própria é nossa maior alavanca de margem"), implicação antes de dois-pontos ("O mercado está
aberto: menos de 6% das menores empresas usam IA"), ou o fato implicando o resto. Ler número do
gráfico é tarefa de quem lê.
- Portão: tire os números do título. O que sobra é um juízo (oportunidade, risco, ação)? Se só lista
  valores, reescreva.

**N5 · Lógica horizontal: os títulos, em ordem, são o argumento.** Conecte títulos vizinhos
("Porém", "Como resultado", "Com isso") para lerem como uma história, mas não pelo mesmo molde.
**Nunca** termine todo título em ", então ...". Varie a forma (uma oração; implicação com dois-pontos;
frase com "Com ..."). Se um conector aparece em mais de um quarto dos títulos, ou em três seguidos,
quebre o padrão.

**N6 · Lógica vertical: tudo no slide prova o título.** Todo elemento sustenta o mesmo título;
corte o que não sustenta. Destaque (verde/acento) só no que o título nomeia; o resto fica neutro.

**N7 · Um slide, um tópico; um gráfico, uma mensagem.** Aprofundar um ponto com várias provas é
bom; misturar pontos diferentes, não. Se precisa de "e" para juntar dois pontos distintos, são dois
slides; se são dois lados do mesmo ponto, dois painéis. A mensagem escolhe o tipo de gráfico, não o
formato do dado.

**N8 · Título curto.** 2 linhas, no máximo cerca de 21 palavras (mediana perto de 14). Acima de 25
palavras ou 3 linhas, reescreva. Cabeçalho de painel, coluna ou caixa também abre com o seu "e daí",
não com rótulo.

**N9 · Nunca repita a informação nem encha espaço.** Sidebar, callout ou rodapé tem de **acrescentar**
uma leitura ou um dado novo, não reafirmar o que o gráfico já mostra, nem uma soma ou diferença simples
dele (100% menos 64%). Espaço sobrando: aprofunde a mesma mensagem (outro motor, uma etapa, um dono),
nunca uma métrica de outro slide. Fechamento não repete o sumário: só próximos passos (ou algo novo).

**N10 · MECE.** Itens de framework, seções e alavancas não se sobrepõem e não deixam buraco.

**N11 · Todo número mostra a base.** Número interno leva fonte e data (é a lição D7; report
distribuído tem o QA S1). Estimativa mostra a conta no próprio slide (entradas e resultado), não um
passo de aritmética. Número que o cliente não deu: faixa tracejada "espessura ilustrativa", nunca um
valor inventado (receita do `receitas-comerciais.md`). Sem base, o slide marca o que falta.

**N12 · Nenhum tipo de slide domina.** Em deck de 15 ou mais slides, o tipo mais usado fica perto de
um quarto das páginas. Varie a família de diagrama ao longo do deck (já é regra da Fase 2). Página só
de frase-manifesto é rara: fora de deck analítico.

## Deep deck (opcional: decisão trabalhada como problema, 30 a 60 slides)

Só quando o usuário pede trabalhar uma decisão a fundo (estratégia, entrada de mercado). Processo de
sete passos (Conn e McLean, *Bulletproof Problem Solving*). Pesado; não use em deck comercial comum.

- **Defina o problema primeiro.** Uma frase: foco no resultado, mensurável, com prazo, no nível que
  o decisor controla. Resposta de um dia em três partes: situação, complicação, resolução.
- **Árvore de questões vira seções.** 3 a 5 ramos de nível 1, cada um uma **hipótese testável** (não
  rótulo); cada ramo é uma seção e um item do sumário. Ramos grandes mas fora do nosso controle vão
  para o apêndice "o que não perseguimos", com o motivo.
- **Todo ramo-folha é provado.** Cada folha tem pelo menos um slide de prova, com código ("2a") no
  começo do título.
- **O dado reescreve os títulos.** Depois da análise, cada folha recebe veredito: confirmada,
  revista ou refutada. Hipótese refutada ou revista nunca sobrevive como título; o pensamento
  governante e o sumário se reescrevem a partir dos vereditos.
- **Frente curta, seções iguais, apêndice espelha o corpo, "como fazer acontecer" por último** (com
  dono, data e próximos passos; fecha o anti-padrão A12 do `receitas-comerciais.md`).

## QA de storyline (Fase 4: você julga, não há script)

1. Tape o corpo e leia só os títulos, em ordem: contam a história inteira, sem buraco? (N3, N5)
2. Cada item do sumário executivo vira exatamente uma seção, e toda seção tem o seu item? (N2)
3. Cada slide prova uma única mensagem, e tudo nele sustenta o título? (N6, N7)
4. Algum título é rótulo ou leitura de gráfico em vez de juízo? (N3, N4)
5. Algum conector (", então") ou forma de frase domina os títulos? (N5)
6. Sidebar, callout ou rodapé acrescenta algo, ou só repete o corpo? (N9)

Conserte na espinha (título, ordem, sumário) antes de mexer no visual.
