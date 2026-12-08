# Catálogo de diagramas (100% da galeria diagram-design, 90 modelos em 52 tipos)

Fonte: https://cathrynlavery.github.io/diagram-design/ (MIT), cópia local em `vendor/diagram-design/assets/` (commit `0eeda75`, ver `vendor/SOURCES.md`). "Modelo" é o nome do arquivo `example-<modelo>.html`; um tipo (`type-<tipo>.md`) pode ter vários modelos e variantes.
Versão na marca Wibx: gerada por `python3 scripts/brand_gallery.py <projeto>/diagramas` (nunca dentro da pasta da skill).
Cada modelo tem `example-<modelo>.html` (claro), `-dark.html` (escuro; use em deck escuro) e `-full.html` (editorial). Modelos marcados com ◐ só têm uma variante.
Referência de tipo (regras de layout, orçamento de nós): `vendor/diagram-design/references/type-<tipo>.md`. Variantes que moram no arquivo de outro tipo: `arc-diagram` em `type-dependency.md`, `box-plot` em `type-scatter.md`, `architecture-containment` em `type-architecture.md`, `import-plantuml` em `import-plantuml.md`.

## Como escolher (pergunta → modelo)

| O slide precisa mostrar... | Modelo |
|---|---|
| como um sistema funciona por dentro | architecture · architecture-containment · high-level · deployment |
| o antes e o depois de uma migração ou extração de serviço | architecture-delta |
| o antes (processo atual, manual, com dor) | it-state |
| uma decisão com caminhos | flowchart |
| quem fala com quem, em ordem | sequence · sequence-oauth |
| quem faz o quê ao longo do tempo | swimlane · process · data-flow |
| um método ou playbook em 3 a 7 etapas numeradas ("como funciona") | steps |
| ramificação de código, release, hotfix, rebase × merge | git-graph |
| tarefas com duração e dependência, caminho crítico e folga | schedule-network |
| comandos, eventos e leituras ao longo de etapas de negócio | event-modeling |
| estados e transições de uma coisa | state · state-lifecycle |
| um ciclo que se reforça | loop |
| onde estamos / roadmap | timeline · gantt |
| prioridade, posicionamento 2×2 | quadrant · quadrant-consultant · wardley |
| interseção de requisitos | venn |
| hierarquia / escopo | tree · org-chart · nested · layers · pyramid |
| requisito, design e teste ligados por ID (com furo visível) | requirement-traceability |
| um produto ou stack aberto em camadas físicas, na ordem de montagem | exploded · exploded-phone · exploded-keyboard · exploded-unboxing · exploded-ai-stack |
| planta de um andar, campus ou depósito, vista de cima em ângulo | axonometric-plan · axonometric-plan-campus · axonometric-plan-warehouse · axonometric-plan-coffee-shop |
| números: comparação, evolução, composição | bar · line · waterfall · treemap · marimekko · sankey |
| um todo contado em 100 unidades iguais (64 de 100, avanço, capacidade) | unit-grid |
| distribuição / risco | scatter · bubble · beeswarm · box-plot · ridgeline · heatmap |
| ranking e virada | bump · slopegraph · streamgraph |
| perfil multicritério | radar · polar |
| causa-raiz | fishbone |
| experiência do cliente | journey · story-map |
| o que o cliente vê e o que fica escondido atrás da linha de visibilidade | service-blueprint |
| trabalho em andamento | kanban |
| dados / modelo técnico | er · db-schema · uml-class · dependency · arc-diagram · dp-security-matrix |
| processo biológico (espécies e reações) | sbgn |
| plataforma de dados | datalake · medallion · dp-integration · high-level-vertical |
| regra passo a passo / segurança | policy-trace-animated · queue-animated · paved-road-animated |

## Padrões de slide próprios (fora da galeria)

| Padrão | Use para | Arquivos |
|---|---|---|
| **Confronto** ("um minuto de operação") | nós × concorrente (performance, custo, tempo): dois painéis lado a lado com logos, linha do tempo compartilhada, blocos surgindo no instante real e ligados por **corrente** que se revela do bloco anterior ao novo, contadores ao vivo (processadas + número de blocos), frase-resumo com multiplicador | `templates/duel-slide.html`, `templates/duel.css`, `templates/duel-hook.js` (hook `data-hook="duel"`) |

## Receitas de animação (controller.js: `data-seq`, `.draw`, `.pop`, `.fade`)

