# Architecture visuals

Two separate views of the implemented 0.5.0 architecture:

- [Full architecture](full-architecture.png): visual overview of the producer, artifact, library and external consumer layers ([editable SVG](full-architecture.svg)).
- [Technical schematic](architecture-schematic.png): detailed verification, admission and authorization flow ([editable SVG](architecture-schematic.svg)).
- [Generator](create_schematic.py): reproducible SVG/PNG generator for both diagrams (requires Pillow and a Segoe UI font on Windows, or DejaVu Sans elsewhere). Run `python create_schematic.py` in this folder to rewrite all four files.

Both diagrams are embedded and explained in the [main README](../../README.md#architecture).

## Reading the diagrams

ISONGraph Core owns graph content and serialization. Ext operates on companion files without rewriting graph bytes. IGX binds exact source bytes and declares capabilities; IGPV and IGDM payload digests are carried in the IGX capability table, and their target metadata also identifies the graph bytes. IGP/1 selects a bounded subgraph and emits an ordinary graph plus IGPV/1 lineage. IGDC/1 is derived from a verified IGDM/1 payload and carries every address in a typed form. IGAR/1 records what one verifier computed over exact bytes. IGDC/1 and IGAR/1 are not IGX capabilities and do not change the binding.

Verification, admission and authorization are distinct. A1 checks baseline currency, A2 checks identity-claim admissibility, and A3 reports consumer posture. A hint set is authorized for use only by `authorize_hints` (IGAR/1 R5 together with the exact bytes and a policy match); a receipt is unsigned and a policy match alone is not trust. External applications decide how to use the results. Layout and rendering belong to consumers; IGDM supplies intent.

The schematic summarizes normal wire-payload flow. In-memory payload serialization performs shape checks before P0/D0 because bytes must first be produced. Unknown baseline lookup can fail at V2 before V0; a supported retired baseline without its matching runtime yields limited semantic verification. R6 (recompute) and IGDC/1 C4 (re-derivation) are available only in this Python reference.

## Repository evidence

- `../../README.md`: purpose, layering, examples and implementation limits.
- `../blueprint/16-CORE-BASELINE-AND-COMPATIBILITY-CONTRACT.md`
- `../blueprint/17-IGX1-DESIGN.md`
- `../blueprint/18-IGPV1-DESIGN.md`
- `../blueprint/19-IGDM1-DESIGN.md`
- `../blueprint/21-IGP1-DESIGN.md`
- `../blueprint/25-IGAR1-DESIGN.md`
- `../blueprint/26-IGDC1-DESIGN.md`
- `../../isongraph-ext/src/isongraph_ext/igx/{bind,verify,admit,baselines,registry}.py`
- `../../isongraph-ext/src/isongraph_ext/igpv/{bind,verify,resolve,payload}.py`
- `../../isongraph-ext/src/isongraph_ext/igdm/{bind,verify,payload}.py`
- `../../isongraph-ext/src/isongraph_ext/igp/`
- `../../isongraph-ext/src/isongraph_ext/igdc/`
- `../../isongraph-ext/src/isongraph_ext/igar/`
- `../../isongraph-ext/src/isongraph_ext/strict_ison.py`
- `../../isongraph-ext/pyproject.toml`: runtime and pinned dependencies.

Diagrams describe this checkout; reserved and future capabilities are not shown as implemented. The earlier 0.3.0 and 0.4.x diagrams are replaced by these.
