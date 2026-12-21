# Button

Botão em pílula da CAYA, em cinco variantes: primário Floresta, contorno, Sol, Areia com seta e com círculo de seta.

**Variantes**
| Classe | Uso | Cores |
|---|---|---|
| `caya-btn--primary` | Ação principal de uma linha ou formulário (“Reservar”, “Enviar pedido”) | `floresta` + texto `branco` |
| `caya-btn--outline` | Ação secundária ao lado da primária (“Saber mais”, “Ver todas as viagens”) | contorno 1.5px `floresta` |
| `caya-btn--sol` | A chamada mais forte de um bloco escuro ou de foto (“Pedir viagem à medida”, “Começar”) | `sol` + texto `floresta` |
| `caya-btn--areia caya-btn--arrow` | CTA do header (“Planeia a tua viagem”) | `areia`, círculo `papel` |
| `caya-btn--primary caya-btn--arrow` | CTA de blocos (“Pedir proposta”) | `floresta`, círculo `sol` |

**Medidas.** Altura ≈46px (padding 13px 22px, texto `ui` 15px/600); grande `caya-btn--lg` 60px a 17px; `radius-pill`. O círculo da seta tem 40px (34px na versão Areia) e desliza 4px ao passar o rato.

**O que o consumidor dá:** o rótulo (verbo + objeto, em português de Portugal, tratamento por “tu”), o destino (`href`) e, se usar seta, o `→` dentro de `caya-btn__arrow`.

**Responsivo.** Igual em desktop, tablet e mobile; a única alteração é no header ≤560px, onde o botão Areia perde a seta e passa a 14px.

**Faz:** uma só ação `sol` ou `primary` por bloco. **Não faças:** texto branco sobre `sol` num botão (1.9:1); sombras em botões.
