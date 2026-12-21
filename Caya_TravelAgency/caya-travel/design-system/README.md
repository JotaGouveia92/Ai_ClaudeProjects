CAYA Travel é uma agência de viagens online portuguesa (RNAVT 13678) feita por duas pessoas, a Inês e o Bruno. Promete “A tua viagem. O nosso cuidado.”. O sistema é verde floresta e areia, com sol como acento. Usa uma só família tipográfica, a Instrument Sans, fotografia de viagem real e cartões de cantos muito arredondados.

## Fundamentos de conteúdo

- **Língua.** Escreve sempre em português de Portugal, a tratar o leitor por “tu”: “Conta-nos a tua história.”, “Planeia a tua viagem”, “Para onde queres ir?”. Nunca escrevas “você”.
- **Voz.** A voz é próxima, calma e concreta. Fala como quem planeia contigo: “Ouvimos primeiro, propomos depois e acompanhamos-te do orçamento ao regresso.” Não uses superlativos vazios nem pontos de exclamação em títulos.
- **Nós.** A CAYA fala na primeira pessoa do plural: “Criamos propostas personalizadas”. Quando faz sentido, nomeia as pessoas: “Somos a Inês e o Bruno”.
- **Títulos.** Os títulos são curtos e em caixa de frase. Os de secção da Home podem acabar em ponto (“O mundo, visto de perto.”), exceto “Tudo o que a tua viagem precisa”, que não leva ponto. As perguntas levam ponto de interrogação (“Porquê viajar com a CAYA?”).
- **Maiúsculas.** Só em etiquetas de produto (PACOTE DE VIAGEM, CIRCUITO REGULAR), na função na equipa (AGENTE DE VIAGENS) e no rótulo NEWSLETTER. Datas e meses escrevem-se em caixa normal: “06 — 13 Jun 2027”, “Quando quiseres”.
- **Números.** Usa o formato português: “1.990 €”, com ponto nos milhares e o euro depois e com espaço. As datas levam travessão com espaços: “13 — 21 Dez 2026”. Os metadados separam-se com “ · ”: “Pacote · Porto · 2 adultos + 1 criança”.
- **Botões.** Os botões dizem verbo + objeto: “Pedir proposta”, “Ver todas as viagens”, “Quero esta viagem”. A seta “→” indica que avança para outra página.
- **Sem emoji.** A decoração vem dos ícones da marca e da fotografia. Não acrescentes promessas que a CAYA não confirmou, como prazos de resposta ou “sem compromisso”.

## Cor

- **Base.** `floresta` e `areia` fazem 80% do trabalho, e `papel` é o fundo de todas as páginas. O texto é `floresta` (títulos e corpo) ou `noite` (texto corrido longo, campos de formulário).
- **`sol`** é a voz curta: chamadas à ação, preço, o bloco final de contacto e o botão “Começar” do hero. Sobre `sol`, o texto é sempre `floresta`. O branco sobre sol dos templates (1.9:1) só serve para preços enormes em peças de redes sociais, nunca no site.
- **Blocos escuros.** Usam `floresta` ou `noite`, com texto `branco`, `papel` ou `texto-claro-floresta`.
- **Palavras em tom baixo** dentro de títulos grandes usam o token `texto-suave-*` do fundo correspondente: `texto-suave-papel`, `texto-suave-areia`, `texto-suave-floresta`, `texto-suave-sol` ou `texto-suave-noite`. Usa-os só em texto com 24px ou mais.
- **Divisórias.** As de listas são `linha` (1px). Uma lista abre com uma linha `floresta` de 1px.
- **Campanha.** `terracota` e as cores `campanha-*` ficam para campanhas e templates de redes sociais. Não as uses na interface do site.

## Tipografia