- **R-FLUXO** (arquitetura, fluxos, processos): zonas `.fade` seq 0 → nós `.pop` na ordem do fluxo → conectores `.draw` com o mesmo seq do nó de destino (ponta aparece na chegada) → rótulos `.fade` → legenda por último. Opcional: pacotes de dados no caminho principal com `data-packet` em **todos** os conectores desse caminho (o controller segue o path real, inclusive cotovelos; lições A7).
- **R-SEQ** (sequência): atores e linhas de vida `.fade` seq 0 → cada mensagem `.draw` em seq crescente, de cima para baixo → fragmentos alt/opt `.fade` junto da 1ª mensagem interna.
- **R-HIER** (tree, org, pyramid, layers, nested, containment, exploded, axonometric-plan): raiz/camada base primeiro, depois nível a nível (seq = profundidade); pirâmide de baixo para cima; nested de fora para dentro.
- **R-BARRA** (bar, waterfall, gantt, marimekko): eixos `.draw` seq 0 → barras com classe `.grow` (horizontal cresce da esquerda; `data-grow="y"` cresce de baixo), cada uma com seu `data-seq` (sem ele a barra não anima), em stagger; waterfall em sequência cumulativa; valores `.fade` ao fim de cada barra.
- **R-LINHA** (line, slopegraph, bump, ridgeline, streamgraph, arc-diagram): eixos → cada série `.draw` (stroke) com seq por série, a focal por último → pontos `.pop` → rótulos.
- **R-PONTO** (scatter, bubble, beeswarm, box-plot, unit-grid, heatmap, treemap): eixos/grade → pontos/células `.pop` em stagger (heatmap por linha; treemap do maior para o menor) → foco destacado por último.
- **R-RADIAL** (radar, polar, venn, loop): grade/círculos `.draw` → preenchimentos `.fade` → polígono/fatia focal `.pop` → rótulos. Loop: arcos no sentido horário + `.flow` contínuo.
- **R-FLUXO-VOLUME** (sankey): nós `.fade` → faixas reveladas da esquerda para a direita (clipPath animado ou opacidade em stagger por coluna) → faixa focal por último.
- **R-QUADRO** (quadrant, wardley, kanban, journey, story-map, fishbone, matrix): eixos/colunas → itens `.pop` por grupo → curva (journey) `.draw` → foco.
- **R-PASSO** (modelos *-animated): já têm controlador próprio (`data-motion-root`); no deck, use o ritmo `data-step` e mantenha 1 passo por clique se o apresentador precisar narrar.

Regras comuns: nada anima sem motivo (hierarquia, narrativa, estado); reduced-motion mostra o quadro final; setas com `marker-end` sempre via `.draw` (lições A2).

## Catálogo completo

### Sistemas e arquitetura
| Modelo | Use no deck para | Tipo | Anim. |
|---|---|---|---|
| architecture | componentes e conexões de um sistema | architecture | R-FLUXO |
| architecture-containment | rede com escopos aninhados (administrativo × tráfego); mostra o que está dentro de qual sub-rede | architecture (seção Containment) | R-HIER |
| architecture-delta | dois mapas sincronizados (antes e depois) com a lista de mudanças: o que sobrevive, nasce, some, muda ou se move | architecture-delta | R-FLUXO (antes, depois, lista) |
| high-level | stack ponta a ponta com faixa de etapas (chevrons), cluster, barra de orquestração e identidade | high-level | R-FLUXO |
| high-level-vertical | mesmo, com faixa vertical de temas transversais (segurança, observabilidade) | high-level | R-FLUXO |
| datalake | arquitetura de data lake aberto | architecture | R-FLUXO |
| dp-integration | plataforma: fontes → núcleo → consumidores + camadas de serviço | dp-integration | R-FLUXO |
| deployment | onde o software roda: zonas, hosts, réplicas, portas | deployment | R-HIER |
| dependency | o que depende do quê (fan-in, ciclos) | dependency | R-FLUXO |
| arc-diagram | nós em uma linha e arcos cuja altura é o salto entre camadas; destaca o import que pula uma camada | dependency (variante arc diagram) | R-LINHA (arcos `.draw` do curto ao longo, o focal por último) |
| it-state | cenário atual (antes), com gargalos e dores | it-state | R-FLUXO |
| medallion | camadas de dados por qualidade (bronze/prata/ouro) | medallion | R-HIER |
| layers | pilha de abstração, com camada focal | layers | R-HIER |
| nested | escopo/herança por contenção | nested | R-HIER |
| uml-class | domínio técnico (classes, herança, composição) | uml-class | R-FLUXO |

