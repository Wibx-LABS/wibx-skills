# Report de perfil ou white label

Página longa em um arquivo HTML só, para mandar a cliente, artista ou parceiro. Mostra os números de um perfil (artista
do Music Lovers) ou de um white label, e quem abre troca a visualização: grupo de números, métrica, mês ou semana,
barras, linha ou acumulado, ordenação de ranking, filtro de tabela. O CS faz muito esse report; este modo é o padrão dele.

Não é deck: sem palco 1920×1080, sem navegação por slide. Usa os mesmos componentes de dados (`templates/viz/`) e as
partes do MCP do Maestro (`templates/report/maestro-parts.css`: seletor que desliza, número com rótulo, barra de divisão).

## Fase R0: de onde vêm os números (pergunte antes de tudo)

**Não presuma acesso ao Grafana.** A maioria das pessoas não tem token nem deveria ter. Pergunte uma vez, com as opções:

1. **"Tenho os números"** (planilha, CSV exportado do painel, print, texto colado): siga a lista mínima abaixo e peça só o que faltar.
2. **"Alguém do time de dados vai puxar"**: entregue a lista mínima pronta para encaminhar, com o nome do perfil e a janela.
3. **"Tenho token do Grafana"** (só quem já tem; nunca peça token, nunca aceite token colado no chat): caminho automático, mais abaixo.

Nunca invente número para preencher seção. Seção sem dado sai do report (o `report.js` esconde) e você diz qual saiu.

### Lista mínima (o que pedir, em palavras de quem não é técnico)

Identifique sempre: **nome do perfil ou white label**, **marca** (Music Lovers, Wibx...) e **janela** (de/até).

| Seção | O que pedir | Obrigatório? |
|---|---|---|
| Números principais | fãs (ou usuários) impactados e convertidos; total de engajamentos e de conversões; WiBX distribuídas e o valor em R$; WiBX reservadas (budget) | sim: sem isso não há report |
| Ao longo do tempo | por mês (ou por dia): conversões, engajamentos, WiBX distribuídas. Uma linha por mês basta | recomendado |
| Por mecânica | por mecânica (Assista/Ouça, Compartilhe, Responda...): conversões e WiBX pagas | opcional |
| Plataformas | por plataforma (Spotify, YouTube...): engajamentos | opcional |
| Campanhas | uma linha por campanha: nome, mecânica, data de início, participantes, aceitos, % conversão, WiBX pagas | opcional (alimenta o top 10 e a tabela) |

Texto pronto para encaminhar (troque os colchetes):

> Preciso dos números do perfil [NOME] ([MARCA]) de [DD/MM/AAAA] a [DD/MM/AAAA] para um report:
> 1) impactados, convertidos, engajamentos, conversões, WiBX distribuídas (e em R$), WiBX reservadas;
> 2) os mesmos por mês: conversões, engajamentos, WiBX;
> 3) se der: por mecânica, por plataforma, e a tabela de campanhas (nome, mecânica, início, participantes, aceitos, % conversão, WiBX pagas).
> Pode ser o CSV do painel ("Inspect > Data > Download CSV"), planilha ou print.

Com os números em mãos: monte o `data.json` (contrato abaixo, exemplos em `templates/report/examples/`). Número que
veio de print: confira dígito a dígito com quem mandou antes de distribuir.

### Caminho automático (só com token)

```bash
# no Mac de quem tem acesso; token de service account SOMENTE-LEITURA por variável de ambiente
export GRAFANA_URL=... GRAFANA_TOKEN=...
python3 scripts/grafana_profile_pull.py <dashboard_uid> --set all_wlcs=<id do white label do perfil> --from 2025-12-01 --out panels.json
python3 scripts/report_from_panels.py panels.json --perfil "Nome do Perfil" --linha "Music Lovers" --brand music-lovers --out <projeto>/data.json
```

- `grafana_profile_pull.py` resolve as variáveis do dashboard que você não fixou (empresas, campanhas, tipos), roda
  todos os painéis e grava o bruto. Painel pesado dá 504 no proxy: rode de novo com `--only <índices>` e janela menor.
- `report_from_panels.py` acha cada painel pelas colunas (não pela posição) e monta o `data.json` com textos e notas.
  Testado no dashboard "Performance Report - Music Lovers V 2.0". Outro dashboard: confira os avisos que ele imprime.
- `panels.json` tem ids e SQL: fica fora do projeto entregue.

## Contrato do `data.json`

