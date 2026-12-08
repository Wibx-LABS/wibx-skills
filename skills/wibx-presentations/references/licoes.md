# Lições aprendidas (erros reais, corrigidos com o usuário)

Origem: deck Cash Management / WiBX (2026-09-23), via pacote apthtml. Itens E5 a E7 do porte para esta skill (2026-09-24).
A9, a 2ª ocorrência da B5, C3, D5 a D7, E8, E10 a E18 e as seções F a H vêm do pacote creativecode (Matheus DOMM, out/2026; decks de tokenização, cashback, proposta comercial e Melhor Dia 2K27), trazidas em 2026-10-20 com IDs que não colidem com os daqui. A frase da A4 do creativecode (o self-check do diagram-design reprova o deck inteiro) foi fundida na A4.
A10 a A15, B9, B10, C4, C5, D9 a D13, E25 a E29 e F4 vêm do pacote creativecode V5 (decks Casas Bahia Pay, Elo Direto, Fiserv, BoostZone, Boletoback, Uau Caixa e Music Máquina, out a dez/2026), trazidas em 2026-12-08. O que já existia aqui foi fundido: a E15 do V5 na E17, a J3 na E24 e a nota do `textInShapes` na A9. O H3 continua livre (a lição do V5 com esse número virou a C5).
Cada item: o que aconteceu, por que, a regra, e como verificar. Leia antes da Fase 4.

---

## A. Diagramas

### A1. Rótulo de conjunto cruzando o traço do círculo vizinho (Venn)
- **Aconteceu:** "Prova imutável" e "Custo sob demanda" encostavam no contorno de outro círculo.
- **Por quê:** posição escolhida no olho, sem medir a caixa real do texto.
- **Regra:** todo rótulo dentro de região (Venn, quadrante, zona) precisa ter os 4 cantos da `getBBox()` **dentro** do próprio conjunto e **fora** dos demais, com folga ≥ 16px do traço. Mesmo tamanho de fonte para rótulos simétricos.
- **Verificar:** `scripts/qa_browser.js` → `apthtmlQA.labelsInCircles(svg, circles, labels)`; se falhar, varra posições (x, y, fonte) e escolha a de maior folga.

### A2. Ponta da seta aparece antes da linha chegar
- **Aconteceu:** marcadores (`marker-end`) ficavam visíveis parados enquanto a linha ainda se desenhava.
- **Por quê:** `stroke-dasharray/offset` esconde só o traço; o marcador é renderizado independente.
- **Regra:** em toda linha animada com draw, remova `marker-end` no início da timeline e recoloque via `tl.call()` em `at + dur * 0.96`. Já implementado em `templates/controller.js`.
- **Verificar:** screenshot NO MEIO da animação (≈1,2 s após entrar no slide), não só no fim.

### A3. Raios do loop curtos / invisíveis
- **Por quê:** hub largo + raio do anel pequeno deixam só ~20px de raio diagonal.
- **Regra:** geometria paramétrica em `templates/diagrams.py` (chamada pelo `parts.py` do projeto); após gerar, confira que cada raio tem ≥ 40px visíveis. Ajuste `R` antes de encolher o hub.

### A4. Contrato de acessibilidade só nos SVGs de diagrama
- **Por quê:** validar o deck inteiro como se fosse um diagrama conta logos, ícones e scripts. O self-check do diagram-design (`vendor/diagram-design/scripts/self_check.py`) espera um arquivo com UM diagrama e reprova o deck inteiro.
- **Regra:** valide o contrato (role=img, `<title>` primeiro filho, ids prefixados, aria-labelledby title+desc) só nos SVGs de diagrama. `qa_static.py` faz isso.
- **Por diagrama:** o `verify_geometry.py` do diagram-design continua valendo (máscara de rótulo sobre nó, regra 6 da §6 do `vendor/diagram-design/SKILL.md`). Desde o commit `0eeda75` ele vem no vendor: `python3 vendor/diagram-design/scripts/verify_geometry.py <diagrama>.html` (só stdlib).

### A5. Diagramas: remover slide antigo deixou restos
- **Regra:** substitua seções inteiras com um único Edit (texto exato lido com Read); nunca comente blocos com `<!-- -->` (comentários internos quebram). Depois, `qa_static.py` acusa ids duplicados.

### A7. Pacote de dados só em uma das linhas do caminho
- **Aconteceu:** na arquitetura, a bolinha só saía na linha do Débito; Crédito e Ajustes (linhas com cotovelo) ficavam sem.
- **Por quê:** pacotes eram círculos soltos animados com `translateX`, que só anda em linha reta; desenhei só onde a reta coincidia. A bolinha não sabia qual caminho seguir.
- **Regra:** pacote nunca é um elemento avulso. Marque o conector com `data-packet` e o controller gera a bolinha percorrendo o path real (`getPointAtLength`), depois que a linha se desenha. Todos os conectores do mesmo caminho (mesma cor/papel) recebem `data-packet`, inclusive os com cotovelo. Proibido `translateX`/`--d` para mover pacote.
- **Verificar:** `qa_static.py` acusa caminho parcial (um conector com `data-packet` e outro irmão da mesma cor sem) e pacote legado (`class="packet"`, `translateX`). No navegador, amostre `cx/cy` das `.packet-dot` por 3 s: cada uma deve cobrir o path inteiro (passar pelos cotovelos).

### A8. Conector tracejado aparece inteiro antes da hora
- **Aconteceu:** no deck Maestro (2026-09-29), conectores com `stroke-dasharray="6 5"` e classe `.draw` apareciam desenhados no primeiro quadro, segundos antes da vez deles.
- **Por quê:** o controller escrevia `strokeDasharray: len` (um valor só). Com tracejado já no atributo, o GSAP troca só o primeiro número: `"6 5"` vira `"702px, 5px"`. Com deslocamento 702, o traço aparece depois de um vão de 5px. Reproduzido num deck mínimo: o path sólido fica oculto, o tracejado não.
- **Regra:** o controller escreve `strokeDasharray: \`${len} ${len}\`` (dois valores). O `clearProps` devolve o tracejado original quando o desenho termina. Já implementado em `templates/controller.js`.
- **Verificar:** captura no meio da animação (E2) de slide com conector tracejado; nada tracejado antes do seu `data-seq`.

### A6. Galeria recolorida: fonte da marca pode ser mais larga que a Geist
- **Regra:** depois de `brand_gallery.py`, sirva a pasta por HTTP (`python3 -m http.server`) e meça em iframes (mesma origem) se cada `<text>` cabe no menor `<rect>` que o contém, após `document.fonts.ready`. Confirme que a fonte da marca carregou (`document.fonts.check`) antes de confiar no resultado. WiBX/Clash Display: 1 estouro em 61 modelos, e ele já existia no original (texto mono).
- **Ao extrair um modelo para o slide:** remova o `<rect>` de fundo de tela cheia do exemplo (o slide já tem fundo e brilho).

### A9. Texto saindo do nó do fluxograma (oval e caixa baixa)
- **Aconteceu:** no Fluxograma 3 do deck de cashback, o subtítulo "sem saber da campanha" vazava pela curva da oval, e num nó de 124px de altura com título em 2 linhas a tag encostava no topo e o subtítulo saía por baixo.
- **Regra:** altura do nó >= 18 (tag) + 10 + 38 × linhas do título + 26 (subtítulo) + 2 × 12 de folga. Em oval, o subtítulo fica perto da curva: no máximo ~60% da largura da parte reta + raio; encurte o texto antes de alargar a forma.
- **Verificar:** `apthtmlQA.textInShapes('.fc-svg g.pop')` → `[]` (testa os 4 cantos de cada texto contra retângulo, oval e losango).
- **Falso positivo:** `textInShapes` mede contra o ÚLTIMO `<rect>` do grupo. Em nó com tag-chip retangular ele mede contra a tag e acusa texto que está certo. Desenhe a tag antes da caixa no grupo ou filtre esses casos conscientemente (visto no V5).

### A10. Arte de mapa precisa dizer UMA mensagem do slide (Wibx × Fiserv, nov/2026)
- **Aconteceu:** no "mapa de luz" do slide de credenciais do cliente, só um país aceso e rotas dele até a Wibx. O usuário não entendeu a mensagem: o slide era sobre a grandeza e a capilaridade global do cliente, e a ponte com a Wibx parecia dinheiro dele indo para a Wibx.
- **Regra:** antes de desenhar, escreva em uma frase o que a arte afirma e confira se cada elemento visual sustenta essa frase. Ênfase visual = ênfase da mensagem (se a mensagem é "no mundo todo", o mundo todo acende por igual). Linha entre pontos sempre sugere fluxo entre eles: só use quando o fluxo for verdade e for o assunto do slide. Assunto de outro slide fica no outro slide.
- **Verificar:** descreva a captura final em uma frase sem olhar o título; se a frase não for a mensagem do slide, refaça.

