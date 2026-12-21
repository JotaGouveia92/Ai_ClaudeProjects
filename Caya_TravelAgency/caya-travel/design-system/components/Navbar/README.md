# Navbar

Header de todas as páginas: logótipo à esquerda, navegação em pílula ao centro, CTA e botão de menu à direita.

**Anatomia.** Logótipo (madeira, verde) a `logo-h` 64px · pílula `areia` com padding 6px e links 15px/500 · página atual em `floresta` com texto `branco` e `shadow-pill` · CTA `caya-btn--areia caya-btn--arrow` · botão Menu `floresta`. Altura total `header-h` 84px (10px em cima e em baixo).

**Responsivo**
| Largura | Comportamento |
|---|---|
| Desktop ≥ 1200px | Navbar centrada no ecrã (`position:absolute; left:50%`). |
| Tablet 901–1199px | Navbar no fluxo, encostada aos botões da direita. |
| ≤ 900px | Navbar esconde-se; as páginas abrem pelo botão Menu (ver MenuPanel). |
| Mobile ≤ 560px | Menu vira círculo 46px com ícone hambúrguer (três traços `papel`); CTA perde a seta e passa a 14px. |

**Animação.** Ao mudar de página a pílula verde desliza do separador anterior para o atual (560ms, `cubic-bezier(.22,1,.36,1)`), o texto troca de cor em 350ms, e o conteúdo da página entra com fade + 10px. Sem animação com `prefers-reduced-motion`.

**O consumidor dá:** a página atual (`aria-current="page"`), os quatro destinos (Home, Viagens, Sobre nós, Contactos) e o destino do CTA (Contactos).

**Não faças:** mais de quatro links; trocar a ordem; usar a versão branca do logótipo sobre `papel`.
