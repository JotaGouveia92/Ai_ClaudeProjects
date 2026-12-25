# AI Design Studio

Site de uma página do estúdio, em português e inglês. **AI Design Studio** é um nome provisório.

HTML, CSS e JavaScript simples: basta abrir `index.html` no browser.

| Ficheiro | O que é |
|---|---|
| `index.html` | A página final |
| `source/template.html` | Textos, estilos e scripts |
| `source/wireframes.py` | Os wireframes em SVG, usados no lugar das imagens |
| `source/build.py` | Junta os dois e gera `index.html` |

## Alterar o site

Edita os ficheiros em `source/` e corre, dentro desta pasta:

```bash
python3 source/build.py
```

Não edites `index.html` diretamente, porque é substituído a cada geração.

## Identidade

- **Marca:** um quadrado e um círculo; onde se cruzam, abre-se espaço.
- **Letra:** Host Grotesk, carregada do Google Fonts.
- **Cores:** tinta `#06231b`, verde `#0d3b2f`, névoa `#edf0ea`, rosa `#f6c7d2`, vermelhão `#ff4b1f`.

## Por fazer

- O formulário de briefing ainda não envia nada: prepara o texto para o visitante copiar.
- Falta um menu no topo para larguras até 900 px.