### A11. Fluxogramas feitos à mão em vez do diagram-design; deck textual demais (Wibx × Casas Bahia Pay, out/2026)
- **Aconteceu:** os fluxos viraram um gerador próprio, com caixas iguais em linha em todos os slides, e as skills de design não foram lidas por inteiro. O usuário: "use melhor os fluxogramas da skill embutida" e "explore mais os recursos visuais do que o textual".
- **Regra:** antes de desenhar, leia `vendor/diagram-design/SKILL.md` + `vendor/diagram-design/references/type-<tipo>.md` de CADA modelo escolhido, olhe os exemplos `-dark` da galeria da marca e varie o tipo por slide: sankey para verba que se divide, loop com hub, swimlane para quem faz o quê, journey com curva de sentimento e telas reais como touchpoint, flowchart com losango, junção e Sim/Não rotulados (catálogo em `diagramas.md`). Leia por inteiro `vendor/frontend-design`, `vendor/taste-skill/high-end-visual-design` e `vendor/taste-skill/design-taste-frontend`, não só um trecho.
- **Visual > texto:** slide de abertura de parte = foto em tela cheia + número + título + 1 linha (se a foto for gerada, avise que é gerada). Parágrafo vira componente visual (barra de progresso, leque de envio, quiz, enquete, estrelas). No máximo 1 rótulo pequeno acima de título a cada 3 slides. Card sem texto de apoio quando o ícone e o título bastam.
- **Verificar:** conte por slide os blocos de texto com mais de 12 palavras (meta: no máximo 1) e liste o tipo de diagrama de cada slide (nenhum tipo repetido sem motivo).

### A12. Fluxo de pagamentos em rede é ilegível para leigo (Wibx × Elo, Elo Direto, out/2026)
- **Aconteceu:** 10 participantes em grade com setas em todas as direções (architecture/it-state); depois, uma versão "passo a passo" com setas numeradas e painel lateral. O usuário achou as duas confusas: "pessoas leigas precisam olhar e ficar claro... de cima pra baixo e da esquerda pra direita".
- **Regra:** fluxo de negócio para público executivo ou leigo = **trilhos de leitura**: uma linha por etapa (de cima para baixo, ex.: compra, dinheiro, recebíveis); dentro da linha, a corrente de participantes da esquerda para a direita (cartão = ícone + nome + o que faz em 3 a 5 palavras); setas simples entre cartões; frase-resumo embaixo da linha; número e tempo da etapa à esquerda. Antes × depois = mesma grade: a diferença aparece no comprimento das linhas e nos cartões "sai" (tracejado vermelho). Divisão simultânea = coluna de fichas pequenas. Animação: destaque que percorre a linha. Diagrama em rede só para público técnico.
- **Desfecho:** os trilhos ficaram "simples demais". O meio-termo aprovado foi a **arquitetura em camadas** (tipo high-level): faixa de camadas numeradas no topo (esquerda → direita), barra de governança atravessando, contêiner central com módulos (o que sai = vermelho tracejado; o novo papel = verde), setas ortogonais numeradas e coloridas por tipo, legenda; mesma grade no antes e no depois.
- **Verificar:** siga o fluxo com o dedo: só para baixo e para a direita, sem voltar.

### A13. Ecossistema em anel radial achado fraco; tipo novo do diagram-design (BoostZone Esportes, out/2026)
- **Aconteceu:** "Toda a indústria do esporte num só app" saiu como hub radial (app no centro, 6 caixas em volta, setas duplas). O usuário: "preciso de um gráfico bem melhor... busque a atualização dessa skill". No V5, a cópia instalada do diagram-design estava em 2.6.33 e o repositório em 2.6.110, com tipos novos (axonometric plan, exploded, service blueprint, architecture delta).
- **Regra:** no início de cada deck, compare o commit de `vendor/SOURCES.md` com o HEAD do repositório do diagram-design; se houver tipo novo que o vendor ainda não tem, atualize o vendor (passos no próprio `vendor/SOURCES.md`) e leia o `type-*.md` dele antes de escolher. Ecossistema, indústria ou "tudo num lugar só" = **planta axonométrica** (cidade ou campus: o produto como prédio focal no cruzamento, os atores como prédios, as modalidades como marcas no chão, o público como pessoas pequenas nas ruas, faixas das ruas com pacotes). Geometria: projeção 2:1, prismas, ordenação topológica de profundidade, tags no telhado.
- **Verificar:** tags sem sobreposição (`textInShapes` + olhar), nada fora da placa de base, pessoas fora das pegadas dos prédios e dos campos.

### A14. Ondas de propagação: mostrar a multiplicação e o ganho de quem indicou (BoostZone Esportes, out/2026)
- **Aconteceu:** o diagrama de ondas só nomeava as ondas. O usuário pediu a ordem dos círculos (do mais próximo ao mais distante), pessoas espalhadas em cada anel, cada vez mais, e o torcedor que enviou ganhando moedas a cada onda.
- **Regra:** em diagrama de propagação, desenhe a quantidade (ícones de pessoa espalhados por anel, contagem crescente, total no fim) e a recompensa de quem iniciou (pilha de "+N moeda" que cresce a cada onda), em sequência temporal com `data-step` maior (0,6) para a progressão ser vista. A E21 continua valendo: `data-step` de 0,6 s só com menos de 6 passos.
- **Verificar:** captura no meio da animação (E2): cada onda tem mais pessoas que a anterior e a pilha de moedas cresce junto.

### A15. Mecânica de produto em fluxograma achada fraca; service blueprint aprovado (BoostZone Esportes, out/2026)
- **Aconteceu:** a mecânica de indicação em fluxograma (caixas, losango, setas) foi trocada, a pedido do usuário, por "um diagrama melhor da skill atualizada". O service blueprint (etapas em colunas; usuário e app acima da linha de visibilidade; bastidor e suporte abaixo; 1 célula focal) explicou a proposta de valor (o que a marca não vê) sem setas.
- **Regra:** mecânica de produto com "o que o usuário vê × o que roda por trás" = service blueprint (tipo `service-blueprint` do diagram-design; se o vendor não o tiver, ver A13). Logo em pixel numa planta isométrica: a projeção entorta a grade e o logo some; use a face frontal reta, extrudada.
- **Detalhe técnico:** em SVG, o CSS de classe (ex.: `.nome { font-size: 14px }`) vence o atributo `font-size`. Para tamanho por célula use `style="font-size:..px"`. Confirme com `textInShapes`.

---

## B. Layout e tipografia (palco 1920×1080)

### B1. Número desalinhado em card estreito
- **Regra:** cards com largura < 360px no bento: conteúdo centralizado (`align-items/justify-content: center; text-align: center`). Número principal nunca ocupa > 80% da largura do card.

### B2. Número estourando o card (ex.: "4.000" a 232px)
- **Regra:** dimensione números display pela largura: `font-size ≤ (largura_card − 2·padding) / (nº de caracteres × 0,62)` para Clash Display. `qa_browser.js` acusa filho maior que o pai (overflow horizontal).

### B3. Título quebrando em 4 a 5 linhas / encostando no conteúdo
- **Regra:** título de slide com no máximo 2 linhas (3 só em coluna estreita, 700px ou menos). Se passar, reduza a fonte do título daquele slide ou use `white-space: nowrap` com fonte menor. Nunca deixe o título empurrar ou tocar o bloco de baixo.
- **Verificar:** `apthtmlQA.run()` lista headings com mais de N linhas e blocos absolutos que se sobrepõem.

### B4. Blocos absolutos se sobrepondo (números x botões no CTA)
- **Regra:** todo filho direto posicionado no slide tem caixa própria; nenhum par pode se interceptar (exceto fundo/decoração com `pointer-events: none`). `qa_browser.js` checa.

### B5. Colisão de nome de classe (`.num` do rodapé = `.num` dos números grandes; `.track` do confronto = `.track` do compliance)
- **Aconteceu 2x:** a segunda vez, a trilha do slide de confronto herdou `position:absolute; top:356px` do `.track` do compliance e os blocos caíram para fora do painel.
- **Regra:** todo componente novo usa prefixo próprio (`.duel-track`, `.duel-axis`). Nunca crie classe genérica curta (`track`, `axis`, `num`, `k`, `v`, `l`, `row`) sem prefixo.
- **Verificar:** `qa_static.py` acusa `[B5]` quando a mesma classe simples é definida como regra solta em 2+ lugares (ignora @media, SVG de logo e o framework do palco).

### B6. Espaço morto em slide (pilares pequenos, vão entre blocos)
- **Regra:** se sobrar > 180px vertical vazio entre o último bloco e o rodapé, aumente escala do conteúdo (statement, texto de apoio) ou redistribua. Texto de apoio mínimo 18px no palco.

### B7. Painel passando do rodapé (content-box)
- **Aconteceu:** no deck Maestro, painéis com `height: 100%` dentro do corpo do slide terminavam 68px abaixo do previsto, por cima do rodapé.
- **Por quê:** sem `box-sizing: border-box`, `height: 100%` soma o padding (34px em cima e embaixo). O B4 não pega: o painel não é filho direto do slide.
- **Regra:** `*, *::before, *::after { box-sizing: border-box; }` no `templates/stage.css` (já está).
- **Verificar:** `qa_browser.js` checa B8 (qualquer bloco passando do topo do rodapé) e B9 (conteúdo maior que a caixa na vertical, com 12px de folga para descendente de letra).

