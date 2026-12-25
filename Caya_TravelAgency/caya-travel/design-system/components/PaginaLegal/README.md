# PaginaLegal

Template das páginas de documentação legal do site: Condições Gerais do Programa de Viagem, Ficha Informativa Normalizada (FIN), Política de Privacidade e Reclamações. Usa sempre o Header e o Footer do site, e o conteúdo é sempre o texto oficial da CAYA.

**Anatomia.**
- **Cabeçalho:** título `h1` (40–80px, 600, `floresta`, no máximo 16 caracteres por linha) com uma linha de metadados por baixo (base legal e "CAYA Travel · RNAVT 13678", 16px, `texto-secundario`). Fecha com uma linha `linha`.
- **Corpo, em duas colunas:**
  - Índice fixo à esquerda (300px, `position: sticky`). Cada entrada tem a marca da secção a `ocre` (a), b)…, I., II.…) e o título a 15px.
  - Texto à direita (no máximo 760px, 17px/1.7). A introdução vai a 19px.
- **Secções:** separadas por uma linha `linha` e 40px de espaço. Cada título `h2` (22–26px, 600, `floresta`) leva a marca original a `ocre`.
- **Listas:** usam as marcas do documento (i., ii., a), 11.1., •) numa coluna fixa de 40px. As subalíneas a) b) c) e os travessões ficam recuados.
- **Links:** sublinhados a 1px. No hover, o sublinhado passa a 2px em `sol`.
- **Fecho:** a data do documento, quando existe.
- **"Outros documentos":** três cartões `areia` com o círculo `floresta` e a seta, que levam aos restantes documentos.

**Responsivo.**
- **Abaixo de 1000px:** passa a uma coluna, e o índice fica num acordeão "Índice" no topo do texto.
- **Abaixo de 640px:** o texto desce para 16px e as subalíneas recuam menos.
- **Documentos curtos:** com menos de 3 secções, não têm índice. A coluna da esquerda fica vazia para manter o alinhamento com os outros documentos.

**Acessibilidade.**
- Um `h1` por página e secções com `aria-labelledby`.
- O índice é um `nav` com o nome "Índice".
- Os links externos abrem num separador novo com `rel="noopener"`.
- Os textos `ocre` usam `#6E5410` (contraste AA sobre `papel`).

**Gerar.** As quatro páginas saem de `legal/gen_legal.py`: o texto vem de `legal/content.py` e o estilo deste template. Para mudar um documento, edita o texto em `content.py` e volta a gerar.

**O consumidor dá:** título, base legal, data, a introdução e as secções no formato (marca, título, texto), sempre com o texto oficial da CAYA.
