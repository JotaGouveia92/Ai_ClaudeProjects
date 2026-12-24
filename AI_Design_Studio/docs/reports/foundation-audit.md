# Auditoria técnica: fundação do AI Design Studio

2026-12-23, commit `e5fa5d5`

> **Nota de 2026-12-24.** Este relatório descreve o estado em 2026-12-23, antes das correções. As fases 1 e 2 do plano foram aprovadas e integradas em `main` com o [PR #2](https://github.com/JotaGouveia92/Ai_ClaudeProjects/pull/2), o que resolveu C1, A1, A2 e A3. O trabalho aprovado ganhou mais proteção com o [PR #3](https://github.com/JotaGouveia92/Ai_ClaudeProjects/pull/3), e `main` está protegido desde 2026-12-24 (A4). As fases 3 e 4 não foram aprovadas.
>
> Foi decidido em 2026-12-24 que esta construção não tem qualquer pagamento. O teste com o Claude real e os serviços pagos aqui recomendados estão, por isso, fora do plano.
>
> O repositório é público, por isso os detalhes de segurança ainda por resolver foram resumidos ou retirados desta cópia.

## Resumo

A fundação funciona e o isolamento entre organizações resistiu a todos os testes, mas não deve receber novos agentes antes de se corrigir um erro no passo de aprovação. Esse erro (C1) permite aprovar uma versão do briefing diferente da que está no ecrã.

Há ainda seis problemas de prioridade alta. Quatro afetam custos, dados de clientes ou a proteção do `main`; os outros dois são a falta de uma forma de apagar dados e de um teste com o Claude real.

A auditoria incidiu sobre o branch `claude/ai-design-studio-foundation`, commit `e5fa5d5`, cujo conteúdo é igual ao do `main`. Os testes correram numa cópia isolada, com um Supabase local. Nenhum código nem configuração do projeto foi alterado.

Prioridades: **P0** corrigir já · **P1** antes de novos agentes ou de dados reais · **P2** antes de utilizadores externos · **P3** melhoria.

## Implemented and working

Tudo o que está nesta tabela foi executado, não apenas lido.

| Área           | O que foi confirmado                                                                                                                                                                                         |
| -------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Estrutura      | Monorepo com `apps/` (web, api, worker) e `packages/`. As 4 regras de dependência entre módulos passam.                                                                                                      |
| Frontend       | Compila e corre. Login por email, criação de organização e projeto, briefing, pedido de alterações e aprovação funcionam no Chrome. A página do projeto não transborda a 375 px.                             |
| Backend        | API e worker arrancam. As três imagens Docker constroem; as da web e da API arrancam em modo só de leitura. A imagem da API não contém o SDK da Anthropic.                                                   |
| Base de dados  | A migração aplica-se num Supabase local real (PostgreSQL 17). API e worker ligam-se com funções restritas, sem poder contornar o RLS.                                                                        |
| Autenticação   | Links de login reais, tokens ES256 e cookies HttpOnly. Tokens expirados, forjados ou de outro emissor são recusados.                                                                                         |
| Isolamento     | Outro utilizador autenticado recebe 404 na organização e no projeto. A Data API do Supabase recusa o schema `studio`. Os ataques diretos à base de dados falham.                                             |
| Testes         | 75 de 75 testes Python passam contra PostgreSQL real, com 95% de cobertura nos ficheiros carregados. Passam também 5 testes web e 16 do design system.                                                       |
| Qualidade      | Lint, formatação, tipos estritos, contratos gerados e build passam. Não há vulnerabilidades conhecidas nas dependências.                                                                                     |
| LangGraph      | O estado fica em PostgreSQL. Uma aprovação feita com o worker terminado à força foi retomada quando ele voltou.                                                                                              |
| Secrets        | Não há chaves no histórico do Git; as duas ocorrências são valores fictícios de teste. Os `.env` estão ignorados e os 18 ficheiros enviados ao browser não têm secrets. O GitHub bloqueia pushes com chaves. |
| GitHub Actions | Correu duas vezes, no pull request #1 e no `main`, ambas com sucesso.                                                                                                                                        |
| Documentação   | `CLAUDE.md`, README, arquitetura, 6 decisões e plano existem e correspondem ao código, salvo as divergências indicadas abaixo.                                                                               |

## Implemented but not verified

| Prioridade | O que falta verificar                                                                                                             | Ficheiro ou módulo                                |
| ---------- | --------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------- |
| P1         | Chamada real ao Claude: aceitação do pedido, qualidade, custo e tempo. O formato do pedido corresponde à documentação consultada. | `packages/orchestration/.../gateway.py`           |
| P2         | Supabase alojado: ligação, pooler, emails e configuração de login. Só foi testado localmente.                                     | `infrastructure/supabase/`, `apps/*/.env.example` |
| P2         | Os três contentores juntos com o `compose.yaml`. Só foram construídos; web e API arrancaram em separado.                          | `infrastructure/docker/compose.yaml`              |
| P3         | Envio de traces para um coletor OpenTelemetry.                                                                                    | `packages/observability`                          |
| P3         | Recusas de segurança reais e a troca automática para outro modelo.                                                                | `packages/orchestration/.../gateway.py`           |

## Mocked functionality

Não há respostas simuladas no código de produção: sem chave Anthropic, o worker não produz briefings. As simulações existem só nos testes.

| Prioridade | O que é simulado                                       | Onde                                           |
| ---------- | ------------------------------------------------------ | ---------------------------------------------- |
| P1         | Respostas do Claude nos testes do fluxo (`FakeLLM`)    | `tests/test_run_lifecycle.py`                  |
| P2         | Servidor HTTP da Anthropic, com o SDK verdadeiro       | `packages/orchestration/tests/test_gateway.py` |
| P2         | Tabela `auth.users` do Supabase, com uma versão mínima | `tests/conftest.py`                            |
| P2         | Chaves públicas de autenticação                        | `apps/api/tests/test_http_security.py`         |

Nesta auditoria, as respostas do Claude também foram simuladas, por um servidor local temporário fora do repositório.

## Missing functionality

| Prioridade | Em falta                                                                                                              | Ficheiro ou módulo                       | Previsto no plano |
| ---------- | --------------------------------------------------------------------------------------------------------------------- | ---------------------------------------- | ----------------- |
| P1         | Apagar os dados de um cliente a pedido. A base de dados bloqueia a eliminação de versões.                             | `infrastructure/supabase/migrations`     | Fase 5            |
| P2         | Convidar membros e gerir funções. Os papéis admin, editor e viewer existem, mas a aplicação não os consegue atribuir. | `apps/api`, `apps/web`                   | Fase 2            |
| P2         | Limites de utilização mais apertados.                                                                                 | Plataforma                               | Fase 5            |
| P2         | Testes automáticos de browser e construção das imagens Docker no GitHub.                                              | `.github/workflows/ai-design-studio.yml` | Não               |
| P2         | Cancelar uma execução.                                                                                                | `apps/api`, `packages/workflows`         | Fase 2            |
| P2         | Alojamento e ambiente de staging.                                                                                     | `infrastructure/`                        | Decisão pendente  |
| P3         | Iniciar um novo briefing num projeto já aprovado.                                                                     | `apps/web/.../[projectId]/page.tsx`      | Não               |
| P3         | Integração com o Figma. Hoje existe só o ficheiro de tokens.                                                          | `packages/design-system`                 | Fase 3            |
| P3         | Os restantes agentes. Existe apenas o `brief_analyst`, como pediste.                                                  | `packages/agents`                        | Fases 2 a 4       |

## Critical issues

### C1. O ecrã pode aprovar uma versão diferente da que mostra (P0)

**Ficheiro:** `apps/web/src/app/studio/[orgId]/[projectId]/page.tsx`

A página mostra a versão mais recente do projeto, mas o botão aprova a da execução mais recente. Com dois briefings em curso no mesmo projeto, as duas podem não coincidir.

No teste, o ecrã mostrava a versão 3 e o clique aprovou a versão 2. A versão 3 continuou à espera de aprovação, mas deixou de ter botão. Basta abrir o projeto em dois separadores e enviar um briefing em cada um. A versão aprovada fica bloqueada, por isso o erro não se desfaz.

### Problemas de prioridade alta

| N.º | Prioridade | Problema                                                                                                                                                                                                                        | Ficheiro ou módulo                                                     |
| --- | ---------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------- |
| A1  | P1         | **Custo sem teto por pessoa.** O número de organizações por conta não tinha limite, e cada uma tem o seu próprio limite mensal de utilização. Sem exposição, porque nada está publicado.                                        | `migrations/20261223000001_foundation.sql` (`create_organization`)     |
| A2  | P1         | **Comentários do cliente fora da zona protegida.** O texto de «pedir alterações» fica nas tabelas do LangGraph, que não têm RLS nem organização. Só o worker lhes acede, mas a arquitetura afirma que lá só há identificadores. | `packages/workflows/.../landing_page.py`, `docs/architecture.md`       |
| A3  | P1         | **Um carácter nulo repete chamadas pagas.** Se a resposta do Claude o incluir, a gravação falha e a chamada repete-se até 4 vezes. No texto do utilizador, causa um erro 500.                                                   | `packages/schemas/.../base.py`, `packages/orchestration/.../runner.py` |
| A4  | P1         | **`main` sem proteção.** O pull request #1 foi integrado cerca de 50 segundos antes de as verificações terminarem. Desta vez passaram.                                                                                          | Definições do GitHub                                                   |
| A5  | P1         | **Sem forma de apagar dados de clientes** e **sem teste com o Claude real**, descritos nas secções anteriores.                                                                                                                  | Ver acima                                                              |

### Problemas de prioridade média e baixa

| N.º    | Prioridade | Problema                                                                                                                                                      | Ficheiro ou módulo                             |
| ------ | ---------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------- |
| M1     | P2         | Apagar a conta do único dono deixa a organização sem ninguém.                                                                                                 | `migrations/...foundation.sql` (`memberships`) |
| M2     | P2         | Dois workers a arrancar juntos numa base nova: um falha sempre (6 em 6). O reinício automático deve resolver.                                                 | `apps/worker/.../main.py`                      |
| M3, M4 | P2         | Definições de ligação e de chaves pouco estritas para um sistema alojado. Detalhes retirados desta cópia pública.                                             | Configuração                                   |
| M5     | P2         | O repositório é público e não tem licença nem aviso de propriedade. Foi uma escolha consciente; fica registado porque o projeto é descrito como proprietário. | Repositório                                    |
| M6     | P3         | Há definições de segurança do repositório por completar.                                                                                                      | Definições do GitHub                           |

## Recommended next steps

1. Aprovar a fase 1 do plano abaixo, que resolve o erro de aprovação e os problemas altos no código.
2. Criar um projeto Supabase e uma chave Anthropic com limite de gastos. As chaves vão para os ficheiros `.env`, nunca para o chat nem para o repositório.
3. Avaliar respostas reais do Claude antes de implementar o segundo agente.

## Proposta de plano de correção

Nada disto foi executado. Cada fase segue num branch próprio, com testes que falham antes da correção e passam depois.

| Fase                       | Correções                                                                                                                                                                                                                                                  | Resolve                 | Concluída quando                                    |
| -------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------- | --------------------------------------------------- |
| 1. Bloqueios               | Mostrar sempre a versão que o botão aprova e todas as aprovações pendentes. Recusar caracteres nulos e não repetir chamadas por erros de dados. Guardar no LangGraph só o identificador da aprovação. Limitar organizações por pessoa, numa nova migração. | C1, A1, A2, A3          | Os quatro cenários têm teste e passam               |
| 2. Proteção do repositório | Exigir verificações antes de integrar no `main`. Completar as definições de segurança do repositório. Juntar ao GitHub Actions o teste de browser e as imagens Docker.                                                                                     | A4, M6                  | Um pull request com falhas não pode ser integrado   |
| 3. Ligação real            | Ligar Supabase alojado e Anthropic. Apertar as definições de ligação e de chaves. Preparar as tabelas do LangGraph antes de arrancar os workers.                                                                                                           | A5 (Claude), M2, M3, M4 | Um briefing real é gerado, revisto e aprovado       |
| 4. Antes de clientes reais | Apagar dados com registo de auditoria. Convites e funções. Impedir organizações sem dono. Limites de utilização.                                                                                                                                           | A5 (dados), M1          | Um pedido de eliminação é cumprido de ponta a ponta |

**O que depende de ti:** aprovar cada fase, as definições do GitHub na fase 2 e as credenciais na fase 3. O limite de organizações por pessoa também precisa de um número; a sugestão é 3.

**Risco principal:** a fase 1 inclui uma migração e altera o estado guardado do LangGraph. Como ainda não há base de dados alojada, este é o momento mais simples para o fazer.