### B8. O QA automático passou e o slide estava quebrado
- **Aconteceu:** `qa_static.py` e `apthtmlQA.run()` deram OK com painel sobre o rodapé, árvore em fonte mono e rótulo cruzado por linha. Só a revisão das capturas achou.
- **Regra:** revisar TODAS as capturas do fim (e as do meio nos slides com diagrama) antes de entregar, mesmo com QA verde. Cada erro achado no olho vira checagem no QA quando for mecânico (B8, B9 e D4 nasceram assim).

### B9. Texto de card pequeno demais no palco (Boletoback, dez/2026)
- **Aconteceu:** o usuário reclamou duas vezes: pergunta de card de Q&A a 19px cinza e lista de próximos passos a 21px. No palco 1920×1080 projetado, ou numa tela de notebook, isso some.
- **Regra:** em card de leitura, pergunta ou título interno ≥ 34px (display), texto corrido ≥ 24px, lista numerada ≥ 26px. Só metadado (tag, rodapé, legenda) fica abaixo de 20px. O piso de 18px da B6 vale para texto de apoio, não para o conteúdo do card. Se sobra espaço no card, aumente a fonte antes de aceitar o vazio.
- **Verificar:** no QA, liste `getComputedStyle(el).fontSize` de `p, li` dentro de cards; texto de conteúdo < 24px vira achado (conferência manual: o `qa_browser.js` ainda não faz isso).

### B10. Slide de credenciais: leitura num olhar vence completude (Wibx × Fiserv, nov/2026)
- **Aconteceu:** o slide de credenciais do cliente foi rejeitado 2 vezes por "muita informação, tudo pequeno": 4 números + 8 frentes em lista + glifos por número + 4 selos.
- **Regra:** slide de credencial tem 1 número herói (~340px), no máximo 3 fatos (número ~116px + rótulo de 1 linha ~40px) e uma faixa de prova (selos; ver D10). Listas de detalhe saem do slide (vão para a fala ou um anexo). Glifo por número só se ele for a mensagem.
- **Verificar:** menor texto do slide ≥ 40px fora do rodapé e da faixa de selos; conte os elementos de leitura (≤ 5 + faixa de prova).

---

## C. Imagens e animação de objetos

### C1. Imagem animada "saindo" do próprio círculo/brilho
- **Aconteceu:** só a `<img>` da moeda flutuava; o brilho (pseudo-elemento do pai) ficava parado.
- **Regra:** objeto + seu brilho/sombra/anel ficam num wrapper único; a translação (float) anima o wrapper; rotação/escala anima só o objeto dentro, em torno do próprio centro. Nunca anime um elemento separado de sua moldura.
- **Verificar:** centro do objeto == centro da moldura em 2 frames diferentes (JS `getBoundingClientRect`).

### C2. JPG com fundo preto quadrado sobre fundo com brilho
- **Regra:** objeto recortável (moeda, produto, mascote) vira asset com alfa no build: detectar borda (limiar de luminância), máscara com supersampling, exportar WebP com alfa (`alpha_circle_webp()` em `templates/build.py`, chamada pelo `parts.py`). Nada de `clip-path` chutado.

### C3. Slide animado aparece COMPLETO ao entrar (spoiler do final)
- **Aconteceu:** ao passar do slide 5 para o 6 (confronto), o slide aparecia já no quadro final (blocos, contadores, frase) e só depois "começava". E a frase-resumo surgia no meio da simulação.
- **Por quê:** (1) o "zerar tudo" estava dentro da timeline, que tem `delay`; durante o atraso aparece o HTML estático, que é o quadro final (bom para PDF/sem JS, ruim na entrada). (2) A frase tinha `data-r`: o reveal padrão do deck a mostrava, sobrescrevendo o estado escondido do hook (dois donos).
- **Regra:** todo hook aplica o estado inicial de forma SÍNCRONA ao entrar (`reset()` chamado antes de criar a timeline) e de novo a cada repetição. Elemento animado pelo hook não leva `data-r` (um só dono). O HTML continua com o quadro final para impressão/reduced-motion.
- **Verificar:** entrar no slide pela seta a partir do anterior e medir no 1º quadro (`requestAnimationFrame`) e a 0,6 s: tudo vazio. `qa_static.py` acusa `[C3]` quando um elemento que o hook anima também tem `data-r`.

### C4. Grade de fotos de equipe: "todo mundo com o mesmo enquadramento" (Wibx Leadership, 13/10/2026)
- **Aconteceu:** recortes feitos no olho deixaram rostos de tamanhos e alturas diferentes; o usuário exigiu enquadramento idêntico.
- **Regra:** detecte o rosto (OpenCV Haar, `opencv-python-headless<5`; a 5.x tirou o `CascadeClassifier`) e recorte todos com a MESMA razão rosto/largura e o MESMO centro do rosto em altura. Foto de origem já recortada rente à cabeça: complete a borda com o próprio fundo (borda repetida + desfoque forte) e deixe o rosto sair até 8% do centro na horizontal antes de inventar fundo. Peso do arquivo: retratos a 480px em WebP (E22).
- **Falta de fundo grande (>15%):** outpaint por gerador de imagem, só com autorização do usuário e avisando que a foto é gerada. Na foto expandida aparecem rostos novos ao fundo: ache a foto original dentro dela com `matchTemplate` em várias escalas (1 a 6x) e use o rosto detectado no original. Rosto rente ao topo após a 1ª expansão: expanda de novo o resultado.
- **Verificar:** folha de contato com uma linha guia na altura dos olhos; foto ampliada mais de 3x (rosto pequeno na origem) = avisar e pedir foto melhor.

### C5. Ícones da marca animados: o que o usuário aprovou e o que rejeitou (deck de cashback, cliente B, out/2026)
- **Aprovado:** pupila do olho anda e dilata (o anel da íris fica parado); sapo olha para os lados, para cima e pisca (piscada dupla); globo gira (grade recriada por cima, mesma posição e espessura) e balança; cadeira inteira balança para trás apoiada no pé de trás; setas em disco giram e PARAM apontando para o objeto principal; carimbo "PAGO" bate na entrada; holofote passa.
- **Rejeitado:** pulo da cadeira; cadeira dobrando redesenhada de perfil e em 3D ("tem que ser a cadeira do ângulo original"); anéis pulsando ("hipnose"); seta em moldura girando 90° no lugar da cadeira; moeda chapada girando em `rotateY` ("está 2D"; ver E11 e H10).
- **Regra:** anime só o que o vetor já separa; nunca redesenhe o ícone. "Não pode afetar o ícone" = a silhueta original inteira se move e a moldura fica parada. Ofereça um cardápio de movimentos, aplique um por vez e retire logo o que não agradar. Meça o curso do movimento (ex.: pupila dentro do furo) para não encostar no contorno.
- **Verificar:** captura no meio da animação (E2) e o ícone parado idêntico ao original (sobreponha os dois).

---

### C6. Wireframe de qualquer objeto na cor da marca (objetos Wibx, dez/2026)
- **Origem:** a moeda wireframe verde dos decks comerciais (divisor de capítulo de 10 decks) é imagem renderizada: não troca de cor nem gira, então só serve em deck Wibx.
- **Regra:** wireframe é traço de desenhista, não malha inteira: contorno, dobras acima de ~25° e silhueta, com as linhas de trás escondidas. `scripts/wireframe.py` faz isso só com stdlib (mesma ideia do linework, MIT): entra forma pronta (`coin`, `globe`, `phone`, `card`) ou modelo OBJ, STL ou GLB, e sai SVG com traço em `currentColor` e preenchimento `--wf-fill`, mais um JSON para `templates/wibx-objects/wireframe.js` girar no slide ativo.
- **Ajuste:** `--angle` menor mostra mais dobras; `--wire` mostra toda aresta de polígono (grade de globo, aros da moeda). STL de CAD costuma vir com Z para cima: `--z-up`.
- **Peso (teste com modelos reais, dez/2026):** abacate e lanterna CC0 da Khronos (GLB), pato (GLB), bule de Utah (OBJ) e 3DBenchy (STL binário que começa com "solid") leram certo. O SVG pesa cerca de 60 a 75 KB por mil faces: abacate 682 faces = 34 KB, lanterna 5.320 = 397 KB, Benchy 222 mil = 4 MB (o script avisa acima de 20 mil). Alvo no deck: < 2.000 faces e SVG < 150 KB.
- **Modelo pesado:** primeiro procure um low-poly. Senão, `--simplify 150` junta vértices numa grade: a lanterna caiu de 5.320 para 880 faces (84 KB) sem diferença visível. Em peça cheia de detalhe fino (Benchy, texto em relevo), a grade cria dobras falsas e o traço vira ruído: troque de modelo em vez de baixar a grade.
- **Modelo de terceiro:** só CC0 ou licença registrada ao lado do arquivo, como o vendor. Logo ou produto de cliente vira wireframe só com o material do cliente.
- **Verificar:** abrir o SVG em duas cores de marca (nada de HEX no traço), checar que nenhuma linha atravessa o sólido e que o objeto aparece visto de cima (`--pitch` positivo). No navegador: gira com o slide ativo, para ao sair e fica parado com reduced-motion.