### Fluxo, processo e tempo
| Modelo | Use no deck para | Tipo | Anim. |
|---|---|---|---|
| flowchart | decisão com ramificações | flowchart | R-FLUXO |
| sequence | mensagens entre atores em ordem | sequence | R-SEQ |
| sequence-oauth | sequência com fragmento alt (sucesso x erro/retry) | sequence | R-SEQ |
| swimlane | processo entre áreas com handoffs | swimlane | R-FLUXO (colunas) |
| process | processo multiárea com passos numerados e tipos de dado | process | R-FLUXO |
| data-flow | quem faz o quê em cada etapa do pipeline | data-flow | R-FLUXO |
| state | máquina de estados | state | R-FLUXO |
| state-lifecycle | ciclo de vida com trilho principal, faixa de recuperação e fins | state | R-FLUXO |
| loop | ciclo que se reforça com hub de estado | loop | R-RADIAL |
| timeline | marcos no tempo | timeline | R-LINHA |
| gantt | plano/cronograma | gantt | R-BARRA |
| steps | 3 a 7 etapas numeradas em um trilho, cada uma com ícone, título e uma frase (método, onboarding, lançamento) | steps | R-FLUXO (trilho `.draw`, depois etapa a etapa `.pop`) |
| git-graph | modelo de branches, release e hotfix: uma raia por branch, merge como commit de dois pais | git-graph | R-FLUXO (raias `.fade`, commits `.pop` por coluna, merges `.draw`) |
| schedule-network | caminho crítico e folga a partir de durações e dependências (atividade no nó) | schedule-network | R-FLUXO (caminho crítico por último) |
| event-modeling | comandos, eventos resultantes e leituras (read models) em etapas ordenadas | event-modeling | R-FLUXO (da esquerda para a direita, três raias) |
| sbgn | processo biológico: moléculas, reações e compartimento, com papel em cada seta | sbgn | R-FLUXO |

### Estrutura e hierarquia
| Modelo | Use no deck para | Tipo | Anim. |
|---|---|---|---|
| tree | taxonomia / decomposição | tree | R-HIER |
| tree-block-decomposition | decomposição rastreável com IDs, entradas e saídas | tree | R-HIER |
| org-chart | responsabilidade, escalonamento, time | org-chart | R-HIER |
| pyramid | hierarquia ranqueada ou funil de conversão | pyramid | R-HIER |
| requirement-traceability | requisito, elemento de design e teste ligados por ID; elo faltando fica visível | requirement-traceability | R-FLUXO |
| er | entidades e relacionamentos (visão de negócio) | er | R-FLUXO |
| db-schema | tabelas físicas, tipos, FKs | db-schema | R-FLUXO |

### Estratégia e posicionamento
| Modelo | Use no deck para | Tipo | Anim. |
|---|---|---|---|
| quadrant | matriz 2×2 (impacto × esforço) | quadrant | R-QUADRO |
| quadrant-consultant ◐ | matriz de cenários estilo consultoria | quadrant | R-QUADRO |
| venn | interseção de requisitos / sweet spot | venn | R-RADIAL |
| wardley | cadeia de valor × evolução (build/buy) | wardley | R-QUADRO |
| fishbone | causa-raiz por categoria | fishbone | R-QUADRO |
| journey | jornada do cliente com curva de sentimento | journey | R-QUADRO |
| story-map | backbone de narrativa com corte de release | story-map | R-QUADRO |
| kanban | trabalho em andamento com WIP | kanban | R-QUADRO |
| service-blueprint | o que o cliente faz e vê (acima da linha de visibilidade) × o que acontece nos bastidores, por etapa | service-blueprint | R-QUADRO |

### Dados e gráficos
| Modelo | Use no deck para | Tipo | Anim. |
|---|---|---|---|
| bar | comparação entre categorias | bar | R-BARRA |
| waterfall | ponte de valor (orçamento A → B) | waterfall | R-BARRA |
| marimekko | composição em duas dimensões (largura e altura) | bar | R-BARRA |
| line | tendência contínua | line | R-LINHA |
| slopegraph | antes × depois | line | R-LINHA |
| bump | mudança de ranking | line | R-LINHA |
| ridgeline | distribuições por série | line | R-LINHA |
| streamgraph | composição ao longo do tempo | line | R-LINHA |
| scatter | correlação de duas variáveis | scatter | R-PONTO |
| bubble | três variáveis (x, y, tamanho) | scatter | R-PONTO |
| beeswarm | distribuição de uma variável, ponto a ponto | scatter | R-PONTO |
| box-plot | resumo de cinco números por grupo (mediana, quartis, extremos), na horizontal | scatter (variante box plot) | R-PONTO (eixo, caixas por linha, o grupo focal por último) |
| unit-grid | um todo em grade 10 por 10: quantas células das 100 estão cheias (avanço, capacidade, respostas) | unit-grid | R-PONTO (células `.pop` em stagger por linha, a focal por último) |
| treemap | parte do todo por área | treemap | R-PONTO |
| heatmap | tabela cruzada com intensidade | heatmap | R-PONTO |
| radar | perfil multicritério (3 a 5 eixos) | radar | R-RADIAL |
| polar | uma série cíclica (horas, meses) | polar | R-RADIAL |
| sankey | volume que se divide e se junta | sankey | R-FLUXO-VOLUME |
| dp-security-matrix | permissões papel × componente | dp-security-matrix | R-PONTO |