- **Uma só família.** Usa sempre Instrument Sans (`--font-sans`, ficheiros em `fonts/`, com eixo de largura 75–100%).
- **Títulos.** Usa Bold 700 na largura normal: `section-title` (68px, entrelinha = tamanho + 8px), `cta-title` e `trip-name`. Nas páginas interiores os títulos são SemiBold 600: `display-page`, `section-title-page`.
- **Condensada.** Só o título do hero (`display-hero`, 128px, `font-stretch: 75%`) e os links do painel de menu (`menu-link`) usam a versão condensada. Mais nenhum título.
- **Texto.** O corpo usa `body-lg` (18px) em secções, `body` (17px) em cartões e `body-sm` (16px) em campos. A interface usa `ui` (15px/600) e os metadados `caption` (14px). Nada desce abaixo de `micro` (13px).
- **Tamanhos fluidos.** Os títulos usam `clamp()`. O token guarda o valor de desktop e a nota de uso dá o `clamp` completo.
- **Itálico.** Fica só para frases de marca (cheque-prenda, assinatura), nunca para preços nem datas.

## Espaço, grelha e forma

- **Contentor.** O conteúdo vive num contentor de `container-max` 1440px, com padding lateral `gutter` = `clamp(20px, 4vw, 56px)`. As secções da Home separam-se com `section-y` = `clamp(96px, 11vw, 168px)` e as das páginas interiores com `section-y-page`.
- **Escala de espaço.** Usa a escala `space-*` (2 → 168px). Os passos mais usados são 12, 16, 24, 32 e 40px.
- **Grelhas.** São fluidas, com `repeat(auto-fit, minmax(min(100%, Npx), 1fr))`. Não há colunas fixas.
- **Cantos.** Contentores grandes como o hero, os cartões de serviço e o rodapé usam `radius-3xl` 32px. Os cartões usam `radius-2xl` 28px, as fotografias e painéis `radius-xl` 24px, as imagens dentro de cartões `radius-lg` 20px e os campos `radius-md` 16px. Botões, navbar e chips são pílulas (`radius-pill`).
- **Profundidade.** Faz-se com cor e cantos, não com sombras. Há só três sombras: `shadow-float` para o menu e o cartão do hero, `shadow-photo` para as fotos de hover e `shadow-pill` para a pílula da navbar.
- **Foco.** O contorno de foco é de 2px em `floresta`, com 1–2px de afastamento. Sobre `floresta`, usa `sol`.

## Fotografia

- **Que fotografia.** Usa fotografia real das viagens da CAYA: paisagem, água e pessoas de costas ou em contexto. Dá-lhe sempre uma luz natural e um único assunto claro.
- **Cortes.** Os cortes são em `object-fit: cover`, com `object-position` escolhido para o assunto ficar no terço certo. Exemplos: a viajante no aeroporto a 50% 18%; o casal a 43% 40%; Istambul a 75% 50%.
- **Texto sobre fotografia.** Só com o sombreado `floresta` (de 10% a 85%) do hero.
- **Pessoas.** A fotografia da Inês e do Bruno (`assets/Fotografia/ines-bruno.jpg`) representa a equipa. Usa-a no máximo duas vezes por página.

## Movimento

- **Curva e durações.** A curva é `cubic-bezier(.16,1,.3,1)` (saída suave). As durações vão de 300 a 600ms para entradas, de 200 a 350ms para cor e de 560ms para a pílula da navbar.
- **Animações em uso.**
  - A pílula da navbar desliza entre páginas.
  - O conteúdo de cada página entra com fade e sobe 10px.
  - As fotografias aparecem ao passar o rato nas partidas e na pílula da Inês e do Bruno.
  - A faixa de destinos corre na horizontal.
  - Os cartões de serviço empilham-se ao fazer scroll.
  - As setas dos botões avançam 4px ao passar o rato.
- **Movimento reduzido.** Tudo pára ou fica só em fade com `prefers-reduced-motion: reduce`.

## Iconografia

