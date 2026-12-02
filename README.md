# Ilmoitus Lehti

[![Status](https://img.shields.io/badge/status-conceito%20%2F%20concept-8B4513)](#)
[![Licença: GPL-3.0](https://img.shields.io/badge/licen%C3%A7a-GPL--3.0-blue)](LICENSE)
[![Idiomas](https://img.shields.io/badge/idiomas-PT--BR%20%7C%20EN--US-green)](#)

**A research and development project on the discovery of open calls for submission in scholarly journals, starting with Brazilian journals published on Open Journal Systems (OJS).**
*Um projeto de pesquisa e desenvolvimento sobre a descoberta de chamadas abertas para submissão em periódicos científicos, começando pelas revistas brasileiras publicadas no Open Journal Systems (OJS).*

---

## Project Information / Informações do Projeto

**Author / Autoria:** Iara Lima
**Started / Data de início:** 16 July 2026 (16 de julho de 2026)
**Status / Estado:** Concept / Conceito (Research Notebook / Caderno de Pesquisa)
**License / Licença:** GPL-3.0 (code / código). Data and documentation licenses under review / Licenças de dados e documentação em análise.

---

## Vision / Visão

Researchers have no single place to find out **which journals are accepting submissions right now, and until when**. Information about journals exists in directories (like Miguilim or DOAJ), but the temporal layer—thematic calls, special issues, deadlines—is scattered in free-text announcements, PDFs, and mailing lists.

**Ilmoitus Lehti** aims to be a temporal layer, not a directory. It proposes an OJS plugin that acts as a data provider, exposing structured calls that an aggregator can harvest to build a single, static, user-facing page. It informs; it does not intermediate, rank, or publish blacklists.

*Pesquisadores não têm um lugar único para descobrir **quais revistas estão aceitando submissões agora e até quando**. As informações sobre periódicos existem em diretórios (como Miguilim ou DOAJ), mas a camada temporal — chamadas temáticas, números especiais, prazos — está espalhada em anúncios de texto livre, PDFs e listas de e-mail.*

*O **Ilmoitus Lehti** pretende ser uma camada temporal, não um diretório. Propõe um plugin para o OJS que atua como provedor de dados, expondo chamadas estruturadas que um agregador pode coletar para construir uma página única, estática e voltada ao usuário. O projeto informa; não intermedeia, não classifica revistas e não publica listas negras.*

---

## About the name / Sobre o nome

**Ilmoitus** (Finnish) means *announcement, notice, notification*. It is the word for the notices pinned to a board (*ilmoitustaulu*), and its plural, *Ilmoitukset*, is the name of the Announcements module in the Finnish translation of OJS—the module this project builds upon.

**Lehti** (Finnish) means *leaf* and also *periodical, journal, magazine* (*aikakauslehti*: literally "leaf of time").

Together: **notices of the journals**. A board where open calls appear, and from which they disappear when their time is over.

* **Ilmoitus** (finlandês) significa *anúncio, aviso, notificação*. É a palavra para os avisos fixados em um quadro (*ilmoitustaulu*), e seu plural, *Ilmoitukset*, é o nome do módulo de Anúncios na tradução finlandesa do OJS — o módulo no qual este projeto se baseia.*

* **Lehti** (finlandês) significa *folha* e também *periódico, revista* (*aikakauslehti*: literalmente "folha do tempo").*

* *Juntos: **avisos dos periódicos**. Um quadro onde as chamadas abertas aparecem, e de onde desaparecem quando seu tempo acaba.*

---

## Design Principles / Princípios de Design

| Principle / Princípio | Description / Descrição |
|---|---|
| **Layer, not a directory** / *Camada, não um diretório* | Consumes stable data (ISSN, scope) from Miguilim, DOAJ; focuses on the temporal layer (calls, deadlines). / *Consome dados estáveis (ISSN, escopo) do Miguilim, DOAJ; foca na camada temporal (chamadas, prazos).* |
| **Pull, not push** / *Coleta, não envio* | The OJS plugin exposes data; the aggregator harvests it periodically. / *O plugin do OJS expõe dados; o agregador os coleta periodicamente.* |
| **Static first, zero cost** / *Estático primeiro, custo zero* | GitHub Actions, JSON files, static site, client-side search. / *GitHub Actions, arquivos JSON, site estático, busca no navegador.* |
| **Structure at the source** / *Estrutura na fonte* | Editors create structure once via the plugin, enabling sustainable free aggregation. / *Editores criam a estrutura uma vez via plugin, permitindo agregação gratuita e sustentável.* |

---

## Folder Structure / Estrutura de Pastas

| Folder / Pasta | What it holds / O que contém |
|---|---|
| `database/` | Mapping spreadsheets (e-MEC, OJS usage) and raw data. / *Planilhas de mapeamento (e-MEC, uso de OJS) e dados brutos.* |
| `project_diary/` | Research notebook, chronological decisions, and sources. / *Caderno de pesquisa, decisões cronológicas e fontes.* |
| `scripts/` | Python scripts for verification and harvesting. / *Scripts em Python para verificação e coleta.* |
| `.github/` | Funding configuration and repository workflows. / *Configuração de patrocínio e fluxos de trabalho do repositório.* |

---

## Research Roadmap / Roteiro de Pesquisa

- [x] **Stage 0: Concept.** Naming, architecture definition, licensing strategy. / *Conceito. Nomeação, definição de arquitetura, estratégia de licenciamento.*
- [ ] **Stage 1: Study of how calls circulate.** Mapping Brazilian public universities via e-MEC (ongoing). / *Estudo de como as chamadas circulam. Mapeamento de universidades públicas brasileiras via e-MEC (em andamento).*
- [ ] **Stage 2: Study of existing tools.** Directories, recommenders, call-for-papers listings. / *Estudo de ferramentas existentes. Diretórios, recomendadores, listagens de chamadas.*
- [x] **Stage 3: Community engagement.** PKP discussions, Brazilian OJS community. / *Engajamento com a comunidade. Discussões na PKP, comunidade OJS brasileira.*
- [ ] **Stage 4: Build.** Metadata profile, harvester prototype, static site, OJS plugin. / *Construção. Perfil de metadados, protótipo de coletor, site estático, plugin OJS.*

---

## Licenses / Licenças

- **Code / Código:** [GPL-3.0](LICENSE) — aligns with the OJS ecosystem. / *alinhado ao ecossistema do OJS.*
- **Data / Dados:** *To decide / A decidir* (CC0 proposed / proposto).
- **Documentation / Documentação:** *To decide / A decidir* (CC BY 4.0 proposed / proposto).

---

## Notes / Notas

This repository is a research notebook. Ideas, hypotheses and design decisions will change as the project matures.
*Este repositório é um caderno de pesquisa. Ideias, hipóteses e decisões de design mudarão conforme o projeto amadurecer.*

---

Created by Iara Lima. / Criado por Iara Lima.