### Objetos e espaço (projeção axonométrica)
| Modelo | Use no deck para | Tipo | Anim. |
|---|---|---|---|
| exploded | partes de um objeto ou stack afastadas ao longo de um eixo (camadas de um produto) | exploded | R-HIER (da peça de baixo para a de cima) |
| exploded-phone | teardown: o que existe sob o vidro | exploded | R-HIER |
| exploded-keyboard | camadas de um objeto físico, da tecla ao chassi | exploded | R-HIER |
| exploded-unboxing | unboxing na ordem em que o cliente vê cada peça | exploded | R-HIER |
| exploded-ai-stack | stack de um agente de IA tratado como peças de um produto | exploded | R-HIER |
| axonometric-plan | andar ou site visto de cima em ângulo, com salas e uso | axonometric-plan | R-HIER (base, salas, mobília) |
| axonometric-plan-campus | campus com prédios por fase | axonometric-plan | R-HIER (uma fase por vez) |
| axonometric-plan-warehouse | depósito ou fulfillment com zonas, de doca a doca | axonometric-plan | R-HIER |
| axonometric-plan-coffee-shop | loja ou salão: do acesso até o assento | axonometric-plan | R-HIER |

### Padrões animados e importação
| Modelo | Use no deck para | Tipo | Anim. |
|---|---|---|---|
| policy-trace-animated ◐ | duas requisições avaliadas por regras, até a divergência | semantic: paired traces | R-PASSO |
| queue-animated ◐ | fila / gargalo de entrada | semantic: fan-in queue | R-PASSO |
| paved-road-animated ◐ | caminho seguro autorizado × tentativa bloqueada | semantic: secure paved road | R-PASSO |
| loop-terminal ◐ | loop em skin terminal (posts de dev tool; não usar com marca) | loop + terminal | R-RADIAL |
| import-drawio ◐ | redesenhar diagrama do draw.io na marca | import | R-FLUXO |
| import-mermaid ◐ | redesenhar Mermaid na marca | import | R-FLUXO |
| import-excalidraw ◐ | redesenhar Excalidraw na marca | import | R-FLUXO |
| import-plantuml ◐ | redesenhar PlantUML (sequência e classes) na marca | import | R-FLUXO |
| exploded-ai-stack-animated ◐ | exploded do stack de IA com controle de passos | exploded + motion | R-PASSO |
| exploded-keyboard-animated ◐ | exploded do teclado com controle de passos | exploded + motion | R-PASSO |
| exploded-phone-animated ◐ | exploded do celular com controle de passos | exploded + motion | R-PASSO |
| exploded-unboxing-animated ◐ | unboxing com controle de passos | exploded + motion | R-PASSO |
| axonometric-plan-campus-animated ◐ | campus revelado fase a fase | axonometric-plan + motion | R-PASSO |
| axonometric-plan-warehouse-animated ◐ | depósito revelado por zona | axonometric-plan + motion | R-PASSO |
| axonometric-plan-coffee-shop-animated ◐ | loja revelada do acesso ao assento | axonometric-plan + motion | R-PASSO |

## Levar um modelo para o slide (passo a passo)

1. Gere a galeria na marca dentro do projeto: `python3 scripts/brand_gallery.py <projeto>/diagramas` (uma vez por projeto).
2. Abra o exemplo `-dark` gerado para ver a gramática; leia o `vendor/diagram-design/references/type-<tipo>.md` correspondente (orçamento de nós, regras de conector).
3. Extraia com IDs prefixados: `python3 scripts/extract_svg.py <projeto>/diagramas/<exemplo> <prefixo> --anim`.
4. Remova o `<rect>` de fundo de tela cheia (o slide já tem fundo), adicione `class="dg"`, posicione no palco 1920×1080.
5. Troque o conteúdo pelos dados reais do cliente, nunca invente componente para preencher layout. Se o texto real for maior, redimensione a caixa (grid de 4px).
6. Ajuste `data-seq` à narrativa (receita acima) e `data-step` no `<section>`.
7. QA: `qa_static.py` (ids, paleta, a11y) + `qa_browser.js` (overflow, sobreposição) + capturas no meio e no fim da animação.
