# TripCard

Cartão de viagem da página Viagens, com filtros em pílula por cima da grelha.

**Anatomia.** Cartão `branco`, `radius-2xl` 28px, padding 10px · imagem 300px com `radius-lg` 20px e etiqueta `tag` branca (PACOTE DE VIAGEM, CIRCUITO REGULAR) · nome 28px/600 + partida `caption` em `texto-castanho` · datas · pessoas · rodapé com linha `areia`: “Desde” + preço 22px/700 e botão “Quero esta viagem”.

**Filtros (`caya-filter`).** Pílulas com contorno 1.5px `floresta`; a ativa enche a `floresta` com texto `branco` e `aria-pressed="true"`. Contador de resultados ao lado em `texto-castanho`.

**Grelha.** `repeat(auto-fill, minmax(340px, 1fr))`, gap 16px: 3 colunas em desktop, 2 em tablet, 1 em mobile.

**Contraste a corrigir.** No site o botão “Quero esta viagem” usa texto `branco` sobre `sol` (1.9:1, abaixo do mínimo). Usa texto `floresta` sobre `sol` (6.7:1), como nesta pré-visualização.

**O consumidor dá:** fotografia, tipo, nome, partida, datas, pessoas e preço; sem fotografia mostra “Fotografia do destino” sobre `areia`.
