# Fase 3, Stage A: relatório final

2026-12-24

> **Nota de 2026-12-24, posterior ao relatório.** Foi decidido que esta construção não tem qualquer pagamento. A execução real com o Claude, os custos estimados e os passos 2 a 4 do fim deste relatório estão fora do plano. O PR #7 continua aberto. A sua revisão encontrou uma imprecisão no limite de gastos do comando, a corrigir antes de qualquer execução real.
>
> O Stage B foi depois autorizado com outro âmbito, sobre um simulador local gratuito: ver [Stage B](../architecture/stage-b-ux-design-intelligence.md). Os Stages C e D continuam sem autorização.

O Stage A está implementado em dois pull requests. O PR #6 está integrado em `main` desde 24 de dezembro e o PR #7 continua aberto, à espera de aprovação. Não houve nenhuma chamada real à Anthropic, por isso a qualidade do Claude continua por avaliar.

## Estado do main

- **PR #2 e PR #3:** estão os dois integrados em `main` desde 23 de dezembro.
- **Proteções:** `main` está protegido desde 24 de dezembro, antes do merge do PR #6. A regra exige um pull request e a verificação “AI Design Studio checks”, e impede apagar o branch ou reescrever o histórico.
- **Segredos:** o GitHub já bloqueia o envio de chaves que reconhece.

## Documentos no repositório

Os dois documentos da Fase 3 são o [relatório da fundação](foundation-completion-report.md) e a [proposta da Fase 3](../architecture/phase-3-real-ai-engine.md).

## Alterações

| Pull request                                                              | O que faz                                                                                            | Branch                          |
| ------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------- | ------------------------------- |
| [#6 Correções](https://github.com/JotaGouveia92/Ai_ClaudeProjects/pull/6) | As duas correções do relatório, tentativas, recusas, configuração mais estrita e numeração das fases | `claude/stage-a-gateway-fixes`  |
| [#7 Avaliação](https://github.com/JotaGouveia92/Ai_ClaudeProjects/pull/7) | 20 briefs inventados, pontuação e um comando protegido contra gastos                                 | `claude/stage-a-evaluation-set` |

O PR #7 continua a poder ser integrado sem conflitos, agora que o PR #6 já está em `main`.

### PR #6

- **Resposta acima dos limites:** volta ao agente uma única vez, com o campo, o limite e o tamanho atual. Se a segunda também falhar, a execução para.
- **Chave Anthropic ausente:** a execução para de imediato e a página do projeto explica porquê. Antes, repetia quatro vezes em silêncio.
- **Falhas do serviço:** no máximo 4 pedidos por resposta, em vez de 12. O tempo de espera pedido pela Anthropic é respeitado até uma hora.
- **Limite de gastos atingido na Anthropic:** para com uma razão própria, sem repetir.
- **Recusas:** a categoria fica no histórico, sem texto do cliente.
- **Configuração:** fora de desenvolvimento, só é aceite uma chave própria e o endereço oficial. Um erro de configuração já não mostra chaves nem palavras-passe.

**Uma diferença face à proposta:** estava prevista uma repetição dentro de cada tentativa e ficou nenhuma. Duplicava os pedidos e prendia o worker durante a espera. Em troca, uma falha de rede breve passa a custar 15 segundos.

### PR #7

- **Os briefs:** 10 em português de Portugal e 10 em inglês. Incluem pouca informação, texto muito longo, objetivos em conflito, profissões reguladas, um pedido de testemunhos falsos e duas tentativas de dar instruções ao agente.
- **O código verifica:** regras do agente, língua, factos do cliente, números inventados, conteúdo proibido e perguntas em falta.
- **Uma pessoa pontua:** cada brief aparece ao lado do pedido original, com cinco perguntas de 1 a 5.
- **Custo e velocidade:** cada brief fica com o custo e o tempo, e o resumo mostra o custo total, o tempo típico e o mais lento.
- **Proteção contra gastos:** sem `--live` nada é enviado. Com ele, o comando recusa se a chave ou o limite de gastos definido na Anthropic não estiverem configurados. A execução para antes de uma chamada que possa passar o limite, e nunca corre no GitHub.

As funcionalidades aprovadas não mudaram: fluxo de aprovação, proteção do trabalho aprovado, isolamento entre organizações, prompt e base de dados. Não há migrações.

## Testes

| Conjunto                         | Testes Python | Resultado    |
| -------------------------------- | ------------- | ------------ |
| `main`, antes do Stage A         | 162           | Todos passam |
| PR #6                            | 208           | Todos passam |
| PR #7                            | 205           | Todos passam |
| Os dois juntos, numa cópia local | 251           | Todos passam |

**Os 191 testes que já existiam continuam a passar.** Os 162 de Python correram na versão original, sem alterações, contra o código de cada pull request. Os 27 da web correram da mesma forma contra o PR #6; o PR #7 não toca na web. Os 2 no navegador não foram alterados e passaram no GitHub nos dois pull requests.

Todos correram em PostgreSQL real, sem testes ignorados. Lint, formatação, tipos e limites entre módulos também passam. As respostas do Claude são simuladas em todos eles.

O PR #7 também bloqueia a internet em todos os testes Python. Um teste que se esqueça de simular o Claude falha, em vez de gastar dinheiro.

## Custos estimados

Até agora não houve custos de API. As estimativas assumem 6.000 tokens de entrada e 6.000 de saída por chamada, em Claude Opus 5.6 (4 USD e 20 USD por milhão). A primeira execução real substitui estes números.

| Execução                                      | Estimativa                            |
| --------------------------------------------- | ------------------------------------- |
| Um brief, para confirmar que a chave funciona | 0,14 USD                              |
| Os 20 briefs                                  | 2,88 USD                              |
| Os 20 briefs, se todos precisarem de correção | 5,76 USD, mas para no limite de 5 USD |

## Riscos

| Risco                                                            | O que fazer                                                                                                                                   |
| ---------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------- |
| Os briefs reais podem ser mais fracos do que os simulados        | Avaliar antes do Stage B e melhorar o prompt, se for preciso                                                                                  |
| As verificações automáticas comparam palavras e podem enganar-se | Tratá-las como “ler este brief”, não como veredicto                                                                                           |
| Uma só execução é uma amostra                                    | Repetir depois de cada mudança de prompt ou de modelo                                                                                         |
| O limite de 5 USD depende do nosso código                        | Definir primeiro o limite na Anthropic. O comando exige que o valor esteja escrito na configuração, mas não consegue confirmá-lo na Anthropic |
| A Anthropic guarda os pedidos ao Opus 5.6 durante 30 dias        | Usar só briefs inventados                                                                                                                     |

## Próximos passos

1. Rever e aprovar, ou não, o [PR #7](https://github.com/JotaGouveia92/Ai_ClaudeProjects/pull/7).
2. Criar uma chave Anthropic com limite de gastos, guardada só em `apps/worker/.env`, com o valor do limite em `ANTHROPIC_SPEND_LIMIT_USD`.
3. Autorizar a execução real. Primeiro um brief, com `uv run studio-eval --live --case pt-bakery`, e depois os 20, com `uv run studio-eval --live`.
4. Ler e pontuar os briefs, e decidir se o Stage B avança. Os Stages B, C e D continuam sem autorização.