- **Família.** Uma só família própria (`assets/Icones/`, pré-visualização em `Iconografia`): sólida, numa só tinta `noite` (#1F3021) com um toque subtil de recorte à mão: contorno suave e levemente irregular e inclinação mínima, como carimbo ou recorte de tesoura. São 48 ícones SVG em cinco grupos: Serviços (os 11 originais, vetorizados), Viagem e destinos, Reserva e datas, Contacto e Interface.
- **Tamanhos.** 24px junto a texto e em botões, 32px em listas, 48px dentro de um mosaico `areia` de 56px com `radius-md`, 96px em peças de destaque.
- **Fundos.** Só sobre `papel` ou `areia`. Não há versão clara: sobre `floresta` ou `noite` usa texto.
- **Botões de ícone.** Usa os ícones de interface (`seta-direita`, `fechar`, `menu`, `pesquisa`) em botões com pelo menos 44px e `aria-label`. Os ícones decorativos levam `alt=""`.
- **Novos ícones.** Desenha-os com as regras do README do grupo: formas cheias, traço mínimo 14px na tela de 300, um só objeto e o mesmo filtro de recorte à mão (ondulação leve e inclinação mínima por ícone).
- **Símbolos de texto.** O separador “✦” da faixa de destinos é um caractere em `sol`, não um ícone. Não uses emoji.

## Responsivo: desktop, tablet e mobile

| Ponto de quebra | Token | O que muda |
|---|---|---|
| ≥ 1200px (desktop) | `bp-desktop` | A navbar fica centrada no ecrã e as grelhas mostram o máximo de colunas (cartões de viagem em 3). |
| 901–1199px (tablet) | — | A navbar fica no fluxo, junto aos botões. As grelhas passam a 2 colunas e os cartões de serviço mantêm texto e fotografia lado a lado até cerca de 820px. |
| ≤ 900px | `bp-tablet` | A navbar esconde-se e a navegação passa ao painel do botão Menu. Desligam-se as fotos de hover. |
| ≤ 640px | `bp-small` | Desaparecem o cartão flutuante do hero e as miniaturas decorativas. As grelhas passam a uma coluna. |
| ≤ 560px (mobile) | `bp-mobile` | O botão Menu vira ícone hambúrguer de 46px e o CTA do header perde a seta. |

- **Toque.** Os alvos de toque têm no mínimo `tap-min` 44px.
- **Primeiro ecrã.** O título do hero tem de caber sempre no primeiro ecrã, através de `hero-h`.

## Módulos por página

| Página | Módulos, por ordem |
|---|---|
| Home | Navbar · Hero · Marquee · Statement · ServiceCard ×4 · DepartureRow ×3 · PhotoStrip · ReasonItem ×4 · CtaBlock · Footer |
| Viagens | Navbar · título + pesquisa rápida · TripCard com filtros · “Como funciona” (3 passos) · CustomTripBanner · Footer |
| Sobre nós | Navbar · título · história · TeamCard ×2 · razões (6) · fotografias · CTA · Footer |
| Contactos | Navbar · título + cartões de contacto · ContactForm · FaqItem · Footer |

Cada módulo tem a sua documentação em `components/<Módulo>/README.md`, com a pré-visualização ao vivo. As classes CSS estão em `components/bundle.css`. Carrega `tokens.css` e depois `components/bundle.css`, e coloca a classe `caya` no `<body>`.


---

## Consuming this system (generated — do not edit)

Every path named below is under `project/` in this design system: read `project/api/tokens.md`, not `api/tokens.md`.

17 components are documented without a runnable `components/bundle.js`: read each component’s card, and its README where it has one (`components/<Comp>/README.md`), and build to those guidelines. Tokens: the values are on `api/tokens.md`; a Slides deck or Design canvas also takes `tokens.json` by file path. On a Design canvas, also copy `tokens.css` to `project/ds/<folder>/tokens.css` in the call that installs this system, and link it in each artboard that uses this system, right after the `support.js` line and before the system’s other stylesheets: `<link rel="stylesheet" href="ds/<folder>/tokens.css">` (with one `../` in front for each folder the artboard is in).

Fonts: `tokens.css` loads each font from its file, by path.

- **Design canvas:** copy `fonts/instrument-sans-latin-wdth-normal.woff2`, `fonts/instrument-sans-latin-ext-wdth-normal.woff2`, `fonts/instrument-sans-latin-wdth-italic.woff2` and `fonts/instrument-sans-latin-ext-wdth-italic.woff2` to the same paths under the canvas’s `project/ds/<folder>/` (`<folder>` is the folder you install this system under; `fonts/instrument-sans-latin-wdth-normal.woff2` lands on `project/ds/<folder>/fonts/instrument-sans-latin-wdth-normal.woff2`), in the same call that installs this system; the copy of `tokens.css` that each artboard links loads them from there. If the install’s reply leaves a font out, bring that font in as for any other page.
- **Slides deck:** for each family you use in the deck (`faces` holds at most the number of typefaces Slides’ `deck-files.md` gives), install its file with the system and name the path it lands on as that family’s `src` in `project/deck.json` `faces`, under the key in the Slides column. A deck takes a font as a file only under the rule in Slides’ `fonts.md` (no space or leading underscore in its path, for two): any other font, or one kept by id, is uploaded as `fonts.md` says.
- **Any other page:** one file per family is enough (below: the upright face nearest regular weight; bold and italic synthesize). Fetch it as the fetch column says (Artifact tool `read`, that id or path as `path`), upload it as an asset (`publish`, `file_path`, `asset:true`) and declare it with an `@font-face { font-family: "<family>"; src: url(<uploaded>) }` rule.

| family | file | fetch | CSS | Slides `faces` key |
| --- | --- | --- | --- | --- |
| Instrument Sans | `fonts/instrument-sans-latin-wdth-normal.woff2` (weight 400 700) | `read` the file with `project/` in front | `var(--font-sans)` | `instrument-sans` |

**Read, per thing:** a component’s props, parts and examples: `api/components/<Comp>.md`; token values: `api/tokens.md`; stored assets and their paths: `api/assets/<Group>.md`. After this README, fetch the cards and fonts you need in ONE message as parallel calls — none depends on another.

**Two rules.** Before you use a thing — a component, a token group, an icon, an asset — read its card from the index below; a value you did not read from a card is a guess. `tokens.json`, `manifest.json` and `design-system.json` are sources for tools: hand them over. `components/<Comp>/README.md` and `assets/<Group>/README.md` are the long-form second read a card links to; `SKILL.md` and `artifact-type/` beside them are authoring guidance, not needed to consume the system.

## Index (generated — do not edit)

**Tokens**

- `api/tokens.md` — Every token: text, palette, type, spacing, radius, shadow, breakpoint, layout. (17.3k)

**Icons and assets**

- `api/assets/Logos.md` — 4 files, by asset id. (1.9k)
- `api/assets/Icones.md` — 11 files, by asset id. (2.2k)
- `api/assets/Fotografia.md` — 12 files, by asset id. (2.5k)

**Components** (`api/components/<Comp>.md`, 17)

- **Ações**: `Button` — Botão em pílula da CAYA, em cinco variantes: primário Floresta, contorno, Sol, Areia com seta e com círculo de seta
- **Formulários**: `ContactForm` — Formulário de pedido de proposta da página Contactos · `FaqItem` — Pergunta frequente em acordeão (página Contactos, “Para uma viagem tranquila”)
- **Secções**: `CtaBlock` — Bloco Sol de fecho da Home: título, frase, um botão e, ao lado, os três passos e os contactos · `CustomTripBanner` — Faixa floresta sólida no fim da página Viagens que convida a pedir uma viagem à medida · `Hero` — Abertura da Home: fotografia de ecrã inteiro com pesquisa em cima e o título condensado em baixo · `Marquee` — Faixa de destinos que corre na horizontal por baixo do hero · `ServiceCard` — Cartões grandes dos quatro serviços, que se empilham ao fazer scroll (sticky) na Home · `Statement` — Declaração grande de quem somos, com palavras em tom baixo e uma pílula de fotografia dentro da frase
- **Conteúdo**: `DepartureRow` — Linha da lista “Próximas partidas”: data, destino, condições, preço e ações — com a fotografia do destino a aparecer ao passar o rato · `PhotoStrip` — Galeria horizontal de fotografias de viagem com setas para deslizar · `ReasonItem` — Linha de razão com ícone da marca: “Porquê viajar com a CAYA?” · `TeamCard` — Cartão de pessoa da página Sobre nós: retrato 4:5 e nome, função e frase · `TripCard` — Cartão de viagem da página Viagens, com filtros em pílula por cima da grelha
- **Navegação**: `Footer` — Rodapé de todas as páginas: newsletter em cima, colunas de navegação, contactos e informação legal em baixo · `MenuPanel` — Painel que abre a partir do botão Menu, com as quatro páginas em letra condensada e os contactos em baixo · `Navbar` — Header de todas as páginas: logótipo à esquerda, navegação em pílula ao centro, CTA e botão de menu à direita