## D. Marca

### D1. Cores fora da paleta (tons "clareados" para contraste)
- **Regra:** só HEX do Manual da Marca (`../wibx-brand/references/manual.md`: primárias, estendidas, complementares) e `rgba()` delas. Se faltar contraste, use a variação (L)/(D) oficial, nunca invente tom. `qa_static.py` acusa HEX fora da paleta.

### D2. Travessões (em dash e en dash)
- **Regra:** zero `—` e `–` no texto visível (regra do usuário + taste skill). Números com hífen: `100-300`. `qa_static.py` acusa.

### D3. Divergências do material do cliente
- **Regra:** quando o arquivo oficial diverge do manual (ex.: SVG `#00ff70` x manual `#22ff7b`) ou o conteúdo é inconsistente (ex.: "D+30" x "30 minutos"), aplique o manual e **pergunte** no fim da entrega. Nunca corrija conteúdo factual em silêncio.

### D4. Texto fora da família do manual (pre, code, kbd)
- **Aconteceu:** no deck Maestro, uma árvore de pastas em `<pre>` e identificadores em `<code>` saíram em monospace do navegador. O manual tem família única (Clash Display).
- **Regra:** o `templates/deck.src.html` fixa `pre, code, kbd, samp` em Clash Display. Alinhamento em colunas se faz com grid, não com espaços dentro de `<pre>`.
- **Verificar:** `qa_browser.js` checa D4: todo elemento com texto próprio precisa ter Clash Display no `font-family` computado.

### D5. Comparativo com concorrente: usuário rejeitou barras, quer confronto visual
- **Aconteceu:** primeira versão do Nossa rede × Ethereum foi um gráfico de barras agrupadas; o usuário não gostou: queria "de um lado a Ethereum, do outro a Nossa rede", com logos, e uma forma visual de explicar a eficiência.
- **Regra:** para "nós × concorrente", use o padrão **Confronto** (`templates/duel-slide.html` + `duel.css` + `duel-hook.js`): dois painéis lado a lado com logo de cada um, o mesmo recorte de tempo simulado, os eventos surgindo no instante real (blocos, lotes, pedidos) e contadores ao vivo, e uma frase-resumo com o multiplicador. Barras só como apoio, nunca como peça principal. Logo do concorrente: Simple Icons monocromático (a cor oficial dele fica fora da paleta).
- **Honestidade:** média real × capacidade declarada deve estar escrito na nota de rodapé do slide, junto com a velocidade da simulação.

### D6. Arte do cliente com fundo chapado cria "emenda" de cor no slide
- **Aconteceu:** o padrão de círculos da marca veio com fundo `#c0f533`; o slide usa `#ccf234`. Aparecia uma linha vertical separando os dois limes.
- **Regra:** padrão/textura/grafismo recortado da arte do cliente entra SEM fundo: converter o fundo em alfa (alfa = escuridão do pixel em relação à cor de fundo) e deixar o slide pintar a cor oficial. Vale para qualquer PNG/JPG com fundo sólido que encosta em outra área de cor.
- **Verificar:** ler o pixel do canto do asset no navegador (canvas `getImageData`): alfa 0.

### D7. Comparativo com concorrente (ex.: Nossa rede × Ethereum)
- **Aconteceu:** o pedido era mostrar a Ethereum como "infinitamente" menor; o deck original ainda dizia "13 s" por bloco (desde 2022 são 12 s).
- **Regra:** pesquise os números atuais do concorrente com fonte e data (WebSearch/WebFetch em fonte primária: Etherscan, Chainspect, docs oficiais) antes de desenhar. Compare média real com média real e deixe claro quando é teto/recorde. Nunca use "infinitamente"; mostre o multiplicador calculado e onde a vantagem é esmagadora (ex.: finalidade 12m48s × 7 s ≈ 110x). Avise o usuário quando a premissa dele estiver exagerada, antes de montar.
- **Visual:** métricas com unidades diferentes = uma linha por métrica, cada uma com escala própria começando em zero; indique "maior é melhor"/"menor é melhor"; linha de fontes no slide. Para a peça principal do comparativo, ver D5.

### D8. Cor da marca escrita como literal (Wibx Creative, dez/2026)
- **Aconteceu:** o deck V4 do Wibx Creative usa `var(--green)` 203 vezes, mas também 35 `#22ff7b` e 111 `rgba(34,255,123,...)` fixos, e os canvases não leem variável nenhuma. Levar uma peça dele para outra marca exige busca e troca em massa.
- **Regra:** transparência da cor de destaque por `color-mix(in srgb, var(--accent) 30%, transparent)`; canvas lê as cores do slide com `getComputedStyle(slide).getPropertyValue('--accent')` no início do hook.
- **Verificar:** `grep -c 'rgba(34,255,123' deck.html` dá 0 nos componentes novos.

### D9. Fonte escolhida pelo usuário sem acento e com licença só pessoal (Music Máquina, out/2026)
- **Aconteceu:** duas fontes de demonstração (Mortend e Archimoto) chegaram sem nenhum acento ("MÁQUINA" virou "M QUINA") e a segunda sem quase toda a pontuação. As duas eram "personal use only". Só deu para ver depois de baixar e montar o logo.
- **Regra:** antes de propor ou aceitar uma fonte, rode `scripts/check_glyphs.py fonte.ttf --extra "texto do deck"` (lê a tabela cmap de TTF, OTF e WOFF só com a stdlib; WOFF2 não é suportado: use a TTF/OTF da família) e leia o Readme e a licença. Faltou acento: avise na hora, diga onde comprar a família completa (com o preço listado), peça para testar o texto real na prévia da loja e siga só para uso interno. No logo, desenhe o acento à parte ou ofereça o logo sem acento. Texto corrido acentuado vai numa fonte completa até a licença chegar.
- **Verificar:** a saída "serve para português" para cada fonte usada em texto; "NÃO serve" = parar e avisar.

### D10. Selos e logos de terceiros num slide escuro: faixa monocromática, nunca caixas misturadas (Wibx × Fiserv, nov/2026)
- **Aconteceu:** os 4 selos de premiação do slide ficaram cada um num estilo (caixa branca, disco colorido, branco chapado), recortados de print e saindo da caixa. O usuário achou "muito feio".
- **Regra:** baixe os arquivos oficiais (site da empresa premiada, versão arquivada no web.archive.org, CDN, SVG quando houver) e passe todos para branco monocromático sobre transparente (como o logo do concorrente na D5). Faixa única alinhada à grade do slide, divisórias finas, sem caixas; altura fixa por logo e equilíbrio ótico (logo largo menor, logo alto maior).
- **Verificar:** meça no navegador se cada logo cabe na célula (`getBoundingClientRect`) e olhe a faixa com zoom: nenhum selo deve "gritar" mais que os outros.

### D11. Logos inline da mesma marca com classes repetidas (`.cls-1`, `.cls-2`) (Elo Direto, out/2026)
- **Aconteceu:** as versões clara e escura do logo Wibx no mesmo HTML: o `<style>` da escura pintou o texto da clara de verde (o usuário queria "símbolo verde, escrito branco").
- **Regra:** ao embutir mais de um SVG exportado do Illustrator, prefixe as classes por arquivo (`cls-` → `<variante>-cls-`). O `scripts/extract_svg.py` prefixa só os ids, não as classes: o prefixo de classe é à mão.
- **Verificar:** no navegador, a cor computada (`getComputedStyle`) do texto de cada versão do logo.

### D12. Identidade híbrida (cliente × parceiro) (Elo Direto, out/2026)
- **Aconteceu:** o primeiro fundo usado foi o da marca do parceiro; o usuário quis o fundo na identidade de quem apresenta (Wibx preto + brilho verde), com o colorido do parceiro misturado.
- **Regra:** em co-branding, pergunte qual marca é a base antes do `:root`. Padrão: fundo e logo na marca de quem apresenta; marca do parceiro em destaques, gráficos e na assinatura (parceiro à direita do traço). Os três modos de co-branding estão em `receitas-comerciais.md` (seção "Co-branding").

### D13. Capa de capítulo com ícones de outra marca (Bora × MRV, out/2026)
- **Aconteceu:** nas capas pôster ficaram as setas circulares e as molduras olho/seta/sapo do kit Wibx. O usuário: remover o que não é da identidade da marca do deck e deixar só a moeda 3D à direita.
- **Regra:** ao reaproveitar a capa pôster (divisor C3 de `receitas-comerciais.md`) em outra marca, troque TODOS os ícones pelos da marca do deck, ou tire. O número do capítulo pode abrir o título num selo com contorno. A moeda 3D da Wibx (endosso) pode ficar.
- **Verificar:** passe os olhos em cada capa listando os ícones: todos da marca do deck.

