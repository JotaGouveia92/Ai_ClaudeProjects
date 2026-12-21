# PhotoStrip

Galeria horizontal de fotografias de viagem com setas para deslizar.

**Anatomia.** Fotografias com 420px de altura e larguras alternadas (520 · 300 · 440 · 300 · 440px), `radius-xl` 24px, gap 12px, sem barra de scroll e com `scroll-snap` ao início de cada foto. Setas `caya-arrow` (52px, contorno 1.5px `floresta`; enchem ao passar o rato) à direita do texto da secção.

**Comportamento.** Cada clique avança `max(300px, 60% da largura)` com scroll suave (instantâneo com `prefers-reduced-motion`); também desliza com dedo, trackpad e teclado (a faixa é focável).

**Responsivo.** Desktop: setas na linha do texto. Mobile: setas por baixo do texto; as fotos mantêm o tamanho e a faixa sangra até à margem.

**O consumidor dá:** 4–8 fotografias reais de viagem com `alt` descritivo.

**Não faças:** fotos de banco genéricas; legendas sobre as fotos.
