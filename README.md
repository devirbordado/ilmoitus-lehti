# Ilmoitus Lehti

A research and development project on the discovery of open calls for submission in scholarly journals, starting with Brazilian journals published on Open Journal Systems (OJS).

> Formerly *Index Libris* (working title, July–November 2026).

---

## Project Information

**Author:** Iara Lima
**Started:** 16 July 2026
**Status:** Concept
**Repository:** Private
**License:** GPL-3.0 for code (inherited from OJS). Data and documentation licenses are still open; see [Licensing](#licensing).

---

## Status

**Concept.** No code yet. This repository is a research notebook for ideas, hypotheses and design decisions. There is no deadline: the project is meant to mature over time, through research and community engagement, before anything is built.

---

## The problem

Researchers have no single place to find out **which journals are accepting submissions right now, and until when**.

Information about journals already exists in curated directories. In Brazil, the Miguilim directory (Ibict) registers thousands of journals with their scope, language, fees, open access policy and indexing. What does **not** exist is a structured, cross-journal view of **submission opportunities**: thematic calls, special issues, deadlines, temporary closures. Today that information lives as free text in each journal's *Announcements* page, in PDFs, on social media or in mailing lists. It is scattered, unstructured and has no expiry date that machines can read.

Commercial publishers offer call-for-papers listings and journal finders, but only within their own portfolios. Nothing comparable exists across publishers, and none of these services covers the Brazilian diamond open access ecosystem, which is largely hosted on OJS by public universities.

### Origin

The idea comes from professional experience with public procurement. In that field, notices are aggregated nationally, filtered by region and subject, and disappear from the list when their deadline passes. Calls for submission in science follow a similar flow (publication → open period → deadline → closure). Yet no open equivalent exists for researchers.

---

## Core concept

### A layer, not a directory

The project does **not** aim to rebuild a journal registry. Stable journal data (ISSN, scope, language, fees, indexing) belongs to existing directories such as Miguilim, DOAJ and the ISSN Network, and should be consumed from them, linked by ISSN.

The original contribution is the **temporal layer**: the submission status of each journal over time, and the calls that open and close within it.

| Layer | What it is | Source | Role of this project |
|---|---|---|---|
| Registry | Stable journal data | Miguilim, DOAJ, ISSN | Consume, not duplicate |
| **Calls** | Events with deadlines and a life cycle | OJS announcements, editors, plugin | **Core** |
| Services | Filters, export, calendars, alerts | Built on the layers above | User-facing value |

### Submission status, not only "calls"

Journals follow different models:

1. **Continuous flow only:** always open, no thematic issues, never issues calls.
2. **Continuous flow + occasional calls:** always open, but opens dossiers or special issues with deadlines.
3. **Calls only:** every issue is thematic; submissions open only during calls.
4. **Temporarily closed:** submissions suspended (backlog, recess, editorial transition).

The unit of information is therefore the **submission status of a journal over time**. A thematic call is an event within that status. Continuous flow is a permanent characteristic and belongs to the registry layer, not to the list of time-bound opportunities.

### Levels of confidence

Records should carry their provenance and reliability:

- **Notice:** evidence of an open call, extracted from free-text announcements. Lower confidence.
- **Structured call:** published by the journal in a standardized format (e.g. via the plugin), with a confirmed deadline. Higher confidence.

### What the project is not

- It **informs; it does not intermediate.** No submission services, no ghost-writing, no paid assistance.
- It does **not** rank journals. CAPES discontinued the journal-level Qualis list from the 2025–2028 evaluation cycle onward. Any historical classification shown must be labelled as such, with its period. The project follows the principles of DORA and the Leiden Manifesto.
- It does **not** publish public blacklists of journals.

---

## Design principles

### OJS as the source

OJS already has an **Announcements** module with an optional expiry date: announcements disappear from public view once that date passes. (In the Finnish OJS translation, this module is called *Ilmoitukset*.) What is missing is **semantics**: a standardized "call for submission" type and structured fields such as submission deadline, thematic issue, guest editors, area and accepted languages.

The proposed intervention is an **OJS plugin that extends the existing announcements**, not a change to OJS core. This is still to be verified against the hook and schema architecture of OJS 3.4/3.5.

### Pull, not push

The plugin should act as a **data provider**: it exposes structured calls at a standard endpoint, in the spirit of OAI-PMH. The aggregator then harvests periodically. This choice keeps the aggregator serverless and free to run, and the plugin does not depend on the aggregator being online.

### Structure at the source

Commercial aggregation services in other fields rely on large amounts of invisible processing work (extraction, normalization, manual review). A free, community project cannot sustain that. Structure must be created once, by the editor, at the source. The plugin is not a late-phase extra. It is the condition for a sustainable free version.

### Static first, zero cost

Estimated data volume is small: about 5,000 Brazilian journals (~50 MB) and a few thousand calls per year (~15 MB). Storage is not the constraint. Proposed architecture:

```
OJS portals (plugin exposes structured calls)
        ↓  scheduled harvest (e.g. daily)
CI workflow (GitHub Actions / Forgejo Actions) → normalize → JSON files in repository
        ↓  rebuild on each update
Static site (single page) → search and filters run in the user's browser
```

- Expired calls are excluded at build time, so they disappear automatically.
- Each harvest is a commit, so the full history of calls is preserved and auditable. That history is research data in itself.
- Portability: open formats, mirror on Codeberg, yearly snapshots on Zenodo (DOI), code archived in Software Heritage.

### Interface

- **One page.** A header describing the project, then the list.
- **No login, no accounts, no personal data.**
- **Filters:** area, keywords, language, state (UF), institution, call type, deadline, fees.
- **Saved searches without accounts:** filters encoded in the URL (bookmarkable, always live).
- **Export:** filtered results as a spreadsheet (CSV), with extraction date and source link on each row, since a downloaded file freezes deadlines in time.
- **Calendar and feeds:** `.ics` files and RSS/Atom feeds per area, so deadlines appear in the user's own calendar and update automatically.
- **Short glossary:** continuous flow, dossier, APC, diamond open access, preprint.
- **Health panel:** portals whose last harvest failed.

---

## Research roadmap

The project is meant to grow from research to software, not the other way around.

### Stage 1: Study of how calls circulate (article)
- Map how Brazilian journals announce calls: where (OJS announcements, PDF, social media, mailing lists), how often, and with which elements (deadline, scope, guest editors, language).
- Measure the use of OJS announcement types and expiry dates.
- Measure the proportion of each submission model (continuous / mixed / calls only / temporarily closed) by area.
- Survey the OJS versions running on Brazilian portals, since compatibility determines the plugin strategy.
- Pilot scope: Information Science journals.

### Stage 2: Study of existing tools (article)
- Comparative analysis of directories (Miguilim, Diadorim, DOAJ), journal recommenders (B!SON, publisher journal finders) and call-for-papers listings.
- Document the gap: cross-publisher, open, time-bound information on submission opportunities.

### Stage 3: Community engagement
- Follow and take part in PKP discussions (Community Forum, GitHub).
- Map the Brazilian OJS community: portal managers, Ibict, ABEC.
- Present the idea only after being part of the conversation.

### Stage 4: Build
- [ ] Metadata application profile for "call for submission" (check schema.org and PKP vocabularies before creating new fields)
- [ ] Prototype harvester for existing OJS announcements (pilot area)
- [ ] Single-page static site with filters, export, URL-encoded searches, `.ics` and feeds
- [ ] OJS plugin (data provider) implementing the profile
- [ ] Portal-level adoption (one installation covers many journals)

### Later horizons (if the project works)
- Article-based journal recommendation, possibly reusing B!SON (open source) with a Brazilian corpus. Diversity of recommendations is a design requirement, to avoid concentrating submissions in already-visible journals.
- Expansion beyond Brazil (~5-year horizon), to regions that show interest.

---

## Hypotheses to test

- **Regional thematic specialization.** Perception: some subjects concentrate in certain regions (e.g. heritage conservation in the Southeast; Information Science and computing in the South; Indigenous studies in the Northeast).
  - Use a **specialization / activity index** (location quotient), not absolute counts, because the Southeast concentrates most journals overall.
  - A journal's location reflects its editorial team, not necessarily where the research is done. Compare with research group data (CNPq Directory of Research Groups).
- **Submission models by area.** E.g. do the Humanities tend towards thematic calls and health sciences towards continuous flow?

---

## Open questions

- Can OJS 3.4/3.5 hooks extend the announcement schema, and does the REST API expose announcements?
- How should calls be represented for search engines on a single-page site (e.g. minimal per-call pages)?
- Governance and long-term maintenance: research group, university hosting, partnership with Ibict, open infrastructure funding.
- Language of the interface and documentation (Portuguese, English, Spanish).

---

## About the name

**Ilmoitus** (Finnish) means *announcement, notice, notification*. It is the word for the notices pinned to a board (*ilmoitustaulu*), and its plural, *Ilmoitukset*, is the name of the Announcements module in the Finnish translation of OJS, the module this project builds upon.

**Lehti** (Finnish) means *leaf* and also *periodical, journal, magazine* (*aikakauslehti*: literally "leaf of time").

Together: **notices of the journals**. A board where open calls appear, and from which they disappear when their time is over.

The name is a working title. Before it becomes final, check its connotations with native Finnish speakers, search prior use (trademarks, domains, repositories) and test its pronunciation with Brazilian speakers.

---

## Licensing

| Component | License | Rationale |
|---|---|---|
| Code (plugin, harvester, site) | **GPL-3.0** | OJS is GPL-licensed; a plugin built on its hooks and APIs is a derivative work and must be GPL-compatible. Using the same license keeps the project aligned with the PKP ecosystem. |
| Data (harvested calls) | *To decide*: CC0 proposed | Maximum reuse by other directories and researchers. GPL is a software license and is not suited to data. |
| Documentation and texts | *To decide*: CC BY 4.0 proposed | Standard for open scholarly content. |

To verify: whether OJS is licensed as GPL-3.0-only or GPL-3.0-or-later, and match the plugin accordingly.

---

## References (starting points)

**Scholarly communication**
- Garvey, W. D.; Griffith, B. C. Model of the scientific communication process.
- Meadows, A. J. *A comunicação científica*.
- Mueller, S. P. M. Works on scholarly communication and journals in Brazil.

**Infrastructure and open science**
- Willinsky, J. *The Access Principle* (founder of PKP).
- Star, S. L.; Ruhleder, K. (1996). Steps toward an ecology of infrastructure.
- Star, S. L.; Strauss, A. (1999). Layers of silence, arenas of voice: the ecology of visible and invisible work.
- Bilder, G.; Lin, J.; Neylon, C. (2015). *Principles for Open Scholarly Infrastructures* (POSI).
- SCOSS; Invest in Open Infrastructure (IOI).

**Brazilian ecosystem**
- Andrade, D. A. F.; Campos, F. F.; Amaro, B. (2025). Diretório das revistas científicas eletrônicas brasileiras (Miguilim): desenvolvimento, curadoria, funcionalidades e perspectivas futuras. *Revista Interamericana de Bibliotecología*, 48(2). https://doi.org/10.17533/udea.rib.v48n2e357709
- CAPES. Report of the Working Group on Classification of Intellectual Production and Qualis Periódicos (2025).

**Metadata and retrieval**
- Zeng, M. L.; Qin, J. *Metadata*.
- Saracevic, T. Works on relevance (for evaluating recommendation).
- B!SON: open access journal recommender (TIB / SLUB). *International Journal on Digital Libraries*, 2023. https://doi.org/10.1007/s00799-023-00372-3

**Responsible assessment**
- DORA: San Francisco Declaration on Research Assessment.
- Hicks, D. et al. (2015). The Leiden Manifesto for research metrics. *Nature*.

---

## Notes

This repository is a research notebook. Ideas, hypotheses and design decisions will change as the project matures.

---

Created by Iara Lima.