---

## E. Processo e verificação

### E1. Revisar o arquivo errado
- **Aconteceu:** o navegador ficou no `deck.src.html` (com `%%PLACEHOLDERS%%`) em vez do HTML gerado.
- **Regra:** após todo build, abra o HTML **final** (`deck.html`); antes do screenshot, garanta viewport 1920x1080.

### E2. Só olhar o frame final da animação
- **Regra:** para cada slide animado, 2 capturas: no meio (≈1,2 s) e no fim (≈4 s). Erros de coreografia (A2, C1) só aparecem no meio.

### E3. Build nunca reescreve o fonte
- **Regra:** `deck.src.html` e `parts.py` só com Edit/Write. Scripts leem o fonte e geram o HTML final; nunca reescrevem o fonte.

### E4. Numeração manual de páginas quebra ao inserir slides
- **Regra:** o build numera `<span class="pg">` com o índice real do slide (`templates/build.py`); capa sem rodapé não desloca a conta.

### E5. Contador preso em "0" com reduced-motion
- **Aconteceu:** no porte, com `prefers-reduced-motion`, os `[data-count]` do bento ficaram em "0": só o GSAP preenchia o número.
- **Regra:** o texto do `[data-count]` no fonte já é o valor final ("4.000"); o controller anima de 0 só quando há GSAP e, sem ele, escreve o valor final. Print e PDF mostram o número real.
- **Verificar:** screenshot com `--force-prefers-reduced-motion`.

### E6. Screenshot headless no meio da animação
- **Aconteceu:** `--screenshot` do Chrome headless capturou os `[data-r]` ainda transparentes; o tempo virtual não avança a timeline do GSAP.
- **Regra:** quadro final: `--force-prefers-reduced-motion`. Quadro do meio (E2): navegador real (Claude in Chrome) ou `--virtual-time-budget` curto, conferindo à mão.

### E9. QA de navegador sem Claude in Chrome
- **Aconteceu:** no deck Maestro a extensão não estava conectada. `--screenshot` do Chrome headless não roda o `qa_browser.js` nem avança o GSAP (E6).
- **Regra:** `scripts/qa_headless.mjs` roda o mesmo `qa_browser.js` num Chromium local (Chrome, Chromium, Brave ou Edge, ou `CHROME_PATH`) via puppeteer-core, e tira as capturas do meio e do fim em tempo real. Instale o puppeteer-core numa pasta temporária, nunca na skill: `cd "$(mktemp -d)" && npm i puppeteer-core`.
- **Verificar:** sai com código 1 se houver problema, fonte do manual não carregada ou erro de console (favicon ignorado).

### E7. Viewport de celular em headless
- **Aconteceu:** `--window-size=390,...` parecia cortar o palco; o headless impõe largura mínima de 500px e o screenshot recorta em 390.
- **Regra:** teste de celular em headless com largura ≥ 500, ou em navegador real. O palco escala por `min(innerWidth/1920, innerHeight/1080)`.

### E8. Telas de sistema dentro do celular usam a fonte do celular
- **Regra (usuário):** push notification, tela de bloqueio, SMS/WhatsApp, e-mail, barra de status e telas internas de app de terceiros (app do parceiro) NÃO usam a fonte da marca do deck. Usar `--sys: -apple-system, BlinkMacSystemFont, 'SF Pro Text', <Roboto embutida>, sans-serif` (iPhone = SF Pro; Android = Roboto). Landing page da marca continua com a fonte da marca.
- Mock de tela de sistema leva `data-qa-ignore` (o D4 do `qa_browser.js` não o checa).

### E10. Padrão em `background-image` SVG sai ampliado no PDF
- **Aconteceu:** anéis concêntricos como data-URI de fundo saíram em escala 2x no PDF (Quartz), e a cadeira por cima sumiu.
- **Regra:** textura vetorial repetida vai como `<svg>` inline com `<pattern patternUnits="userSpaceOnUse">`, nunca como `background-image` SVG. Silhueta escura sobre fundo escuro só lê se a textura cobre o fundo inteiro (anéis que passam do meio do bloco).

### E11. Objeto 3D (moeda girando) a partir de vídeo do cliente
- **Aconteceu:** usuário rejeitou o giro 2D (rotateY numa imagem chapada) e mandou uma gravação da moeda 3D girando sobre fundo preto.
- **Regra:** extrair quadros (`ffmpeg`), tirar quadros repetidos (gravação de tela a 120 fps tem ~4 cópias por quadro), achar o período de uma volta pela distância de cada quadro a um quadro de referência, recortar a caixa comum, fundo preto vira alfa (alfa = canal máximo, cor = rgb/alfa) e salvar WebP animado (100 quadros, 400px, q60 ≈ 2,4 MB). No build, embutir os BYTES do arquivo com `raw_data_uri` do `templates/build.py` no `parts.py` (nunca reprocessar com PIL: achata a animação). Se o vídeo vier de pasta temporária do macOS (`/var/folders/.../TemporaryItems`), o sistema bloqueia a leitura: pedir para salvar na Mesa ou em Downloads. Não usar boleto branco "de banco" num deck escuro: boleto em estilo da marca (grafite, contorno e código de barras em Wibx Green, carimbo).

### E12. Captura do painel do navegador atrasada / animação congelada
- **Aconteceu:** screenshots do browser pane mostravam o quadro de outro slide ou o 1º quadro da animação (rAF lento no painel).
- **Regra:** para QA visual do deck inteiro, renderizar com Chrome headless no quadro final: `"Google Chrome" --headless=new --force-prefers-reduced-motion --window-size=1920,1080 --virtual-time-budget=4000 --screenshot=sNN.png "file://...html#NN"` e montar folha de contato com PIL (3x3).

### E13. Véu de cor sobre todos os slides no headless/PDF (Melhor Dia 2K27, 05/10/2026)
- **Aconteceu:** folha de contato do Chrome headless saiu com um véu laranja sobre todos os slides e a capa vazia.
- **Por quê:** `stage.css` tinha `transition-duration: 0.2s` em `*` no reduced-motion. Sem `transition-property` declarado, vale `all`: a troca de `opacity/visibility` do slide virava fade, e o `--virtual-time-budget` capturava o meio do fade.
- **Regra:** no reduced-motion, `transition: none !important` (template corrigido). Vale para o export de PDF, que também liga reduced-motion.
- **Verificar:** primeira folha de contato headless com as mesmas cores do navegador.

### E14. Painel do navegador servindo build antigo
- **Regra:** depois de cada build, navegar com `?v=N` novo na URL; `navigate` para a mesma URL pode reaproveitar o cache e o QA mede o HTML velho.

### E15. Hook de guarda bloqueia edição por shell
- **Regra:** arquivos-fonte só com Edit/Write. Scripts Python podem LER e gerar o HTML final (build), nunca reescrever o fonte.

### E16. Tradutor automático do navegador reescreve o deck
- **Aconteceu:** no navegador do usuário, "Nome do Produto" virou "Boleto de devolução", "Landing" virou "Aterrissagem", "Carteira" virou "Portfólio/Coleção"; os textos ficaram mais longos e quebraram o stepper e as tabelas.
- **Regra:** todo deck sai com `<html lang="pt-BR" translate="no" class="notranslate">` + `<meta name="google" content="notranslate">`. Componentes com rótulos curtos em grade usam `minmax(0, 1fr)` e texto que quebra linha (nunca `nowrap`), para aguentar texto maior sem empurrar a grade.
- **Verificar:** trocar os rótulos por versões longas via JS no navegador e medir sobreposição (0).

### E17. PDF com retângulo escuro ou bloco sólido no Preview do Mac
- **Aconteceu:** o PDF do Chrome (`--print-to-pdf`) abria certo no poppler, mas no Preview do Mac os slides com celular ganhavam um retângulo escuro em volta do aparelho.
- **Por quê:** `backdrop-filter`, `box-shadow` com blur e `filter: drop-shadow` viram grupos de transparência que o Quartz compõe errado.
- **Regra:** no `@media print`, desligar `backdrop-filter`, `filter` de sombra e `box-shadow` com blur (trocar por cor sólida da paleta); `@page { size: 1920px 1080px; margin: 0 }` e `print-color-adjust: exact`. Exportar com `--force-prefers-reduced-motion --virtual-time-budget=15000` e caminho ABSOLUTO em `--print-to-pdf=` (relativo falha em silêncio).
- **Verificar:** renderizar cada página com o motor do Mac (`pdfseparate` + `sips -s format png`) e olhar a folha de contato; ler o pixel do fundo ao lado dos aparelhos.
- **Título com gradiente (Wibx Leadership, 13/10/2026):** `background-clip: text` com `linear-gradient` saiu como um bloco verde sólido cobrindo metade do texto no Preview (Quartz); no Chrome e no poppler estava certo. No `@media print`, todo texto com `background-clip: text` volta para cor sólida da paleta (`background: none; color: <primária>`). Confira na folha de contato do `scripts/export_pdf.sh` (motor do Preview), não só no screenshot do Chrome. Reproduzido de novo em dez/2026: o "Obrigado." de 200px dos decks do Wibx Creative vira bloco verde no Quartz (`sips`) e sai certo no poppler; o título de 104px do report saiu certo nos dois. Depende do caso, então a regra vale para todo texto com degradê. `qa_static.py` acusa E17 quando o seletor com `background-clip: text` não aparece num `@media print`.

