# DepartureRow

Linha da lista “Próximas partidas”: data, destino, condições, preço e ações — com a fotografia do destino a aparecer ao passar o rato.

**Anatomia.** Data em duas linhas (26px/700 + mês 15px/600, em “Dez 2026”, não maiúsculas) · nome `trip-name` (40px, 700) · meta `caption` em `texto-secundario` · preço `price` com “desde” · botões `outline` + `primary`. Separador `linha` 1px; padding 28px.

**Hover.** O nome desliza 14px; a fotografia (220×150, `radius` 18px, `shadow-photo`) entra rodada de −9° para −4° e escala .7 → 1 em 600ms. Também ao focar os botões com o teclado.

**Linha final “A tua viagem”.** Nome em `texto-suave-areia`, data “Tu escolhes / Quando quiseres” e um só botão `sol` (Pedir proposta).

**Responsivo.** Desktop: tudo numa linha. Tablet: preço e botões passam para baixo. ≤ 900px: sem fotografia de hover; ≤ 640px a data fica por cima do nome.

**O consumidor dá:** datas, destino, tipo · partida · pessoas, preço e fotografia.

**Não faças:** datas em maiúsculas; mais de três linhas na Home (a lista completa vive em Viagens).
