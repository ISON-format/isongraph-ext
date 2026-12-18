# IGRV/1 and IGD/1 — Revision identity and delta: design draft (E3)

Status: DRAFT rev 1 - **NON-NORMATIVE proposal**, not reviewed or adopted by Ext, not frozen, BLOCKED on G-ID (13-SEMANTIC-2.md section 7); the requirement it would serve (EXT-5) is on hold

Written from the consumer side by the downstream consumer ISONGraph Visualize (https://github.com/ISON-format/isongraphviz; its public frozen specifications are `docs/specs/IGS-1.md` and `docs/specs/IGL-1.md` in that repository), as a **proposal for the Ext maintainers to take over, change or discard**. Nothing here is implemented, nothing here is frozen, and no vector exists. It changes nothing in IGX/1, IGPV/1, IGDM/1, IGP/1, IGAR/1, IGDC/1, Semantic/2 or Core.

**Standing of this document.** It is not a normative text of this repository, and no code or vector follows it. The Ext maintainers have not reviewed, accepted or scheduled it; its presence in `docs/blueprint/` is a place to discuss it, not a commitment. Where it touches ground that belongs to Core or to the identity gate (G-ID: Semantic/2 digest code, id typing in the Rust, C# and C++ ports, the golden corpus), it asks a question and does not decide. Nothing in it may be cited as a requirement of IGX/1, IGDM/1, IGDC/1 or IGAR/1.

**Changes since rev 0.** (1) Section 8 no longer claims both options are compatible with section 5: the invertible option conflicts with the property-on-removed-object rule and needs a rule change, stated there. (2) Every normative-sounding sentence is now labelled PROPOSED, including the reason-code vocabulary. (3) Citations corrected: IGAR/1 is not a capability, so only IGDM/1 is a binding precedent; the address order is stated in full; the field name `relation_type` is used for the Semantic/2 tuple. (4) Points that belong to Core or to the identity gate are now open questions (14, 16, 17, 18) and no longer statements; the proposed repository layout no longer places Semantic/2 code. (5) E7 is no longer sketched. (6) Design changes: operations use the six typed address columns of `18` and `26` instead of a packed `target` cell; the verification steps are split into ordered sub-steps so that one input has one (step, code, reason), and every vector row expects one code; IGRV/1 gets verification steps V0 to V5; both documents are read with the strict reader of `25`; the result artifact is checked at G5; the G4 header check, which could never fail, is gone; `receipt_posture` is removed and posture is determined by the verifier; the cases of one state with several documents and of the one-row binding limit are stated and asked (question 19). (7) After review of rev 1: the IGD/1 binding check, which the vector table borrowed from `19` without a step of its own, is now step G7; and the order wording no longer repeats the slip recorded in `ERRATA.md` E-8.

**How to read this document.** Every statement that sounds normative (a MUST, a rule, a code, a format, a default, a limit) is a proposal and is labelled **PROPOSED**. A sentence without that label is a description of existing, public material (cited by document and section) or an explanation. Open decisions are collected in section 14. Where this draft says "Ext" it means the maintainers of `ISON-format/isongraph-ext`; where it says "consumer" it means any program that reads revisions and deltas, a visual timeline being the motivating case.

## 0. Why this exists

E3 (revision identity and delta) is a protocol the consumer needs and that has no design in the Ext repository (nor have the receipts of E7, which this draft does not touch). A visual timeline over a changing graph needs to know, precisely and verifiably:

1. which exact graph state each point on the timeline is (revision identity);
2. what changed between two states (delta), stated against addresses that cannot be confused (`igs-addr/1`, `26-IGDC1-DESIGN.md` section 1);
3. that applying the delta to the base really gives the claimed result (pure, verifiable apply), and why a delta is refused when it does not.

This draft states those needs as a design the Ext maintainers could freeze after the identity gate (G-ID) closes. It is deliberately shaped like `18-IGPV1-DESIGN.md` and `19-IGDM1-DESIGN.md` (companion files, canonical bytes, first-failure-wins verification steps, budgets, vector plan) so that it can be taken over with little rewriting.

### 0.1 Scope

**PROPOSED.** IGRV/1 and IGD/1 cover:

- revision identity of one graph state, and the base/parent relation between two states;
- delta operations for node, edge and property changes on the graph, and for changes to bound companion payloads (groups and other extensions), each addressed by a typed address;
- a canonical byte form and a canonical operation order;
- apply and rejection rules with named reason codes, and result identity;
- resource limits, companion-file and IGX/1 capability binding, a vector plan.

### 0.2 Non-goals

**PROPOSED.** Not in IGRV/1 or IGD/1: receipts for revisions or deltas (a later E7, section 9); merge or conflict resolution between revisions with several parents; any version-control semantics (branches, tags, history storage); signatures or authentication; renderer, layout or animation code; any change to the Core grammar; a TypeScript runtime.

## 1. Relation to Semantic/2

`13-SEMANTIC-2.md` section 0 states two digests that are never one: a **semantic digest** of graph meaning and an **artifact digest** of exact written bytes. Revision identity needs the first.

**PROPOSED.** A revision is a graph *state*, and its identity is the Semantic/2 semantic digest of that state (`13` section 3: algorithm `ISONGraph-Semantic/2`, value SHA-256 over the normal form). Revision identity is **never** derived from ISONCS or any other serialization bytes, from the writer, or from the file name. Two artifacts with different bytes and the same semantic digest are the same revision; two artifacts with the same bytes read by two ports that disagree about identity (section 14, question 4) are not guaranteed to be.

Facts about the present state that this proposal depends on, all from public documents:

| fact | where | consequence |
|---|---|---|
| Semantic/2 is `DRAFT FOR G-ID FREEZE`; E3 cannot open until every condition of the G-ID table passes | `13` section 7 | this draft cannot be frozen before the gate closes |
| condition 7 (golden corpus on Python and TypeScript) is stated as not started | `13` section 7 | no expected digest value can be written for any vector yet |
| the digest tag byte constants and the `u32` length choice are "illustrative, to be frozen" | `13` sections 3 and 7 | result identity cannot be implemented byte-exactly yet |
| `semantic_digest` and `semantic_digest_algorithm` in an IGX/1 binding are `null` until Semantic/2 freezes; a non-null value is `MALFORMED_BINDING` | `17` section 2 | this draft would carry the digest in the IGRV/1 payload, not in the binding, unless IGX/1 gets a new version; whether that is acceptable before Semantic/2 freezes is not for this draft to say (open question 16) |
| Rust, C# and C++ hold string-only ids; the id-typing decision is open | `13` section 7 | see open question 4 |
| a receipt posture of `CORE_LOSSY` means identity-sensitive operations (revision, delta, ...) refuse under policy or mark the result as port-bound | `13` section 6.1 | see section 3.3 |
| no Semantic/2 digest implementation exists in the repository | repository tree | this draft depends on one existing; who writes it, and where it lives, is open question 14 |

## 2. Addressing

**PROPOSED.** Every operation names its target with the typed addresses the rest of the ecosystem already uses, never with reference text (`:p:1`) and never with untyped ids:

```text
NodeRef/2     = ( node_type: STRING, node_id: INT64 | STRING )             (13 section 1.5; 18 section 1.2)
EdgeAddress/2 = ( source_ref, relation_type: STRING, target_ref, ordinal: STRING )   (13 section 2.2; the column is named `relation` in 18 and 26)
tagged id     = "i:" + canonical decimal INT64   |   "s:" + string verbatim   (26 section 1.1, igs-addr/1)
```

**PROPOSED.** On the wire an id is one STRING cell in the tagged form, so `i:7` and `s:7` are different addresses and a JavaScript-style integer above 2^53 cannot be mangled by a reader. The mapping to and from the cell-typed IGPV/1 and IGDM/1 form is `26` section 1. For an undirected target an edge is addressed by its logical address, endpoints in canonical order (`13` section 2.3); a row that is not canonical is refused, never silently normalised (as `18` section 1.2 does).

**Semantic order versus row order** (`26` section 1.3). The semantic order of addresses is: by `node_type` UTF-8 bytes; then every INT64 before every STRING; INT64 by signed numeric value; STRING by UTF-8 bytes; edges by source, `relation` bytes, target, ordinal **bytes**. The order of rows in a document is a different thing: it is the canonical writer's text order over every column, which disagrees with semantic order (`i:10` sorts before `i:2`; `i:-1` sorts before `i:0` in both orders, so only a pair of multi-digit and single-digit positive integers tells the two orders apart; `ERRATA.md` E-8 records that `26` section 1.3 says otherwise by mistake). UTF-16 code-unit order, the JavaScript default, is also not UTF-8 byte order for characters outside the BMP. Any statement in this draft that says "semantic order" means the order above, never the row order and never a default string comparison.

**PROPOSED.** The ID-TWIN-INVARIANT (`13` section 1.5) applies to the base, to the delta (it may not address both twins of a pair) and to the result.

## 3. Revision identity (IGRV/1)

### 3.1 The revision document

**PROPOSED.** One companion `<graph>.igrv.ison`, bytes exactly the canonical writer output (`17` section 2.1 and `19` section 1: blocks by `kind.name`, fields by name, rows by every column with nulls last; any other byte sequence is `MALFORMED_REVISION`, field `canonical_form`). It is read with the shared strict reader of `25` section 3 (`isongraph_ext.strict_ison`: byte budget before parsing, canonical form, exact block set, no repeated column, no summary row, no typed or computed column declaration, no reference cell, scalar cells only), because a plain parse of ison-py keeps a repeated header with the last value winning. Exactly these blocks, each once: `meta.igrv`, `meta.graph`, `table.parents`. Illustrative, not byte-canonical (see `ERRATA.md` E-3 for why examples in this repository are marked so):

```text
meta.igrv
revision_spec semantic_algorithm semantic_digest target_artifact_sha256 target_serialization_profile
IGRV/1 ISONGraph-Semantic/2 <64hex> <64hex> ison-v1

meta.graph
directed multigraph writer_implementation writer_version
true false isongraph-python 1.4.1

table.parents
parent_semantic_digest
<64hex>
```

| field | PROPOSED meaning |
|---|---|
| `revision_spec` | `IGRV/1` |
| `semantic_algorithm`, `semantic_digest` | the Semantic/2 digest of the state; the **revision identity** |
| `target_artifact_sha256`, `target_serialization_profile` | the exact artifact this document is bound to; informational for identity, mandatory for binding (section 11) |
| `directed`, `multigraph` | mandatory header of the state, never inferred (`13` section 2.1) |
| `writer_implementation`, `writer_version` | the producer's claim about which writer produced the target artifact; informational, never part of identity, checked for grammar only (`13` section 4 requires writer identity to interpret an *artifact* digest, which this document does not claim) |
| `table.parents` | zero rows (a root revision) or exactly one row (section 3.2) |

There is deliberately **no** `receipt_posture` field. A posture (`13` section 6.1) is a fact about one verification on one Core port, and a producer's statement of it inside a document that a timeline reads as data would be a self-asserted verdict, which a revision document does not carry (the same rule `26` section 6 states for hint documents). Posture is determined and reported by the verifier (section 3.3).

### 3.2 Parent and base rules

**PROPOSED.**

1. A revision has **zero or one** parent. Revisions with several parents (merges) are out of scope; `18` section 8 defers merge rules the same way.
2. The parent is named by its semantic digest only. IGRV/1 does not carry or fetch the parent's bytes.
3. A **delta** has a `base` and a `result`, each a semantic digest. The IGRV/1 `parents` row of the result revision is the delta's base, and a consumer MAY check this equality; an IGRV/1 document alone cannot prove the parent relation, only a verified delta can (section 6).
4. Revision identity is **state identity**, not history identity: reaching the same state by two paths, or returning to an earlier state (A, B, A), gives the same identity. Whether this is what a timeline needs is open question 5.
5. **One state, several documents.** The bytes of an IGRV/1 document contain the parent, so a state reached from two different parents has two different IGRV/1 documents with the same `semantic_digest` and different `sha256(bytes)`. The identity of the *state* is the semantic digest; the identity of a *document* is its byte digest, external as for deltas. Two documents of one state do not conflict. A consumer that needs a canonical parent per state has to choose one by its own policy; IGRV/1 offers none (open question 19).
6. **Binding multiplicity.** An IGX/1 binding has at most one row per extension (`17` section 2: `extension` is unique per table), so one graph artifact binds at most one `igrv` document and at most one `igd` document. Forks and repeated states (the cases of rule 5) cannot all be bound to one artifact; each additional document would need its own binding, with its own artifact copy, or no binding at all with the document supplied by the caller (open question 19).

### 3.3 Posture

`13` section 6.1 already states the rule: identity-sensitive operations on a `CORE_LOSSY` or `CORE_BLOCKING_DIVERGENCE` input either refuse under policy or mark the result as port-bound, and a result is never presented as a cross-port identity. This draft adds no rule to that.

**PROPOSED.** The only thing this draft fixes is *where posture is determined*: by the verifier, at step V5 of section 3.4 and at step G2 of section 6.2, from its own Core port and the input it loaded, and reported in the verification result (`RevisionVerification.posture`, `DeltaVerification.posture`). It is never read from an IGRV/1 or IGD/1 document, so a document cannot make a claim about its own port. The choice between refusing and marking, and how the mark is recorded, are open questions 4 and 18 (for Ext and Core).

### 3.4 Verifying a revision document

**PROPOSED.**

```python
verify_revision(artifact_bytes, igrv_bytes, [binding]) -> RevisionVerification     # raises IGRVError(step, code)
```

First failure wins; `IGRVError.step` names the step. The parent is **not** checked here (the parent artifact is not an input); only a verified delta relates a revision to its parent (section 3.2, rule 3).

| step | checks | code on failure |
|---|---|---|
| **V0 budget** | `igrv_bytes` at most `max_revision_bytes`, `artifact_bytes` at most `max_graph_bytes`, on lengths, before any parser or Core loader runs | `REVISION_LIMIT_EXCEEDED` |
| **V1 shape** | strict reader (section 3.1); canonical bytes; blocks exactly once; every field present; `revision_spec == IGRV/1`; `semantic_algorithm` known; digests are 64 lowercase hexadecimal characters; `directed` and `multigraph` are the tokens `true` or `false`; at most one `table.parents` row | `MALFORMED_REVISION`, `UNSUPPORTED_SEMANTIC_VERSION` |
| **V2 target** | `sha256(artifact_bytes)` equals `target_artifact_sha256`; the artifact loads with the pinned Core and its `directed` and `multigraph` equal the document's | `TARGET_MISMATCH` |
| **V3 identity** | the Semantic/2 digest of the loaded state equals `semantic_digest` | `REVISION_DIGEST_MISMATCH` |
| **V4 binding** (when a binding is supplied) | `igx.verify` passes; the `igrv` row's `payload_sha256` equals `sha256(igrv_bytes)`; `target_artifact_sha256` equals the binding's `artifact_sha256` | codes of `17` section 4 |
| **V5 posture** | the verifier determines its posture for the loaded input (section 3.3) and reports it; refusal under policy is open question 18 | none defined |

## 4. Delta document (IGD/1)

### 4.1 Wire format

**PROPOSED.** One companion `<name>.igd.ison`, canonical writer bytes, read with the same strict reader as IGRV/1 (section 3.1: byte budget before parsing, no repeated column, no summary row, no typed or computed column declaration, no reference cell, scalar cells only), blocks `meta.igd`, `table.ops`, `table.companions`, each once; tables may be empty.

```text
meta.igd
delta_spec base_semantic_digest result_semantic_digest result_target_artifact_sha256 semantic_algorithm
IGD/1 <64hex> <64hex> <64hex> ISONGraph-Semantic/2

table.ops
op node_type node_id source_type source_id relation target_type target_id ordinal name value_type value
...
```

The address columns are the typed columns of `18` section 1.2 and `26` section 1 (`node_type node_id source_type source_id relation target_type target_id ordinal`); ids are tagged ids (section 2). They replace a single packed `target` cell, so that no cell needs its own grammar and no separator can occur inside an id.

**PROPOSED.** `delta_sha256 = sha256(delta bytes)` is external (it appears in no field), as `25` section 2 does for receipts, so that nothing is excluded from hashing.

### 4.2 Operations

**PROPOSED.** The operation vocabulary is closed. Every row of `table.ops` has all twelve columns of section 4.1; unused columns are null. A row addresses either a node (the **node group**: `node_type`, `node_id`) or an edge (the **edge group**: `source_type`, `source_id`, `relation`, `target_type`, `target_id`, `ordinal`); exactly one group is non-null and the other is entirely null.

| op | address group | other columns | meaning |
|---|---|---|---|
| `node.add` | node | none | the node exists in the result, with no properties; absent from the base |
| `node.remove` | node | none | the node is absent from the result; present in the base |
| `edge.add` | edge | none | the edge exists in the result, with no properties; absent from the base |
| `edge.remove` | edge | none | the edge is absent from the result; present in the base |
| `prop.add` | node or edge | `name`, `value_type`, `value` | the property is absent from the target in the base and present in the result |
| `prop.replace` | node or edge | `name`, `value_type`, `value` | the property is present in the base and has a different value in the result |
| `prop.remove` | node or edge | `name` | the property is present in the base and absent from the result |

`node.*` rows use the node group, `edge.*` rows the edge group; `name`, `value_type` and `value` are null on `node.*` and `edge.*` rows, and `value_type` and `value` are null on `prop.remove`. An edge address is always the full six-column form; a delta never uses the 3-tuple sugar of `13` section 2.2.

Separating `add` from `replace` makes every property operation state its precondition, so a wrong assumption is a stable rejection and not a silent overwrite. Whether `replace` and `remove` also carry the old value is open question 1.

**PROPOSED.** Values are Semantic/2 normal-form values (`13` section 1): `value_type` is one of `int64`, `float64`, `string`, `bool`; `value` is always a STRING cell holding the exact text (decimal for `int64`, `true`/`false` for `bool`, the string verbatim, and for `float64` the 16 lowercase hexadecimal digits of the IEEE-754 binary64 bits, so that no `repr()` or `toString()` spelling participates, `13` section 1.2). An integral float is not `float64` (it is `int64`); `null` is not a value (an absent property is expressed with `prop.remove`); a non-finite float, an integer outside INT64 and a lone surrogate are `VALUE_OUT_OF_DOMAIN`. Whether property values are typed this way or as native ISON cells is open question 3. `SemanticValue/2` also contains `REF` (`13` section 1.1), and the four types above leave it out; whether a delta can set a reference-valued property is open question 17.

**PROPOSED.** Node and edge operations never carry properties. A node added with three properties is one `node.add` and three `prop.add` rows. The delta therefore has exactly one way to say each thing.

**PROPOSED, rename.** A rename (a changed id, type or relation) is `remove` plus `add` of the new address and carries no relation between the two. IGD/1 defines no rename operation.

### 4.3 Groups and other companion payloads

Groups exist only in IGDM/1 payloads (`19` section 0), and no companion payload is part of the Semantic/2 digest of the graph (`13` section 3 lists nodes, edges and properties only). A revision of "the graph and its groups" therefore has two identities, which this draft keeps apart.

**PROPOSED, option A (baseline).** `table.companions` records whole-payload replacement:

```text
table.companions
base_payload_sha256 capability result_payload_sha256
<64hex|null> igdm <64hex|null>
```

`capability` is an IGX/1 extension name; `base_payload_sha256` null means the capability is added by the delta, `result_payload_sha256` null means it is removed. The delta states that the bound payload for that capability changed from one exact byte string to another; it does not say how. The result payload is supplied by the caller and verified by its own capability verification (for IGDM/1, D0 to D4 of `19` section 3.1) against the result graph. IGD/1 adds no group semantics.

**Option B (not proposed here, listed in open question 2):** first-class group operations (`group.add`, `group.remove`, `group.set`, `member.add`, `member.remove`) mirroring `table.groups` and `table.members` of `19` section 1.1, with result identity over the resulting canonical IGDM/1 bytes. This would give a timeline fine-grained group changes at the price of IGD/1 depending on the IGDM/1 canonical writer and its rules (collapse exclusivity, hierarchy chains, acyclic parents).

## 5. Canonical order and application semantics

**PROPOSED, wire order.** The rows of `table.ops` are in the order the canonical writer gives (every column as text, nulls last, as in `25` section 2 and `26` section 2). A delta whose bytes are not the canonical re-emission is `MALFORMED_DELTA`, field `canonical_form`. The wire order is an artifact of the writer and has no meaning for application.

**PROPOSED, application.** The operations of a delta are a **set** applied **simultaneously** to the base state, not a sequence. Validity (section 6, G3) is defined against the base and the result, so no operation can depend on the order of another. Consequences, all PROPOSED:

- an address that appears as the target of two operations of conflicting kinds (add and remove of the same address, two operations on the same property, a property operation on a removed object) is `OPERATION_CONFLICT`;
- `node.remove` requires every edge incident to the node in the base to be removed by the same delta; there is no cascade (open question 9);
- `edge.add` requires both endpoints to exist in the result (present in the base and not removed, or added by the same delta);
- a property operation on an object added by the same delta is allowed (`prop.add`); a property operation on an object that is in neither base nor result is `UNRESOLVED_OBJECT`.

**PROPOSED, presentation order.** A consumer that animates a delta needs one order two implementations agree on. The presentation order is defined, derived and never stored: by operation kind in the order `edge.remove`, `prop.remove`, `node.remove`, `node.add`, `edge.add`, `prop.add`, `prop.replace`; then by the semantic order of the target address (section 2, never the row order of the document); then by `name` UTF-8 bytes. It does not affect validity or result identity.

## 6. Verification, apply and rejection

### 6.1 Operations

**PROPOSED.**

```text
apply(base_state, delta)        -> result_state     pure; raises IGDError
verify_delta(base_artifact, delta_bytes, [binding], [result_artifact]) -> DeltaVerification
```

`result_artifact`, when supplied, is checked at G5 (below); when not supplied the result is reported as `unchecked_artifact`, never as verified.

**PROPOSED.** `apply` works on states (the Semantic/2 normal form of a loaded graph) and returns a state plus its semantic digest. It does **not** write bytes: the bytes of a materialised result depend on the writer, and the artifact digest of a materialised result is not part of revision identity (`13` section 4). A caller that materialises the result and wants it bound uses `igx.bind` as usual.

### 6.2 Verification order (deterministic; first failure wins; `IGDError.step` names it)

**PROPOSED.**

A step is a list of numbered sub-steps, run in order. Inside a sub-step the rows are visited in the order stated for it, and the **first** failure is the result: one input has exactly one (step, code, reason). A vector row therefore expects exactly one code and one reason (section 12).

| step | checks (sub-steps in order) | code on failure |
|---|---|---|
| **G0 budget** | delta bytes at most `max_delta_bytes`, base bytes at most `max_graph_bytes`, on lengths, before any parser or Core loader runs | `DELTA_LIMIT_EXCEEDED` |
| **G1 shape** | **1.1** strict reader: canonical bytes, valid UTF-8, no repeated column, summary row, typed or computed column declaration or reference cell (reason `canonical_form`); **1.2** blocks exactly once and every field present (`block_set`, `field`); **1.3** `delta_spec == IGD/1` (`delta_spec`), then `semantic_algorithm` known; **1.4** row budgets: `max_ops`, `max_companion_rows`, `max_value_bytes`; **1.5** each row in wire order: `op` in the vocabulary (`op_vocabulary`), address group matches the op and the other group is null (`address_group`), address grammar of section 2 including canonical endpoint order and canonical ordinal (`address_grammar`), unused columns null and used columns grammatical (`value_grammar`); **1.6** whole delta: no duplicate row (`duplicate_row`), ID-TWIN-INVARIANT inside the delta (`twin_in_delta`) | `MALFORMED_DELTA` (1.1, 1.2, 1.3, 1.5, 1.6), `UNSUPPORTED_SEMANTIC_VERSION` (1.3), `DELTA_LIMIT_EXCEEDED` (1.4) |
| **G2 base** | load the base with the pinned Core, compute its semantic digest, compare with `base_semantic_digest`; determine and report the verifier's posture for the base (section 3.3) | `BASE_REVISION_MISMATCH` |
| **G3 operations** | against the base, rows in presentation order (section 5) in every sub-step: **3.1** conflicts (`ADD_AND_REMOVE`: one address added and removed; `TWO_PROPERTY_OPS`: two property operations on one object and name; `PROPERTY_ON_REMOVED`: a property operation on an object removed by the same delta); **3.2** every `node.remove` and `edge.remove` target is present in the base (`ABSENT`); **3.3** every removed node's incident base edges are all removed by the same delta (`NODE_HAS_EDGES`); **3.4** every `node.add` and `edge.add` target is absent from the base (`ADD_EXISTS`) and has no id twin in the base or among the adds (`TWIN_EXISTS`); **3.5** every `edge.add` endpoint exists in the result (`ENDPOINT_ABSENT`); **3.6** every property operation targets an object that is in the base or added by the same delta (`NODE_ABSENT`, `EDGE_ABSENT`), `prop.add` finds the property absent in the base (`ADD_EXISTS`), `prop.replace` and `prop.remove` find it present (`PROPERTY_ABSENT`) | `OPERATION_CONFLICT` (3.1), `INVALID_REMOVAL` (3.2, 3.3), `COLLISION` (3.4, 3.6 `ADD_EXISTS`), `UNRESOLVED_OBJECT` (3.5, 3.6) |
| **G4 result state** | the result state meets the `13` section 5 domain rules that depend on values or on the target's header: **4.1** values in domain (`VALUE_OUT_OF_DOMAIN`: non-finite float, integer outside INT64); **4.2** edge addresses valid for the target's `multigraph` (`INVALID_EDGE_ADDRESS`: ordinal other than `"0"` in a simple graph). `directed` and `multigraph` are not carried by IGD/1 and cannot change; there is nothing to check for them here | `INVALID_RESULT_STATE` |
| **G5 result identity** | **5.1** the semantic digest of the computed result equals `result_semantic_digest`; **5.2** when `result_artifact` is supplied, `sha256(result_artifact)` equals `result_target_artifact_sha256` (`RESULT_ARTIFACT_MISMATCH`); **5.3** when it is supplied, it loads with the pinned Core and its semantic digest equals `result_semantic_digest` (reason `ARTIFACT_STATE`, which is where a header that differs from the base shows up) | `RESULT_REVISION_MISMATCH` (5.1, 5.3), `RESULT_ARTIFACT_MISMATCH` (5.2) |
| **G6 companions** | each `table.companions` row, in the writer's order: when payload bytes are supplied, their digest equals the stated one (`PAYLOAD_DIGEST`) and they pass their own capability verification against the result (`PAYLOAD_VERIFICATION`); when not supplied, the row is reported unchecked | `COMPANION_MISMATCH` |
| **G7 binding** (when a binding is supplied) | **7.1** `igx.verify(binding, result_artifact)` passes when `result_artifact` is supplied, otherwise this sub-step is reported `unchecked_artifact` (codes of `17` section 4); **7.2** the binding has an `igd` row with non-null `payload_sha256` (`DELTA_NOT_BOUND`); **7.3** that `payload_sha256` equals `sha256(delta_bytes)` (`PAYLOAD_DIGEST_MISMATCH`); **7.4** `result_target_artifact_sha256` equals the binding's `artifact_sha256` (`TARGET_BINDING_MISMATCH`) | as listed |

**PROPOSED.** Reasons (the `reason` field, a diagnostic; the code is the contract, as `13` section 5 says) are the ones named in the table. Under the invertible option of section 8, sub-step 3.1 loses `PROPERTY_ON_REMOVED` and sub-step 3.3 gains `PROPERTIES_REMAIN` for a removed object whose base properties are not all removed. Open question 11 asks the maintainers to confirm the split of property precondition failures between `COLLISION`, `INVALID_REMOVAL` and `UNRESOLVED_OBJECT` that this table proposes. Through `verify_delta` on bytes, G4 can fail only with the two reasons listed; the other `13` section 5 reasons (`UNDIRECTED_EDGE_CONFLICT`, id twins) are caught earlier or cannot arise from addresses that G1 already requires to be canonical, and are covered by API-level vectors of `apply` only (open question 13).

**PROPOSED.** The four rejection families the consumer needs, by name: **wrong base** (`BASE_REVISION_MISMATCH`), **collision** (`COLLISION`), **invalid removal** (`INVALID_REMOVAL`), **invalid result state** (`INVALID_RESULT_STATE`). `RESULT_REVISION_MISMATCH` is a separate fifth: the delta applies cleanly and produces a different state from the one it claims.

### 6.3 Empty and no-op deltas

**PROPOSED.** A delta with no operations and no companion rows is valid iff `base_semantic_digest == result_semantic_digest`. A delta whose operations change nothing in the state is not recognised as such (it is judged by G2 to G5 like any other); a producer should not emit it. Open question 10.

## 7. Result identity

**PROPOSED.** The result identity of a delta is `result_semantic_digest`, declared in `meta.igd` and recomputed at G5. A verified delta proves the statement "applying these operations to a state whose semantic digest is the base gives a state whose semantic digest is the result", and nothing else: not that the operations are what the author intended (two different deltas can have the same base and result), not who produced them, and not that the base was a good state. A delta is identified as an artifact by `delta_sha256`.

## 8. Invertible deltas or checkpoints

This is the decision a visual timeline depends on most, and it is **not decided here** (open question 1). The options are **not** equally compatible with the rest of this draft:

- **Forward-only deltas with checkpoints** need no change to sections 4 to 6.
- **Invertible deltas** conflict with section 5 as written. Section 5 makes "a property operation on a removed object" an `OPERATION_CONFLICT`, while an invertible `node.remove` or `edge.remove` must be preceded by explicit `prop.remove` rows so that the inverse can restore the properties. Adopting this option therefore replaces that rule: a `prop.remove` on an object removed by the same delta becomes **required** for every base property of that object, a `node.remove` or `edge.remove` that leaves a base property unremoved becomes `INVALID_REMOVAL` (reason `PROPERTIES_REMAIN`), the vector `reject/prop-on-removed-node` is dropped, and the unique-encoding rule of section 4.2 holds only because the option makes the explicit rows mandatory. These changes are part of the option, not an addition to it.

| option | change to the format | effect on a timeline |
|---|---|---|
| **Invertible deltas** | `prop.replace` and `prop.remove` carry the old value; `node.remove` and `edge.remove` require explicit `prop.remove` rows for every property of the object, and section 5 and section 6.2 G3 change as stated above; `inverse(delta)` is a pure function whose result is itself a verifiable delta with base and result swapped | stepping backwards applies the inverse, cost proportional to the steps; deltas are larger; the inverse adds its own rejection cases; a timeline needs only the deltas |
| **Forward-only deltas with checkpoints** | none to the delta; a checkpoint is a full revision (graph artifact and IGRV/1 document) every N steps; the checkpoint spacing is policy outside IGD/1 | seeking backwards loads the nearest earlier checkpoint and replays forward: bounded work, latency depends on spacing; storage grows by whole graphs; a timeline needs checkpoints plus deltas, and a verified path from checkpoint to target |

A mixed form (invertible deltas, plus checkpoints for long jumps) is possible and costs both, including the rule change above. A replay budget (`max_replay_steps`, section 10) applies in any case.

## 9. Receipts and E7

**PROPOSED.** IGRV/1 and IGD/1 define verification outcomes (`DeltaVerification`, as `19` defines `DatamaticsVerification`) and no receipt. Revision and delta **receipts** belong to E7 (EXT-7), which is on hold; this draft neither designs nor sketches them, and nothing here binds a future receipt design. IGAR/1 (`25`) is an admission receipt over IGX/1 and IGDM/1 inputs; it does not cover revisions or deltas, and this draft does not extend it.

## 10. Resource limits and budgets

**PROPOSED**, in the style of `18` section 4.3 and `19` section 3.3. Defaults are placeholders to be set from measurement; none has been measured.

```python
@dataclass(frozen=True)
class Limits:
    max_delta_bytes: int = 64 * 1024 * 1024        # G0, before parsing the delta
    max_revision_bytes: int = 1024 * 1024           # V0, before parsing an IGRV/1 document
    max_graph_bytes: int = 256 * 1024 * 1024       # G0 and V0, before loading the base, the result or the target
    max_ops: int = 1_048_576                        # G1.4; rows of table.ops
    max_companion_rows: int = 64                    # G1.4; rows of table.companions
    max_value_bytes: int = 1024 * 1024              # G1.4; one property value
    max_replay_steps: int = 4096                    # a consumer replaying a chain of deltas
DEFAULT_LIMITS = Limits()
```

**PROPOSED.** Byte budgets are checked on lengths before any parser or Core loader runs, including the loader used for the base. The budgets bound bytes, not memory or time: apply costs about one Core load of the base plus a Semantic/2 digest of base and result, and `docs/resource-limits.md` states that a byte limit does not prevent an out-of-memory condition; process-level memory and time limits remain the caller's job. The digest cost for IGRV/1 and IGD/1 is not measured.

## 11. Companion files and IGX/1 capability binding

**PROPOSED.** `igrv` and `igd` are the capability names `17` section 0 already lists as future registry entries. Each would be bound through IGX/1 the way `19` binds IGDM/1, the only capability specification that precedent exists for (`25` is not a precedent: IGAR/1 "is not a capability" and leaves `DEFAULT_REGISTRY` unchanged, `25` section 10):

- `<graph>.igrv.ison` is an `igrv 1.0.0` capability of the graph's IGX/1 binding; `payload_sha256 = sha256(IGRV/1 bytes)`; its `target_artifact_sha256` must equal the binding's `artifact_sha256`.
- `<name>.igd.ison` is bound to the **result** graph as an `igd 1.0.0` capability of the result's IGX/1 binding, with `result_target_artifact_sha256` equal to the binding's `artifact_sha256`. The base graph is not part of the binding; the caller supplies it and G2 identifies it by semantic digest. Binding to the result, to the base or to neither is open question 8.
- Verification of an `igd` row is step G7 of section 6.2, run last because its checks need the parsed delta and the result artifact; IGDM/1 runs its binding step first (`19` D0) because its payload is self-contained. Order here is PROPOSED and open to change. An `OPTIONAL` row on a runtime without the capability is preserved and never interpreted; a `REQUIRED` row there is `UNSUPPORTED_CAPABILITY` (`17` section 4, V5).
- `igx.DEFAULT_REGISTRY` would gain `igrv 1.0.0` and `igd 1.0.0` only if the specification is admitted, by the same mechanism as `18` section 9 and `19` section 8. No IGX/1 wire change would be needed if the semantic digest lives in the IGRV/1 payload while `semantic_digest*` in the binding stays null; that placement is open question 16.

## 12. Vectors plan

**PROPOSED.** `vectors/igrv1/` and `vectors/igd1/`, each with `manifest.ison`, `README.md` and `SHA256SUMS` (as `vectors/igar1/` and `vectors/igdc1/` have), written by a generator in `scripts/` that does not import the implementation. No expected digest can be written until Semantic/2 freezes (section 1) and the golden corpus of `13` section 8, which Core owns, exists; the table lists the rows and their expected outcome. Counts are not pinned.

Accepting rows (`vectors/igd1/`), each verified with a stated result digest through G0 to G6 (and G7 for rows that supply a binding) unless noted:

| group | rows (id) |
|---|---|
| golden | `ok/add-node`, `ok/remove-isolated-node`, `ok/add-edge-simple`, `ok/add-edge-multigraph-ordinal`, `ok/undirected-edge-canonical`, `ok/prop-add-int64`, `ok/prop-add-string-digit-like`, `ok/prop-add-float64-bits`, `ok/prop-replace`, `ok/prop-remove`, `ok/signed-ids`, `ok/int64-extremes`, `ok/typed-ids-distinct`, `ok/node-with-edges-removed-together`, `ok/empty-delta-equal-states`, `ok/companion-replace`, `ok/result-artifact-supplied` |
| order (G1, G3 row visiting) | `ok/wire-order-is-writer-order`, `ok/presentation-order-fixed`, `ok/order-utf8-not-utf16`, `ok/order-int-numeric-not-text` (`i:10` after `i:2` is the discriminating pair; `i:-1` before `i:0` holds in both orders and is only a sanity row) |
| round trip | `ok/apply-then-digest-matches`; `ok/inverse-restores-base` (only if invertible deltas are chosen) |

Rejecting rows. **Each row expects exactly one code and one reason** at exactly the step shown (a vector that could be refused in two places is rewritten until it cannot):

| row id | code / reason | step |
|---|---|---|
| `reject/base-digest-mismatch`, `reject/base-is-result` | `BASE_REVISION_MISMATCH` | G2 |
| `reject/add-and-remove-same-address` | `OPERATION_CONFLICT` / `ADD_AND_REMOVE` | G3.1 |
| `reject/two-ops-same-property` | `OPERATION_CONFLICT` / `TWO_PROPERTY_OPS` | G3.1 |
| `reject/prop-on-removed-node` (not under the invertible option) | `OPERATION_CONFLICT` / `PROPERTY_ON_REMOVED` | G3.1 |
| `reject/remove-absent-node`, `reject/remove-absent-edge` | `INVALID_REMOVAL` / `ABSENT` | G3.2 |
| `reject/remove-node-with-edges` | `INVALID_REMOVAL` / `NODE_HAS_EDGES` | G3.3 |
| `reject/add-existing-node`, `reject/add-existing-edge` | `COLLISION` / `ADD_EXISTS` | G3.4 |
| `reject/add-twin-id` | `COLLISION` / `TWIN_EXISTS` | G3.4 |
| `reject/edge-add-missing-endpoint` | `UNRESOLVED_OBJECT` / `ENDPOINT_ABSENT` | G3.5 |
| `reject/prop-on-absent-node` | `UNRESOLVED_OBJECT` / `NODE_ABSENT` | G3.6 |
| `reject/prop-on-absent-edge` | `UNRESOLVED_OBJECT` / `EDGE_ABSENT` | G3.6 |
| `reject/prop-add-existing` | `COLLISION` / `ADD_EXISTS` | G3.6 |
| `reject/prop-replace-absent`, `reject/prop-remove-absent` | `UNRESOLVED_OBJECT` / `PROPERTY_ABSENT` | G3.6 |
| `reject/value-out-of-int64`, `reject/value-nonfinite-float` | `INVALID_RESULT_STATE` / `VALUE_OUT_OF_DOMAIN` | G4.1 |
| `reject/simple-graph-ordinal-not-zero` | `INVALID_RESULT_STATE` / `INVALID_EDGE_ADDRESS` | G4.2 |
| `reject/result-digest-mismatch` | `RESULT_REVISION_MISMATCH` | G5.1 |
| `reject/result-artifact-bytes-mismatch` | `RESULT_ARTIFACT_MISMATCH` | G5.2 |
| `reject/result-artifact-header-differs` | `RESULT_REVISION_MISMATCH` / `ARTIFACT_STATE` | G5.3 |
| `reject/companion-digest-mismatch` | `COMPANION_MISMATCH` / `PAYLOAD_DIGEST` | G6 |
| `reject/companion-fails-own-verification` | `COMPANION_MISMATCH` / `PAYLOAD_VERIFICATION` | G6 |
| `reject/noncanonical-text`, `reject/repeated-column`, `reject/summary-row`, `reject/typed-column-declaration`, `reject/reference-cell`, `reject/bom`, `reject/cr`, `reject/invalid-utf8-lone-surrogate-bytes` | `MALFORMED_DELTA` / `canonical_form` | G1.1 |
| `reject/duplicate-block`, `reject/missing-block` | `MALFORMED_DELTA` / `block_set` | G1.2 |
| `reject/missing-field` | `MALFORMED_DELTA` / `field` | G1.2 |
| `reject/wrong-delta-spec` | `MALFORMED_DELTA` / `delta_spec` | G1.3 |
| `reject/unknown-semantic-algorithm` | `UNSUPPORTED_SEMANTIC_VERSION` | G1.3 |
| `reject/oversized-delta`, `reject/oversized-base` | `DELTA_LIMIT_EXCEEDED` | G0 |
| `reject/too-many-ops`, `reject/too-many-companion-rows`, `reject/oversized-value` | `DELTA_LIMIT_EXCEEDED` | G1.4 |
| `reject/unknown-op` | `MALFORMED_DELTA` / `op_vocabulary` | G1.5 |
| `reject/node-op-with-edge-columns`, `reject/both-address-groups`, `reject/no-address-group` | `MALFORMED_DELTA` / `address_group` | G1.5 |
| `reject/untagged-id`, `reject/bare-reference-text`, `reject/ordinal-noncanonical`, `reject/undirected-endpoints-noncanonical` | `MALFORMED_DELTA` / `address_grammar` | G1.5 |
| `reject/value-type-unknown`, `reject/float64-not-16-hex`, `reject/integral-float-as-float64`, `reject/int64-not-canonical-decimal`, `reject/value-on-remove` | `MALFORMED_DELTA` / `value_grammar` | G1.5 |
| `reject/duplicate-row` | `MALFORMED_DELTA` / `duplicate_row` | G1.6 |
| `reject/twin-ids-in-delta` | `MALFORMED_DELTA` / `twin_in_delta` | G1.6 |
| `reject/binding-fails-igx` | the `17` section 4 code of the failure | G7.1 |
| `reject/not-bound` | `DELTA_NOT_BOUND` | G7.2 |
| `reject/payload-digest-mismatch` | `PAYLOAD_DIGEST_MISMATCH` | G7.3 |
| `reject/result-target-mismatch` | `TARGET_BINDING_MISMATCH` | G7.4 |
| `api/undirected-mirror-conflict`, `api/value-lone-surrogate` (in-memory states passed to `apply`, not reachable from bytes) | `INVALID_RESULT_STATE` / `UNDIRECTED_EDGE_CONFLICT`, `VALUE_OUT_OF_DOMAIN` | G4 |

IGRV/1 (`vectors/igrv1/`): `ok/root-revision`, `ok/one-parent`; `reject/` rows with one code each: `MALFORMED_REVISION` (`canonical_form`, `block_set`, `field`, two `table.parents` rows, a `receipt_posture` column present) at V1, `UNSUPPORTED_SEMANTIC_VERSION` at V1, `REVISION_LIMIT_EXCEEDED` at V0, `TARGET_MISMATCH` (artifact bytes differ; header differs) at V2, `REVISION_DIGEST_MISMATCH` at V3, and the binding rows at V4.

**PROPOSED.** Consumer rows (`consumer/`): the JavaScript-parser hazards of `25` section 8 and `26` section 7 (integers above 2^53 in ids and `int64` values, digit-like strings, BOM, CR, repeated columns) are rejected at the step and with the reason above or preserved exactly.

**PROPOSED.** Two-fault rows (`reject/two-faults-first-wins`) fix the order of the steps. A Route B consumer (`25` section 8) would qualify its reader against these rows.

## 13. Security considerations

**PROPOSED** requirements first, then what is not defended.

1. **Hostile deltas.** A delta is untrusted bytes. Nothing is executed or interpolated. Every field is checked against a closed grammar at G1 before use; a delta whose result digest is lying is caught at G5; one that applies against the wrong state is caught at G2. A verified delta says it is internally consistent with its base and result, not that it is good or authorised (section 7).
2. **Huge deltas.** Byte budgets are checked on lengths before parsing; row budgets after parsing; the operation count bounds apply work, and apply is linear in operations plus one load and two digests of graph-sized state. Budgets do not bound memory; apply under process-level limits, in a process that can be killed (`docs/resource-limits.md`).
3. **Amplification.** A delta of at most `max_delta_bytes` can add at most `max_ops` objects and properties; the result is bounded by base plus ops. A chain of deltas is not bounded by the delta budget: the consumer's replay budget (`max_replay_steps`) and per-step verification apply.
4. **Address spoofing.** Typed tags make `i:7` and `s:7` different addresses; a string that already begins with a tag is wrapped (`s:i:7`), never reinterpreted (`26` section 1.1). The twin rule is enforced inside the delta and on the result, so a delta cannot create `i:1` next to `s:1`. Reference text is never an address. Ordinals and endpoint order must be canonical or the row is refused. **Not defended:** visually confusable ids (look-alike Unicode, NFC versus NFD stay different ids, `13` section 1.4); a consumer that displays ids must show the tag and may want to flag non-ASCII.
5. **Replay and forking.** Identity is state identity (section 3.2): the same delta can be replayed on any state with the base digest, and a producer can publish two different deltas between the same two states. A consumer building a timeline from a set of deltas must treat the set as untrusted and handle forks, cycles (A, B, A) and gaps itself; IGD/1 does not define a log.
6. **Authenticity.** Unsigned, like bindings and receipts (`17` section 1.1, `25` section 0). A digest match proves bytes, not who wrote them. Trust comes from the consumer's controlled channel, not from the document.
7. **Companion payloads.** A replaced companion payload (option A) is hostile input to its own capability verifier; IGD/1 only compares digests and calls that verifier, it does not relax it.
8. **Posture.** A delta cannot launder a port-specific identity into a cross-port one because posture is never read from a document: the verifier determines it itself at G2 and V5 (section 3.3) and reports it. What it does with a lossy or divergent posture (refuse, or mark the result port-bound) is not decided here (open questions 4 and 18); until it is, a consumer must read `posture` from the verification result before treating any digest as cross-port.
9. **Error text.** Failure details carry addresses and digests, not file contents, and are prose outside the contract, as in `25` section 2.

## 14. Open questions

For the Ext maintainers. Each is a decision this draft does not make.

1. **Invertible deltas or checkpoints** (section 8). Which one, or both. Consequences for the format (old values, explicit property removal before node removal, an `inverse` function) and for a timeline are in the table in section 8. Choosing invertible deltas also means changing the property-on-removed-object rule of section 5, which section 8 spells out; choosing checkpoints changes nothing above.
2. **Are groups first-class operations** (section 4.3)? Option A replaces whole companion payloads and keeps IGD/1 independent of IGDM/1; option B gives fine-grained group changes and couples the two. A third possibility is to leave groups out of IGD/1 entirely and let each capability define its own change record.
3. **Do property operations carry typed values** as `value_type` plus a string cell (proposed here, JavaScript-safe, verbose) or as native ISON cells (compact, INT64 versus STRING decided by quoting, exposed to the integer and digit-like-string hazards listed in `25` section 8)? Also the spelling of `float64` (the bits in hexadecimal are proposed).
4. **Effect of the open Rust, C# and C++ id-typing decision** (`13` section 7). If those ports keep string-only ids, then `i:1` and `s:1` cannot both be represented there, the same file digests differently by reading port, and IGRV/1 revision identity would be port-bound for them. Options: require `INT64 | STRING` ids in every port that produces revisions; declare the ports unable to produce or apply deltas; or refuse or mark port-bound at verification time (as `13` section 6.1 allows). Until decided, the draft assumes only a port with `INT64 | STRING` ids is a producer.
5. **State identity or history identity** (section 3.2). A timeline over A, B, A needs positions; a state digest alone gives two points the same identity. Whether a log or chain document is IGRV/1's business or a consumer's is open.
6. **Multi-parent revisions** (merge) are deferred. When, and with what conflict rules (`18` section 8 defers provenance merge for the same reason).
7. **Simultaneous set or ordered sequence** (section 5). A sequence with explicit positions is easier to read as history but adds an ordering a verifier must check and a way for two byte-different deltas to mean the same change.
8. **What the delta is bound to** (section 11): the result (proposed), the base, both, or nothing but semantic digests.
9. **Does `node.remove` cascade** to incident edges? The draft says no, so that every removal is stated; a cascade would shorten deltas and hide edge removals from a timeline.
10. **Empty deltas and no-op operations** (section 6.3): tolerate, or reject with a code.
11. **Exact split of reasons** for property precondition failures between `COLLISION`, `INVALID_REMOVAL` and `UNRESOLVED_OBJECT` (section 6.2).
12. **Multigraph ordinals.** In a multigraph, who allocates the ordinal of an added edge and what happens when it is not the smallest free one? An ordinal is an opaque string compared as bytes (`13` section 2.2); the draft takes whatever the delta states.
13. **Undirected edges.** Mirrored rows in Core and logical edges in Semantic/2 (`13` section 2.3): the draft addresses the logical edge only. Confirm.
14. **Who writes the Semantic/2 digest implementation, and where it lives** (Ext, Core, or a shared package). Every vector here depends on it. The golden corpus is not in question: `13` section 8 says Core owns it and Ext consumes it. This is a question for Ext and Core, not something this draft places.
15. **Temporal hints.** `19` section 1.1 defines `temporal_state` and `temporal_order` as presentation hints that are "not a revision reference". A consumer can derive `introduced`, `changed` and `removed` for objects from a verified delta (`node.add` and `edge.add`, property operations, removals). Whether Ext should offer that derivation, or leave it to consumers, is open; this draft does not propose it.
16. **Where the semantic digest of a revision may live** (questions for Ext and Core). This draft carries it in the IGRV/1 payload, because `semantic_digest*` in an IGX/1 binding must be null until Semantic/2 freezes (`17` section 2). Is a semantic digest in a capability payload acceptable before that freeze, or should E3 wait for the binding field?
17. **Reference values.** `SemanticValue/2` includes `REF` (`13` section 1.1); section 4.2 offers `int64`, `float64`, `string` and `bool` only. Should a delta be able to set or replace a reference-valued property, and with what typed form? Core and the G-ID owners decide how a `REF` is normalised first.
18. **Posture of a port-bound revision** (questions for Core and Ext). `13` section 6.1 says identity-sensitive operations "either refuse under policy or mark the result as port-bound". Section 3.3 adds only that the verifier determines posture itself and reports it, never reading it from a document; the choice between refusing and marking, the vocabulary, where the mark is recorded, and the effect on `CORE_BLOCKING_DIVERGENCE` are theirs.
19. **Forks, repeated states and the one-row binding limit** (section 3.2, rules 5 and 6). One state can have several IGRV/1 documents (different parents), and a binding has one `igrv` and one `igd` row. Options: bind exactly one document per artifact and require the caller to supply the others; split the parent out of the document that identity depends on (a separate parent-link document, one per edge of history); or define a log document and keep IGRV/1 to state identity only (which also bears on question 5).

## 15. Repository (proposed layout)

**PROPOSED**, for the two new packages and their vectors only:

```text
isongraph-ext/src/isongraph_ext/igrv/{__init__, errors, records, payload, verify, bind, __main__}.py
isongraph-ext/src/isongraph_ext/igd/{__init__, errors, records, payload, apply, verify, bind, __main__}.py
isongraph-ext/src/isongraph_ext/igx/registry.py                                    DEFAULT_REGISTRY gains igrv, igd (only if admitted)
vectors/igrv1/, vectors/igd1/, scripts/make_vectors_igrv.py, scripts/make_vectors_igd.py
```

Not placed here: the code that computes the Semantic/2 digest and normal form. Where it lives is open question 14; the packages above call it through whatever interface the owner of that code defines.

## 16. Out of scope

Revision logs and storage, merge and conflict resolution, signatures, receipts (E7), projection and DAG interaction with deltas, layout or animation, themes, any change to Core, a TypeScript runtime, and any change to a frozen specification. A frozen text is never edited; if this draft is adopted and a published table of an earlier specification must be corrected, that goes in `ERRATA.md`.