### E18. Trocar a fonte de um deck pronto (larguras diferentes)
- **Aconteceu:** usuário trocou Bebas Neue/Roboto por LTC Octic Gothic (títulos, ~1,9x mais larga) e Menlo (texto, mono, ~1,3x mais larga) com o deck já diagramado.
- **Regra:** medir a razão de largura com PIL (`getlength` do mesmo texto nas duas fontes) e compensar com `size-adjust` no `@font-face` (Octic 60%, Menlo 80%), sem mexer em cada `font-size`. Depois reduzir `line-height` dos títulos na mesma proporção (o line-height não acompanha o size-adjust; ficou 0.74 nos `.d-*`, 0.88 nos títulos com faixa de destaque).
- **Fonte com métricas verticais exageradas** (Octic tinha ascent 1536/1000): normalizar hhea/typo/win com fontTools para o bbox real dos acentos antes de embutir, senão a centralização vertical de botões/pílulas sai torta.
- **Peso faltando:** se o usuário manda só o Regular, buscar o Bold no sistema (`/System/Library/Fonts/*.ttc`) para os pesos 700/800 em vez de negrito sintético.
- **Verificar:** `apthtmlQA.run()` (estouros e linhas de título) + folha de contato; títulos que quebram em palavra solta: alargar a caixa ou reduzir só aquele título.
- **Desfecho:** o usuário voltou os títulos para Bebas Neue e manteve só a Menlo no texto. Ao reverter uma fonte de título, desfazer junto os ajustes feitos por causa dela (entrelinha, tamanhos por slide), mas manter os que serviram ao texto.
- **Usuário pediu letras maiores** depois do size-adjust 60%: subiu para Octic 70% / Menlo 88% e ajustou largura das colunas slide a slide (o size-adjust não muda ao vivo pela API FontFace; testar via rebuild).

### E19. Captura de quadro final vazia em slide com laço ou CSS atrasado (Wibx Creative, dez/2026)
- **Aconteceu:** ao capturar os decks do Wibx Creative, slides com hook em laço (duelo, contador em canvas) e com CSS animado por atraso (`calc(4.45s + var(--i) * .4s)`) saíram zerados ou pela metade: duelo em `00:00`, contador `+0,0`, painel inferior ainda invisível (V4 9, 36, 41; PV2 4). O slide parecia ter espaço morto que não existe.
- **Por quê:** `tl.progress(1)` só termina as timelines do controller; animação CSS e laço de `requestAnimationFrame` correm por fora.
- **Regra:** todo hook em laço e todo bloco com CSS atrasado tem pose final: o canvas desenha um instante fixo quando o slide não está ativo ou com movimento reduzido; o CSS fica dentro de `@media (prefers-reduced-motion: no-preference)` com o HTML parado já no estado final; a duração total vai em `--anim-total` no `<section>`.
- **Verificar:** capturar com `--force-prefers-reduced-motion` e, de novo, depois de `--anim-total` + 1 s; as duas capturas mostram o mesmo conteúdo.

### E20. HTML salvo do navegador tratado como fonte (Wibx Creative, dez/2026)
- **Aconteceu:** cinco decks do Wibx Creative começam com `<!-- saved from url=... -->`, carregam 17 blocos `<style id="stndz-cookie-banners-N">` de uma extensão (cerca de 1,2 MB) e estilos inline do GSAP gravados no DOM. Editar esse arquivo deriva do fonte real.
- **Regra:** a fonte é o `deck.src.html` + `build.py` (E3). Arquivo salvo do navegador serve só como referência visual; para retomar um deck assim, reconstruir o fonte.
- **Verificar:** `qa_static.py` reprova `saved from url`, `stndz-` e `style="...transform: translate(` gravado pelo GSAP no HTML entregue.

### E21. Revelação longa sem passo manual (Wibx Creative, dez/2026)
- **Aconteceu:** FSV2 13, 20 e 24 usam `data-step="2"` com 11 a 12 passos: 22 a 24 s até o quadro completo, sem tecla para adiantar.
- **Regra:** `data-step` acima de 0,6 s só com menos de 6 passos. Se a intenção é narrar passo a passo, dividir em slides (o mesmo quadro, só o miolo muda; ver `receitas-comerciais.md`).
- **Verificar:** `data-step` × maior `data-seq` do slide fica abaixo de 8 s.

### E22. Peso do arquivo por imagem repetida ou crua (Wibx Creative, dez/2026)
- **Aconteceu:** a versão LinkedIn do Leadership pesa 18,8 MB contra 1,1 MB da outra versão com o mesmo conteúdo (retratos em base64 cru); no BoostZone, 13,7% do arquivo é a mesma tela repetida (uma aparece 6 vezes).
- **Regra:** retratos a 480px em WebP; imagem usada em mais de um slide entra uma vez como parte do build (classe CSS ou `%%PARTE%%`), não como data URI repetido.
- **Verificar:** somar os data URIs por hash; nenhum hash aparece duas vezes.

### E23. Botão que não faz nada (Wibx Creative, dez/2026)
- **Aconteceu:** no Elo Direto, o slide 2 promete "clique nos nós" e o slide 7 tem `role="button"` e estilo `.sel`, mas nenhum manipulador liga o clique dos nós. Na reunião, o apresentador clica e nada acontece.
- **Regra:** `role="button"` só com manipulador de clique e de teclado (Enter, Espaço) ligado; texto que promete interação só com a interação pronta.
- **Verificar:** `qa_static.py` acusa E23 quando há `role="button"` e o deck não tem manipulador nenhum. Limite: com outro clique ligado no deck, passa; testar o clique no navegador.

### E24. Slide com `data-hook` sem o hook no deck, ou com o hook depois do controller (dez/2026)
- **Aconteceu:** o deck pede `data-hook="tour"` (ou `viz`, `duel`) e o JS do componente não foi incluído. O slide entra sem animação e sem erro visível.
- **Regra:** cada `data-hook` usado tem `window.deckHooks.<nome>` no arquivo final (`%%MOTION_JS%%`, `%%VIZ_JS%%`, `duel-hook.js` ou hook próprio).
- **Verificar:** `qa_static.py` acusa E24 (aceita hook definido por atribuição e por objeto literal).
- **Ordem (Elo Direto, out/2026):** o controller lê `window.deckHooks` ao ativar cada slide. Hook registrado em script carregado DEPOIS do controller não roda no slide inicial (o aberto por `#N` fica sem animação). Os scripts dos componentes (`%%MOTION_JS%%`, `%%VIZ_JS%%`, hook próprio) vão num `<script>` ANTES do `%%CONTROLLER_JS%%`, como dizem os READMEs de `templates/motion/` e `templates/viz/`. O `qa_static.py` não confere a ordem (decidido em dez/2026: o erro aparece na hora, ao abrir o slide): abra `deck.html#N` do slide com hook e veja a animação rodar.

### E25. Textos de outros slides aparecendo no lugar errado (modo edição) (Elo Direto, out/2026)
- **Aconteceu:** depois de refazer a tela de riscos, o usuário viu textos de outros slides dentro dos cartões, que estouraram até o rodapé.
- **Por quê:** o modo edição salvava TODOS os textos no `localStorage` por índice, inclusive a cada `input` do slider da calculadora. Ao mudar a estrutura do deck, os índices deslocaram e os textos velhos foram reaplicados.
- **Regra (já no `templates/controller.js`):** a chave é `apthtml-edits-<slug>-<hash do texto original do build>` e guarda `{n, t}` (n = quantidade de elementos editáveis, t = textos); só é aplicada se a quantidade de elementos bate com `n`. A chave antiga `apthtml-edits-<slug>-v1` é lida uma vez, migrada para a chave nova e marcada com `-v1-migrated`; nunca é apagada. O `input` só salva com o modo edição ligado e em elemento `contentEditable`.
- **Verificar:** `scripts/test_edits.mjs <deck.html>` (puppeteer-core instalado na pasta atual, como no `qa_headless.mjs`): confere a migração da chave antiga, que edição velha não cai em deck mudado, que edição nova salva e volta, e que a cópia sem edição navega. À mão: gravar lixo numa chave antiga, recarregar e ver que não aparece; mexer no slider e ver que nada foi salvo.

