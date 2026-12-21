# MenuPanel

Painel que abre a partir do botão Menu, com as quatro páginas em letra condensada e os contactos em baixo.

**Anatomia.** Cartão `floresta`, `radius-xl` 24px, `shadow-float`, largura `min(380px, 100vw − 40px)`, ancorado 4px abaixo do header à direita. Links no estilo `menu-link` (38px, 700, `font-stretch: 75%`) com seta `sol`; a página atual tem fundo `papel` a 8%. Rodapé com telefone e e-mail em `texto-menu`.

**Comportamento.** O botão alterna entre “Menu” e “Fechar” e expõe `aria-expanded`/`aria-controls`. Entra com fade e 8px de deslize (320ms). Em todas as larguras; abaixo de 900px é a única navegação.

**O consumidor dá:** a página atual e o estado aberto/fechado.

**Não faças:** juntar mais links do que os da navbar; usar o painel como formulário.