Obrigatórios: `brand` (pasta em `brands/` com `report.css`), `titulo` (1 ou 2 linhas, a 2ª sai em destaque), `fonte`,
e ao menos uma seção. Todo texto entra como texto, nunca HTML.

| Campo | Forma |
|---|---|
| `kicker`, `linha` | texto acima do título; linha comercial (vai no `<title>`) |
| `meta` | `[[rótulo, valor], ...]` no canto superior direito |
| `kpis` | `titulo`, `texto`, `grupos[]`: `id`, `label`, `items[]` no formato do `data-viz="kpis"` (`templates/viz/README.md`) |
| `tempo` | `metricas[]` (`id`, `label`, `fmt`); `grupos[]` (`id`, `label`, `labels[]`, `series{metrica: valores[]}`, `totais` opcional, `nota`, `rotulo_a_cada`) |
| `divisao` | `medidas[]` (`id`, `label`, `unit`, `fmt`); `items[]` (`name`, `values{medida: n}`, `nota`) |
| `funis` | `grupos[]` (`id`, `label`, `stages[]`, `fmt`, `texto`) |
| `rankings[]` | `titulo`, `texto`, `max` (padrão 10), `medidas[]` (`id`, `label`, `fmt`, `min {col, value}`, `texto`), `items[]` (`name`, `values{}`) |
| `tabela` | `colunas[]` (`id`, `label`, `fmt`: `text`, `date` em DD/MM/AAAA, `int`, `pct`, `brl`, `brl2`); `linhas[]`; `filtro` e `sub` (coluna de texto); `ordem` |
| `notas[]` | rodapé numerado: conferências, definições, limites do dado |

Seletor só aparece quando há mais de uma opção. Formatos: os do `viz` mais `brl2` (centavos) e `text`.

## Build e QA

```bash
python3 templates/report/build_report.py <projeto>          # lê <projeto>/data.json, grava <projeto>/report.html
python3 scripts/qa_static.py <projeto>/report.html          # paleta da marca, ids, travessões e S1
```

Depois abra no navegador, clique cada seletor e cada cabeçalho da tabela, olhe as capturas (o `qa_browser.js` é de deck
e não se aplica). Para distribuir: zip só com o `report.html`; fontes vêm por CDN.

Marca nova: copie `brands/music-lovers/report.css` (ou o da `wibx`) para `brands/<marca>/report.css` e troque as
variáveis pelas da lei da marca; o `qa_static.py` barra HEX fora da paleta.

## Regras do report distribuído

- **S1, nada interno no arquivo:** sem UUID (perfil, white label, empresa, campanha), URL de painel ou API, SQL, nome
  interno de dashboard, token, "service account". A fonte diz o sistema e o recorte: "Grafana da WibX, painel de
  performance do Music Lovers, filtrado só no perfil X". O `qa_static.py` procura no arquivo inteiro, JSON incluso.
- **Uma definição por número.** O dashboard do Music Lovers tem três totais de conversão (consolidado, pagamentos
  aprovados, soma de "Aceitos" por campanha) e dois de engajamento. Use o consolidado e, para público interno, diga as
  outras em nota. Para cliente ou artista, pergunte se as notas de conferência ficam.
- **Usuário distinto não soma por mês** (nem participante entre campanhas): fica fora do gráfico do tempo.
- **Mês corrente incompleto** sai do gráfico mensal, com nota; os totais incluem.
- **Dia do Grafana é UTC:** a série diária vem com o timestamp à meia-noite UTC. Converter com fuso local volta um dia.

## Arquivos

| Caminho | Para quê |
|---|---|
| `templates/report/report.src.html` | esqueleto (cabeçalho, `main` vazio, rodapé); `<projeto>/report.src.html` substitui se existir |
| `templates/report/report.js` | desenha as seções a partir do JSON; seletor (porte do `segmented.ts`), número e barra de divisão |
| `templates/report/report.css`, `report-fix.css` | layout sem cor fixa; ajustes dos componentes de deck para a lona de 1600 px |
| `templates/report/maestro-parts.css` | `segmented.css`, `stat-tile.css`, `split-bar.css` do MCP do Maestro, sem edição (origem e commit no topo) |
| `brands/<marca>/report.css` | variáveis `--viz-*` e `--c-*` e fontes da marca |
| `templates/report/examples/{music-lovers,wibx}/data.json` | exemplos com dados fictícios |
| `scripts/grafana_profile_pull.py`, `scripts/report_from_panels.py` | caminho automático (só com token) |