### E26. Cópia "só apresentação" ainda mostrava as ferramentas de edição (BoostZone, 17/11/2026)
- **Aconteceu:** o HTML do deck salvo pelo Chrome ("Salvar como") chegou ao cliente com o botão Editar e lixo de extensões do navegador (estilos `stndz-*`, volume booster). O usuário pediu "somente a apresentação, sem essas ferramentas".
- **Regra:** para enviar a cliente, gere a cópia com `scripts/strip_editor.py <deck>.html [saida.html]`: remove `#editToggle`, `#editHotzone` e o lixo de extensão, mantém palco, navegação e animações. Sem `saida.html`, grava `<deck> (apresentacao).html` ao lado. Recusa sobrescrever o original e falha se ainda sobrar ferramenta de edição. O `controller.js` pula o modo edição quando o botão não existe (por isso a cópia navega normalmente). Arquivo salvo do navegador continua só como referência visual (E20): a cópia sai do HTML gerado pelo build.
- **Verificar:** abra a cópia e passe os slides com as setas; `scripts/test_edits.mjs <deck.html>` já cobre a navegação da cópia sem edição.

### E27. `mask` de SVG some no Preview do Mac (Wibx × Fiserv, 25/10/2026)
- **Aconteceu:** num painel com campo de pontos, um `<mask>` com degradê esmaecia os pontos atrás do texto. No Chrome ficou certo, mas no PDF aberto no Preview (Quartz) a máscara foi ignorada e os pontos apareceram por baixo do número. No mesmo slide, uma bolinha com `box-shadow` desfocado virou um quadrado verde.
- **Regra:** para esconder decoração atrás de texto, use uma camada HTML com degradê opaco da cor de fundo (atrás do texto, acima do SVG), não `mask`/`clipPath` com degradê. No `@media print`, tire o `box-shadow` com desfoque de elementos pequenos (a E17 já cobre).
- **Verificar:** `qa_static.py` acusa E27 quando um `<mask>` tem degradê (`Gradient` ou `url(#`). Depois, folha de contato do `scripts/export_pdf.sh` na página do slide.

### E28. Links clicáveis no PDF
- **Regra:** `<a href target="_blank">` reais (não `onclick`) sobrevivem ao `--print-to-pdf` como anotações /URI. Conferir com `re.findall(rb'/URI \((https?://[^)]+)\)', pdf_bytes)` no PDF gerado pelo `scripts/export_pdf.sh`.

### E29. HTML enviado por WhatsApp abre preto no celular (Elo Direto, out/2026)
- **Aconteceu:** o visualizador de arquivos do WhatsApp (Quick Look no iPhone) mostrou o aviso de girar (CSS), mas todos os slides pretos: ele NÃO roda JavaScript, e o deck depende de JS para marcar o slide ativo.
- **Tentativa rejeitada:** uma versão para celular com os slides como imagens (sem JS). O usuário: "a graça do HTML é rodar as animações; imagem chapada prefiro o PDF".
- **Regra:** HTML enviado como ARQUIVO no WhatsApp não anima. Avise isso logo. Para animação no celular, só por LINK aberto no navegador (publicar, com confirmação do usuário). Se ele não quiser link, entregue o desktop interativo + PDF e pare aí.

---

### E30. Botão de editar escondido não existe para quem usa (objetos Wibx, dez/2026)
- **Aconteceu:** o modo edição já existia (tecla E e o botão que só aparecia passando o mouse no canto), mas o usuário pediu "um botão de editar", porque nunca o viu.
- **Regra:** o controller põe o `#editToggle` na barra de navegação, com lápis e rótulo Editar/Salvar (`aria-pressed`). Canto e tecla E continuam como atalho. A cópia só apresentação (`strip_editor.py`) segue sem botão, e o PDF também.
- **Verificar:** `test_edits.mjs` passa e a captura da barra mostra o botão nos dois estados.

---

## F. Jornada do usuário / fluxo de app

Origem: deck de cashback (cliente B × parceiro, set/2026).

### F1. Jornada "não está tão clara": usuário quer fluxograma + telas com mãozinha
- **Aconteceu:** a jornada virou um diagrama único de 8 caixas com texto miúdo, e os prints vieram em slides de callouts numerados. O usuário achou confuso.
- **Regra:** jornada de app = (1) fluxograma do tipo Flowchart do diagram-design (oval início/fim, retângulo ação, losango decisão, Sim à direita/Não abaixo, legenda), dividido em 2 fluxos se passar de 9 nós; (2) logo depois, UMA tela por slide, na ordem do fluxo, com contorno Wibx Green no elemento clicável + mãozinha animada tocando nele (ripple) + caixa "Toque em X → abre Y" + stepper dos passos. Zona tracejada no fluxograma quando a jornada troca de aplicativo (ex.: app cliente B → app do parceiro).
- **Verificar:** recortar o print com o retângulo/ponto do toque desenhados (PIL) antes de publicar; o dedo precisa cair no botão certo.

### F2. SVG/ícone some dentro de contêiner de tamanho zero
- **Aconteceu:** fluxograma e mãozinha não apareciam: o reset `img, svg { max-width: 100%; max-height: 100% }` do palco zera o SVG quando o pai tem largura ou altura 0 (âncora `.tap` de 0×0, wrapper sem altura).
- **Regra:** elemento absoluto dentro de âncora 0×0 leva `max-width: none; max-height: none`; wrapper de SVG absoluto recebe `position: absolute; inset: 0`.
- **Verificar:** `getBoundingClientRect()` do SVG com altura > 0.

### F3. Grade de logos desalinhada da barra de passos logo abaixo
- **Aconteceu:** as 15 marcas eram UMA imagem de 700px; a 1ª coluna caía sobre o passo 1, mas a última parava antes do passo 9. O usuário pediu que a grade fosse até "Benefícios".
- **Regra:** blocos empilhados na mesma coluna compartilham a mesma grade. Logos de parceiros viram arquivos individuais (fatiar a arte) em CSS grid; centros das colunas calculados sobre os centros dos elementos de referência (ex.: 5 colunas sobre os passos 1, 3, 5, 7, 9). Tamanho: UMA escala única para todas as logos (mantém a proporção da arte original do cliente); quem ocupa a largura é o espaçamento da grade, não o tamanho das logos. Nunca normalizar por área nem aumentar logos para "preencher" (o usuário rejeitou: marcas ficaram desiguais e grandes demais).
- **Verificar:** medir no navegador o centro de cada coluna e de cada bolinha (`getBoundingClientRect`); diferença 0 px.

### F4. Mockup de iPhone: barra de status redesenhada, não a do Figma (Wibx × Uau Caixa, nov/2026)
- **Aconteceu:** telas do Figma (status bar de 22 pt, hora colada no canto) dentro de um celular com ilha: a hora ficou cortada pelo canto arredondado e abaixo da ilha, e a borda de baixo ficou mais grossa que as laterais. O usuário: "olha que acabamento ruim".
- **Regra:** cubra a faixa de status original com a cor amostrada do fundo da tela e desenhe a barra de status do iPhone (fonte do sistema, E8): hora centrada na orelha esquerda; sinal, wi-fi e bateria na direita; todos na altura do centro da ilha. Ilha dentro da tela (88×26 px numa tela de 282). Tela com a proporção exata do print (282×627 para 1080×2400) e moldura = tela + o mesmo aro nos quatro lados. Gravação real de tela (vídeo) também ganha a barra nova, para todas as telas ficarem iguais. O `.vz-shots` do `templates/viz` confia na barra do print e esconde a ilha: com print do Figma, esta lição vale.
- **Verificar:** amplie o celular 2x a 3x no navegador (transform só para depurar) e confira hora, ilha e ícones alinhados, e o aro igual em cima, embaixo e dos lados.

---

## G. Conteúdo do cliente

### G1. Texto do documento reescrito sem pedido (proposta comercial, 03/10/2026)
- **Aconteceu:** ao transformar a proposta comercial (DOCX) em deck, os textos foram resumidos, títulos/kickers/frases de efeito criados, rótulos de diagrama inventados ("PARTE ENVOLVIDA", "FUNDING NA EMISSÃO") e um número derivado incluído (alíquota efetiva). O usuário: "Você não pode mudar os textos... Está proibido de mudar os textos."
- **Regra:** documento do cliente vira slide com TEXTO LITERAL. Permitido: quebrar linha, dividir uma frase em trechos consecutivos (ex.: itens (i) a (iv), etapas de um fluxo), destacar trecho por estilo (cor, peso, tamanho via `<span>`), usar célula de tabela ou cabeçalho de seção como rótulo, omitir nada sem avisar. Proibido: parafrasear, resumir, criar título, legenda, rótulo ou número que não esteja no documento, mudar caixa por conteúdo (usar o texto como está). Erros do original (ex.: "arquitetura proposta" sem "A") ficam e são apontados no fim.
- **Verificar:** salvar o texto do documento em `<projeto>/source/proposta.txt` (`textutil -convert txt`), copiar `templates/check_verbatim.py` para o projeto e rodar `python3 check_verbatim.py deck.html` depois de cada build: cada bloco de texto visível (p, div, h*, li, `<text>` do SVG) precisa ser substring do documento, ignorando só espaços. Sai com código 1 se houver texto fora. Travessão que vem do próprio documento fica (qa_static acusa D2; documentar).

