# ServiceCard

Cartões grandes dos quatro serviços, que se empilham ao fazer scroll (sticky) na Home.

**Anatomia.** `radius-3xl` 32px, padding `clamp(24px, 3.4vw, 48px)`, grelha de duas colunas (texto | fotografia `radius-xl`). Título `card-title` (80px, 500) com a segunda metade em tom baixo; chips de 13px; parágrafo `body-sm`; botão opcional `sol`.

**Sequência de cores (fixa)**
| Ordem | Serviço | Fundo | Texto | Tom baixo |
|---|---|---|---|---|
| 1 | Voos e bilhetes de avião | `floresta` | `branco` | `texto-suave-floresta` |
| 2 | Alojamento e reservas | `areia` | `floresta` | `texto-suave-areia` |
| 3 | Documentação e requisitos | `sol` | `floresta` | `texto-suave-sol` |
| 4 | Viagens à tua medida | `noite` | `branco` | `texto-suave-noite` |

**Comportamento.** `position: sticky` com `top` 24/48/72/96px — cada cartão para 24px abaixo do anterior, formando uma pilha.

**Responsivo.** Desktop/tablet: duas colunas. ≤ 820px (colunas < 380px) a fotografia passa para baixo do texto; a pilha mantém-se.

**O consumidor dá:** título em duas partes, 3–4 chips, uma frase, fotografia e (no último) o CTA.

**Não faças:** mudar a ordem das cores; mais de quatro cartões na pilha.
