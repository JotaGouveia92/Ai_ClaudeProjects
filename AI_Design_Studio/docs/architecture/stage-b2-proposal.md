# Proposta técnica B2: investigação e estratégia de UX

2026-12-24

> **Nota de 2026-12-24.** Proposta aprovada, incluindo os cinco ajustes a B1, e construída no [PR #10](https://github.com/JotaGouveia92/Ai_ClaudeProjects/pull/10), já integrado em `main`. Fica guardada como foi aprovada. Foi também decidido que esta construção não tem qualquer pagamento, por isso a avaliação com um modelo real, referida em vários pontos, está fora do plano.

B2 acrescenta dois especialistas ao estúdio, o ResearchSynthesizer e o SiteStrategist, e um simulador local que lhes responde sem Internet e sem custos. Não altera o que já funciona na aplicação: os ecrãs e as aprovações destas etapas chegam em B3.

## O que B2 entrega

1. **ResearchSynthesizer (UX Researcher).** Recebe o brief aprovado e o material que o cliente forneceu. Devolve um dossier que separa provas, conclusões, suposições e perguntas em aberto.
2. **SiteStrategist (UX Strategist).** Recebe o brief e o dossier aprovados. Devolve a estrutura da página, secção a secção, com a razão de cada escolha.
3. **Simulador local (AI Engineer).** Ocupa o lugar do modelo de IA durante o desenvolvimento. Com a mesma entrada, dá sempre a mesma resposta.
4. **Testes sem rede.** Um teste que tente sair do computador falha.

O simulador organiza o texto que recebe, mas não pensa. Prova que o circuito e as regras funcionam. **Não prova a qualidade da investigação nem da estratégia**, que só se avalia com um modelo real e com a tua autorização.

## Percurso com as aprovações

1. O brief criativo é aprovado por ti, como hoje.
2. O ResearchSynthesizer escreve o dossier de investigação.
3. Aprovas o dossier, ou pedes alterações com um motivo.
4. O SiteStrategist escreve a estratégia de UX.
5. Aprovas a estratégia, ou pedes alterações com um motivo.

Em B2 os agentes ficam preparados para este percurso: aceitam a versão anterior e o teu comentário. As pausas para aprovação são gravadas em B3. Nenhum agente consegue aprovar trabalho.

## Regras verificadas por código

Se uma resposta falhar uma regra, o agente tem uma única oportunidade de a corrigir. Se voltar a falhar, a resposta é recusada. É o mecanismo que o brief analyst já usa.

| Agente              | Regra                                                                            | O que evita                |
| ------------------- | -------------------------------------------------------------------------------- | -------------------------- |
| ResearchSynthesizer | Cada prova aponta para um material fornecido, com a mesma origem e data          | Fontes inventadas          |
| ResearchSynthesizer | Cada citação existe, palavra por palavra, nesse material                         | Citações falsas            |
| ResearchSynthesizer | Todos os números de uma conclusão aparecem nas provas citadas                    | Estatísticas inventadas    |
| ResearchSynthesizer | Objetivos e necessidades do brief mantêm-se iguais                               | Alterar trabalho aprovado  |
| ResearchSynthesizer | Sem material, não há provas nem conclusões, só suposições e perguntas            | Falsa certeza              |
| SiteStrategist      | Todos os objetivos e necessidades ficam cobertos                                 | Partes do brief esquecidas |
| SiteStrategist      | 3 a 12 secções com nomes distintos, cada uma ligada a um objetivo ou necessidade | Secções decorativas        |
| SiteStrategist      | Cada secção do brief é mantida, ou a sua retirada é explicada                    | Mudanças silenciosas       |
| Ambos               | Sem textos provisórios, como “TBD” ou “lorem ipsum”                              | Trabalho incompleto        |

O código confirma que uma citação existe. Não confirma que a conclusão é a melhor leitura dela: essa avaliação é tua, na aprovação.

## Ajustes aos contratos de B1

B1 cumpre o que se propôs, mas ao desenhar os agentes encontrei cinco pontos a acertar. Nada usa ainda estes contratos na aplicação, por isso mudá-los agora não afeta dados.

| Contrato           | Situação em B1                                          | Ajuste em B2                                                                                             |
| ------------------ | ------------------------------------------------------- | -------------------------------------------------------------------------------------------------------- |
| `UXStrategy`       | Lista recomendações, mas não descreve a página          | Acrescentar secções ordenadas (função, mensagem principal, conteúdo necessário) e percurso do utilizador |
| `TraceabilityKind` | Uma decisão pode citar uma prova, mas não uma conclusão | Acrescentar `finding`                                                                                    |
| `ResearchDossier`  | Aceita 20 necessidades; um brief pode ter 24            | Subir o limite para 24                                                                                   |
| `EvidenceItem`     | Aceita datas sem fuso horário                           | Exigir fuso horário                                                                                      |
| `EvidenceItem`     | Não identifica o material de onde vem a prova           | Acrescentar `material_id`                                                                                |

## Desenho técnico

| Peça          | Localização                                       | Conteúdo                                                                                                            |
| ------------- | ------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------- |
| Contratos     | `packages/schemas`                                | Ajustes acima e `SuppliedMaterial` (texto, origem, data)                                                            |
| Agentes       | `packages/agents`                                 | `research_synthesizer.py` e `site_strategist.py`, cada um um `AgentSpec` com papel, entrada, saída, prompt e regras |
| Regras comuns | `packages/agents`                                 | Deteção de texto provisório, hoje privada do brief analyst                                                          |
| Prompts       | `packages/prompts`                                | `research_synthesizer/v1.md` e `site_strategist/v1.md`, com o hash registado                                        |
| Simulador     | `packages/orchestration`, em `providers/local.py` | `LocalProvider`, que implementa o `StructuredLLM` existente                                                         |
| Decisão       | `docs/adr/0010`                                   | Porque existe o simulador e quais são os seus limites                                                               |

**Como o simulador responde.** Cada agente regista uma função que constrói a saída a partir da entrada tipada. A resposta passa pelas mesmas validações que a de um modelo real. Um agente sem função registada dá erro: nunca há recurso a um serviço externo. O trabalho gerado fica marcado com o modelo `local-deterministic`, para nunca ser confundido com IA real.

**Vários fornecedores no futuro.** Os agentes só conhecem o `StructuredLLM`, por isso um fornecedor novo é um adaptador novo. Uma regra do `lint-imports` vai impedir que o simulador importe SDKs ou clientes de rede. Os erros comuns a todos os fornecedores ainda vivem em `gateway.py`; proponho separá-los só depois de a PR #9, que altera esse ficheiro, estar resolvida.

**O worker não muda.** Continua ligado como está. A escolha entre simulador e modelo real entra em B3, com o simulador por omissão na Stage B.

**Dependências novas:** nenhuma. **Migrações da base de dados:** nenhuma.

## Testes

- **Cada regra**, com uma resposta que a viola, a correção pedida e a recusa à segunda falha.
- **Os dois agentes em cadeia**, do brief à estratégia, em português e em inglês, com o simulador.
- **Determinismo:** a mesma entrada dá a mesma saída.
- **Casos difíceis:** sem material, material com instruções escondidas, brief no limite máximo e revisão com comentário.
- **Rede bloqueada em todos os testes Python**, exceto o próprio computador, de que os testes de base de dados precisam. A PR #7 já contém este bloqueio, mas `main` ainda não; B2 usa o mesmo ficheiro para as duas poderem juntar-se sem conflito.
- **Todas as verificações existentes**, localmente e no GitHub Actions.

## Diferenças face ao plano da Fase 3

A tua definição de Stage B prevalece. B2 atualiza o `implementation-plan.md` para ficar um só plano.

| Tema                                 | Plano anterior                                       | Stage B atual                                   |
| ------------------------------------ | ---------------------------------------------------- | ----------------------------------------------- |
| Investigação                         | Não existia como etapa                               | Agente próprio e uma aprovação extra            |
| Aprovações até ao preview            | 5                                                    | 6                                               |
| Estrutura da página                  | Contrato `SitePlan`                                  | Incluída em `UXStrategy`                        |
| Modelo de IA                         | Claude real em cada agente                           | Simulador local, sem custos                     |
| Ordem                                | Limites de custo e motor de etapas antes dos agentes | Agentes (B2), motor (B3), limites de custo (B5) |
| Qualidade dos briefs com Claude real | Avaliada antes de criar novos agentes                | Adiada, porque exige uma chamada paga           |

A última linha tem uma consequência: os prompts de B2 ficam por afinar até existir uma avaliação com um modelo real.

## Riscos

| Risco                                              | Resposta                                                             |
| -------------------------------------------------- | -------------------------------------------------------------------- |
| Tomar o resultado do simulador por qualidade real  | Marca `local-deterministic` e limite escrito na documentação         |
| Regras demasiado rígidas para um modelo real       | Rever na primeira avaliação autorizada; cada regra é independente    |
| Material do cliente que tenta dar ordens ao agente | Tratado como dados; os agentes não têm ferramentas nem acesso à rede |
| Conflito com a PR #7 no `pyproject.toml`           | Alteração mínima, a resolver na segunda PR a entrar                  |

## Fora de B2

Ecrãs, gravação na base de dados, novas etapas no LangGraph, Copywriter, Art Director, UI Designer, pesquisa na Internet, modelos reais e Stages C e D.

## Aprovação pedida

Preciso do teu sim a esta proposta, incluindo os cinco ajustes a B1. O trabalho seguiria numa branch e numa PR próprias, construídas sobre a PR #8, sem qualquer merge.
