# Proposta B3: percurso com aprovações

2026-12-24

> **Nota de 2026-12-24.** B3.1 foi aprovada e está em construção. Na decisão sobre os momentos de aprovação, foi escolhida a opção **Todas as etapas**. B3.2 ainda não foi aprovada. Foi também decidido que esta construção não tem qualquer pagamento, por isso a avaliação com um modelo real está fora do plano.

B3 põe a equipa a trabalhar dentro da aplicação: cada especialista entrega, tu aprovas ou pedes alterações, e só depois começa o seguinte. Proponho fazê-lo em duas partes, começando pelas etapas 1 a 3, que serão as primeiras visíveis no ecrã.

## Porquê em duas partes

O plano atual junta em B3 o percurso e três especialistas novos. É muito para avaliar de uma vez.

| Parte                | Etapas da tua estrutura                             | O que passas a ver                                         |
| -------------------- | --------------------------------------------------- | ---------------------------------------------------------- |
| **B3.1**             | 1 Product Manager, 2 UX Researcher, 3 UX Strategist | Brief, investigação e estratégia, com aprovação de cada um |
| **B3.2**             | 4 Copywriter, 5 Art Director                        | Textos por secção e direção visual do projeto              |
| **B4** (já prevista) | 6 UI Designer / Design System Designer              | Componentes, layout e preview responsivo                   |

O UI Designer passa de B3 para B4, porque só pode compor páginas com componentes que B4 vai criar. As etapas 7 e 8 continuam na Fase 4.

## Como funciona B3.1

1. Descreves o projeto e, se quiseres, juntas material: notas de entrevistas, comentários de clientes ou documentos em texto.
2. O brief criativo é escrito. Aprovas ou pedes alterações.
3. O dossier de investigação é escrito a partir do brief aprovado e do material. Aprovas ou pedes alterações.
4. A estratégia da página é escrita a partir do brief e do dossier aprovados. Aprovas ou pedes alterações.

Pedir alterações exige um motivo, e cada etapa pode ser revista até três vezes, como hoje. O trabalho aprovado nunca é alterado: uma mudança cria sempre uma versão nova.

Enquanto o simulador estiver ativo, cada entrega mostra o aviso **“Conteúdo simulado”**, para não ser confundida com trabalho de um modelo real.

## A tua decisão: que momentos aprovas

| Opção                             | Aprovações até ao preview                                  | Vantagem                                            | Custo para ti                                  |
| --------------------------------- | ---------------------------------------------------------- | --------------------------------------------------- | ---------------------------------------------- |
| **Todas as etapas** (recomendada) | 6: brief, investigação, estratégia, textos, visual, layout | Um erro é apanhado antes de passar à etapa seguinte | Mais pausas                                    |
| **Só os momentos principais**     | 4: brief, estratégia, visual, layout                       | Mais rápido                                         | Investigação e textos seguem sem a tua revisão |

Recomendo aprovar todas as etapas até a qualidade ter sido avaliada com um modelo real. Reduzir depois é uma mudança simples; descobrir tarde um erro na investigação obriga a refazer tudo o que vem a seguir.

## Âmbito do projeto na etapa 1

Na tua estrutura, o Product Manager define objetivo e âmbito. O brief atual cobre o objetivo e as secções, mas não o que fica de fora. B3.1 acrescenta dois campos opcionais ao formulário: **prazo** e **fora do âmbito**. O orçamento fica para mais tarde, por ser informação comercial que nenhum especialista usa ainda.

## Desenho técnico

| Peça                   | Alteração                                                                                                                              |
| ---------------------- | -------------------------------------------------------------------------------------------------------------------------------------- |
| Percurso (LangGraph)   | Três passos iguais para cada especialista: confirmar entradas, gerar, esperar decisão. O estado guarda só identificadores e contadores |
| Percurso antigo        | Mantém o seu nome, para que os trabalhos em pausa terminem como começaram                                                              |
| Base de dados          | Uma migração: material do projeto, e registo de que versões aprovadas deram origem a cada entrega. Ambas isoladas por organização      |
| Entregas               | O mesmo registo versionado passa a aceitar brief, dossier e estratégia                                                                 |
| Trabalho desatualizado | Se um brief aprovado mudar, as etapas seguintes ficam assinaladas. Nada é reescrito em silêncio                                        |
| Fornecedor de IA       | Nova definição no worker, com o simulador por omissão em desenvolvimento. Um modelo real tem de ser escolhido de propósito             |
| Simulador              | Passa também a responder pelo brief analyst                                                                                            |
| Ecrãs                  | Revisão do dossier, revisão da estratégia, envio de material e indicação da etapa atual                                                |

**Dependências novas:** nenhuma. **Custos:** nenhuns.

## Como confirmamos que funciona

- Teste no browser do percurso completo, em português e inglês, com um pedido de alterações pelo meio.
- Paragem e recomeço do worker em cada etapa, sem trabalho duplicado.
- Uma organização não consegue ver material nem entregas de outra.
- Nenhum agente consegue aprovar trabalho, e uma etapa não começa sem a aprovação anterior.
- Nenhuma chamada a serviços externos.

No fim entrego-te **imagens de cada ecrã** do percurso, para avaliares a experiência sem instalares nada.

## Riscos

| Risco                                 | Resposta                                                                                                                    |
| ------------------------------------- | --------------------------------------------------------------------------------------------------------------------------- |
| O conteúdo simulado parece fraco      | É esperado e está assinalado. Avalia o percurso e os ecrãs, não os textos                                                   |
| A mudança afeta trabalhos já em curso | O percurso antigo continua disponível, com testes próprios                                                                  |
| Material com dados pessoais           | Só dados inventados durante o desenvolvimento. A eliminação de dados de clientes continua por fazer antes de clientes reais |

## Fora de B3.1

Copywriter, Art Director, UI Designer, preview, limites de custo, modelos reais, pesquisa na Internet e Stages C e D.