### G2. Páginas só de texto "sem graça": usar os elementos da própria marca (proposta comercial, 03/10/2026)
- **Aconteceu:** após a regra de texto literal, slides de parágrafo (8.7/8.8 em dois painéis) ficaram planos; o usuário pediu "use os da marca pra deixar essas páginas mais bonitas".
- **Regra:** antes de inventar decoração, procurar no Manual da Marca (`../wibx-brand/references/manual.md`): (1) **ícones oficiais** (o `wibx-brand` hoje só entrega os logos, em `../wibx-brand/assets/manual/`; se o PDF do manual vier, extrair com `pdftocairo -svg -f N -l N`, descartar a malha de construção = traços finos e longos, agrupar por célula, salvar no projeto em `assets/icons/` com nome pelo desenho e galeria `index.html`); (2) **página editorial do manual** (ícone grande no topo, número da seção + título gigante embaixo à esquerda, texto Regular grande à direita, brilho verde forte de canto). Ícones viram `<symbol id="b-nome">` numa chave do `parts.py` (o build injeta) e substituem os Feather genéricos.
- **CSS:** destaque dentro de bloco de texto precisa vencer a regra do parágrafo (`.ed-text p.ed-val`, `.ed-text p.ed-val b`), senão a cor do texto corrido sobrescreve.

### G3. Cliente com deck anterior: a diagramação dele é lei (Melhor Dia 2K27, 05/10/2026)
- **Aconteceu:** com ID book, fontes e fotos em mãos, criei uma linguagem própria (adesivos com sombra sólida, colagem de fotos tortas). O usuário: "Ficou bem ruim, a gente precisa seguir essa diagramação, esse estilo de design" e mandou o PPTX/Keynote das apresentações anteriores.
- **Regra:** antes da Fase 1, PERGUNTE se existe apresentação anterior da marca (PPTX, Keynote, PDF). Se existir, ela vence a direção estética: extraia do PPTX (zip + XML) a geometria de cada forma (`a:off`/`a:ext` em EMU / 12700 = px num slide 1920), fontes, cores, recortes (`srcRect`) e as mídias originais (`ppt/media`, com qual slide usa cada uma), e monte o deck com OS MESMOS componentes e assets. Keynote: só as mídias saem (formato binário); peça o PPTX exportado + PDF para referência visual.
- **Cuidado:** `imageN.png` e `imageN.jpeg` têm o mesmo número no PPTX; salve com nomes distintos ao converter. Asset repetido em vários slides vai como regra CSS (um só data-URI), senão o HTML passa de 15 MB.
- **Faixa de título centralizada:** `left:0; right:0; margin:auto; width:fit-content`, e nenhuma regra por slide pode redefinir `left`. Correntes como filhas da faixa (balançam juntas).

---

## H. Deck de cashback (out/2026): o que virou regra

### H1. Números e datas de exemplo andam juntos
- **Aconteceu:** usuário trocou o boleto de R$ 850 para R$ 1.500; o cashback +42,50 (5% de 850) ficou fora da faixa 3% a 10%. Antes, a carteira do protótipo mostrava "Hoje, 22/02/2022" num deck de 2026.
- **Regra:** valores, percentuais e datas de exemplo formam um conjunto. Ao mudar um, recalcule os dependentes (cashback = % declarado × valor) e troque em TODAS as telas onde aparece (grep no fonte). Datas de prints e mocks no ano corrente. Pergunte o percentual padrão se não estiver dado; sugira o meio da faixa.

### H2. Trocar texto dentro de um print (sem refazer a tela)
- **Regra:** medir a caixa do texto antigo (pixels claros na linha), cobrir com a cor do fundo do print (amostrada), reescrever com a fonte do sistema do celular (SF Pro: `/System/Library/Fonts/SFNS.ttf`, `set_variation_by_name('Semibold'|'Regular')`), calibrando o tamanho pela largura do texto original; alinhar pelo topo dos dígitos e pelo lado certo (esquerda no cabeçalho, direita na coluna de valores). Guardar o original em `assets/src/`.
- Mock de tela de sistema leva `data-qa-ignore` (o D4 do `qa_browser.js` não o checa).

### H4. Coerência visual do objeto 3D
- **Aconteceu:** moeda extraída do vídeo saiu meio transparente (o corpo escuro virou alfa junto com o fundo preto); depois o usuário pediu "só a moeda, rodando, sem opacidade" e tirou a base wireframe.
- **Regra:** objeto convexo = envoltório convexo sólido (alfa 1) + brilho com alfa só fora da borda (`video_to_webp.py` faz). Objeto 3D sozinho, sem base nem camadas translúcidas atrás.

### H5. Boleto/documento "de banco" num deck escuro
- **Regra:** nada de cartão branco genérico. Documento na linguagem da marca: superfície grafite, contorno e código de barras na cor de destaque, logo do parceiro, valor em fonte display, carimbo circular. Seta de fluxo com `data-packet` até o objeto.

### H6. Erro vermelho no visualizador de arquivos do app
- **Aconteceu:** `history.replaceState` dá SecurityError no iframe sandbox (about:srcdoc) do painel de arquivos.
- **Regra:** `templates/controller.js` já envolve em try/catch (o deck segue sem o #número). Nada a fazer por deck.

### H7. QA com falso alarme de decoração proposital
- **Regra:** `data-qa-ignore` no elemento (logo que sangra, holofote, padrão fora do palco, SVG de fluxo em tela cheia). `.tap`, `.tap-hand` e `.grain` já são ignorados. Meta: `apthtmlQA.run()` → `[]` sem exceções lembradas de cabeça.

### H8. Deck "travando" com muitas animações
- **Aconteceu:** com ícones, setas, moeda e globos animados, o deck ficou pesado: 56 animações rodando ao mesmo tempo (slides ocultos com `visibility:hidden` continuam animando) e um grão de tela cheia com `mix-blend-mode: overlay` (redesenha a tela inteira a cada quadro).
- **Regra:** `templates/stage.css` pausa tudo fora do `.slide.active`; laços em JS (`requestAnimationFrame`) pulam elementos fora do slide ativo; grão sem `mix-blend-mode` (opacity baixa + camada própria); evitar `backdrop-filter` em elementos animados.
- **Verificar:** `document.getAnimations().filter(a => a.playState === 'running').length` só deve contar as do slide atual.

### H9. Objeto 3D do vídeo com "mordida" ou "calombo" no giro
- **Aconteceu:** moeda escura girando: a borda quase preta ficava transparente em alguns quadros (limiar alto), e reflexos soltos do aro faziam um calombo sólido na lateral (envoltório convexo liga tudo). "Preencher a forma real" também falha: partes em preto absoluto viram buracos.
- **Regra:** `video_to_webp.py`: limiar baixo (`--thresh 4`, fundo preto puro); maior região conectada (descarta reflexos soltos); envoltório convexo UNIDO a uma elipse ajustada por RANSAC no contorno externo (repõe trechos do aro renderizados em preto puro, iguais ao fundo). NÃO intersectar com elipse: a espessura da moeda de lado fica fora dela e vira faixa translúcida. Qualidade: `--size 640 --q 80` (~2,1 MB).
- **Aconteceu 2x:** a primeira correção (envoltório ∩ elipse) pareceu certa na folha de contato mas o usuário gravou a tela e a falha seguia. Conferir também a MÁSCARA de alfa com o contorno desenhado sobre o brilho ampliado (x10), não só a imagem final.
- **Verificar:** folha de contato com TODOS os quadros sobre fundo claro (ex.: Wibx Green): mordida e calombo só aparecem assim.

### H10. Objeto 3D: fonte certa = arquivo 3D (.blend), não vídeo nem quadros soltos
- **Aconteceu:** três rodadas tentando recortar a moeda de uma gravação de vídeo (mordida, calombo, borda em preto puro); depois 11 quadros PNG/PSD (giro "aos saltos", e misturar quadros fez fantasma). O usuário tinha o .blend: render direto resolveu tudo de primeira.
- **Regra:** ao precisar de objeto 3D animado, PERGUNTE primeiro pelo arquivo 3D (.blend, .c4d exportado, .glb). Ordem de preferência: `scripts/blender_to_webp.py` (.blend, render com film_transparent, ~5 s/quadro EEVEE, 100 quadros a 640px ≈ 2,9 MB) > `scripts/frames_to_webp.py` (quadros com alfa; intermediários por deformação de largura, nunca mistura) > `scripts/video_to_webp.py` (último recurso).
- Blender: `scripts/setup_3d.sh --install blend` (cask do Homebrew; cria o wrapper `blender` no PATH). Blender instalado pelo `.dmg` não entra no PATH: o `blender_to_webp.py` acha o `/Applications/Blender.app` assim mesmo. O arquivo pode exigir versão nova; cabeçalho `BLENDER17-01` = 5.x. Copie o .blend para o projeto (caminhos do WhatsApp são temporários). Texto gravado na moeda pode mudar entre versões do arquivo do cliente: avise.
