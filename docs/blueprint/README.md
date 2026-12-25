# ISONGraphExt - protocol documents

The documents in this directory are the normative texts the code and conformance vectors follow. Code follows them, never the reverse. Rows marked non-normative (`ERRATA.md`, `27-IGRV1-IGD1-DESIGN.md`) are the exception: they are corrections or proposals, and no code or vector follows them.

| Document | Subject |
|---|---|
| `16-CORE-BASELINE-AND-COMPATIBILITY-CONTRACT.md` | The contract between Ext and an ISONGraph Core baseline (Core Conformance Receipts, admission rules, failure codes) |
| `17-IGX1-DESIGN.md` | IGX/1: extension binding, capability registry, identity claims, verification and admission |
| `18-IGPV1-DESIGN.md` | IGPV/1: provenance - source attribution, locators and derivation lineage |
| `19-IGDM1-DESIGN.md` | IGDM/1: Datamatics - renderer-neutral presentation intent |
| `21-IGP1-DESIGN.md` | IGP/1: structural projection - a deterministic, verifiable subgraph with IGPV/1 lineage |
| `25-IGAR1-DESIGN.md` | IGAR/1: admission receipts - a canonical, unsigned record of what one verifier computed over exact bytes, the verifier profile, the trust boundary and `authorize_hints` (not an IGX capability) |
| `26-IGDC1-DESIGN.md` | IGDC/1: consumption hints and the typed address mapping into `igs-addr/1` (`i:7` against `s:7`), derived from a verified IGDM/1 payload |
| `27-IGRV1-IGD1-DESIGN.md` | **Non-normative proposal**, not adopted by Ext (EXT-5 is on hold): IGRV/1 revision identity and IGD/1 delta, DRAFT rev 1, not frozen, blocked on the Semantic/2 freeze; no code or vector follows it |
| `ERRATA.md` | Non-normative errata: places where a published table or example differs from the vectors or the writer |
| `13-SEMANTIC-2.md` | Draft graph-identity contract (Semantic/2); not yet frozen |
| `15-CORE-CONFORMANCE-CORPUS.md` | Specification of the Core conformance corpus the receipts refer to |
| `02-CORE-COMPATIBILITY-LAWS.md`, `11-ADRS.md` | Compatibility laws and architecture decisions |
| `receipts/` | The six Core Conformance Receipts embedded in the package (read by the baseline generator and CI) |

Other numbered documents that the specifications cite (for example `01`, `04`, `05`, `12`, `14`) are internal planning notes and are not part of this distribution; each specification is self-contained for implementation purposes.
