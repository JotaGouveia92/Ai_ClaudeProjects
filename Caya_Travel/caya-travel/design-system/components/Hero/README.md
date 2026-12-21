# Hero

Abertura da Home: fotografia de ecrã inteiro com pesquisa em cima e o título condensado em baixo.

**Anatomia.** Contentor com `radius-3xl` 32px e 12px de margem lateral · fotografia `cover` com sombreado `floresta` de 10% em cima a 85% em baixo · caixa de pesquisa em vidro (pílula, `branco` 16% + contorno 45%) com botão `sol` · título `display-hero` (128px, 700, `font-stretch: 75%`) em duas linhas, a segunda alinhada à direita · frase `lead` (21px) alinhada à direita por baixo · cartão de viagem em destaque rodado −4° no canto superior direito (opcional, `shadow-float`).

**Altura.** `hero-h` = `clamp(480px, calc(100svh − 96px), 1280px)`: o título e a frase ficam sempre visíveis no primeiro ecrã.

**Responsivo.** Desktop/tablet como acima. ≤ 640px o cartão em destaque desaparece; o título passa a três linhas (mín. 56px) e a pesquisa ocupa a largura.

**O consumidor dá:** fotografia (pessoa ou paisagem com céu limpo na zona do título), o destino em destaque e a frase de posicionamento.

**Não faças:** texto escuro sobre a fotografia; mais de uma frase de apoio; remover o sombreado.
