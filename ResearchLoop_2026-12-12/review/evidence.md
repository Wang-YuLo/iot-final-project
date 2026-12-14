# Evidence graph | Consolidated after R3-T1 and R4-T1

This is a traceability index to the pre-trial maps in [R3](3_before.md) and [R4](4_before.md) and the [search log](searches.md). Each evidence row has a stable source ID with a work/version identifier or a trial ID. Published statements are paraphrased in the relation column. Limits and links to questions in the last column are our interpretation. A missing link is an open question in this review.

## Definitions retained across rounds

| Node | Scope and units |
|---|---|
| A, B, C | The three initial-trust cases as defined in R2. A alone is active. C1–C7 remain the original constraints, with C7 answered in A. |
| P3, P4 | P3 is the universe of abstract four-borrower partitions. P4 is the universe of four-bit bulletin prefixes with one unobserved continuation. Neither is a sample of devices. |
| M1–M5 | PAKE, mutual credential authentication, private group recognition, anonymous attributes, reciprocal policy-based disclosure. Family labels from R1, not five measured protocol implementations. |
| L1, L2, L3 | Entire-history digest, sequentially linked digest, and additional current truth. L3 changes information. L1 and L2 share the same history. |
| Q1, Q2, Q3 | What evidenced claim is recognized? Can a distinct original be identified? Can a current external status be known? |
| Q4, Q5 | Can a separate account remain distinguishable? Is there an independent benefit to multiwriter ordering or availability? |
| D3, S, U | [D3](../trials/R3.csv), S counts other original accounts sharing one evidence class, lower is better. U counts correct original/copy distinctions out of two, higher is better. |
| D4, V, K, E | [D4](../trials/R4.csv), V counts indistinguishable continuation pairs out of 16. K counts correct decisions out of 32, E detects designated edits out of 16. Lower V and higher K and E are desirable for their respective tasks. |

## Edges from source to question

| Subject and version | Relation and object | Evidence locator | Scope and unresolved link |
|---|---|---|---|
| W01 · RFC 9382 | assumes a password in M1 | [§1](https://www.rfc-editor.org/rfc/rfc9382.html#section-1) | Q1. Which people share it is an additional fact. |
| W02 · RFC 9257 | discusses external group PSK identity limitations | [Group PSKs](https://www.rfc-editor.org/rfc/rfc9257.html) | Q4. Neighboring example, separate from W01. |
| W03 · TLS 1.3 | supports possession in M2 | [CertificateVerify](https://www.rfc-editor.org/rfc/rfc9846.html#section-4.5.2) | Q2. Physical uniqueness is a different property. |
| W04 · RFC 5280 | documents CRL timing | [§3.3](https://www.rfc-editor.org/rfc/rfc5280.html#section-3.3) | Q3. A list has a publication horizon. |
| W05 · Balfanz et al. 2003 | assumes prior membership in M3 | [Definitions, note 2](https://user.informatik.uni-goettingen.de/~fu/ptls/secrethandshakes03.pdf) | Q1. Fairness is separate in this paper. |
| W06 · JKT | separates linkability from affiliation hiding | [Beyond Secret Handshakes](https://ics.uci.edu/~gtsudik/paps/jkt08.pdf) | M3. A claim of privacy needs an explicitly named property. |
| W07 · VC Data Model 2.0 | distinguishes holder from subject | [Terminology](https://www.w3.org/TR/vc-data-model-2.0/#terminology) | M4, Q2. A data model does not imply non-transferability. |
| W08 · BBS working text | discusses anonymous holder binding | [§4.1, version accessed on review date](https://www.w3.org/TR/vc-di-bbs/) | M4. Challenges the overbroad claim that anonymity precludes binding. |
| W09 · Wu et al. 2016 | uses independent policy authorization in M5 | [Introduction and identity model](https://iot.stanford.edu/pubs/PrivateIoT.pdf) | Q1. S37, S310 and S311 are related versions or rediscoveries of one work. Prior relationships between the two endpoints are distinct from initial trust. |
| W10 · Pape review | examines non-transferability | [Survey and limitations](https://pape.science/files/publications/Pape09ifipsc.pdf) | Q2. Scope is bounded by examples and publication date. |
| W11 · NISTIR 8202 | separates external inputs from internal agreement | [§7.3](https://nvlpubs.nist.gov/nistpubs/ir/2018/NIST.IR.8202.pdf) | Q3. Delivery of a correct input is a further condition. |
| W12 · CertLedger | uses blockchain certificate status and client-relative freshness | [Contributions and Fig. 3](https://eprint.iacr.org/2018/1071.pdf) | Q3. S42 and S47 identify the same study. The client has a particular view of the ledger. |
| W13 · Adja et al. | compares blockchain revocation with OCSP and CRLs | [Abstract and §1](https://www.lrde.epita.fr/dload/papers/adja.21.elsevier.pdf) | Q3, Q5. Precedent for use. No transferred performance measurements. |
| W14 · Wüst and Gervais | distinguishes roles of multiple writers and an offline authority | [§3 and Fig. 1](https://www.law.berkeley.edu/wp-content/uploads/2018/08/Do-you-need-a-Blockchain-Karl-Wust-and-Arthur-Gervais.pdf) | Q5. Plausible separate benefit, untested here. |
| W15 · Fabric 2.5 | describes trusted membership rules | [Security Model](https://hyperledger-fabric.readthedocs.io/en/release-2.5/security_model.html) | Q1. Existence example for permissioned governance. |
| W16 · RFC 9162 | distinguishes logging from preventing misissuance | [§1](https://www.rfc-editor.org/rfc/rfc9162.html#section-1) | Q5. Audit comparator, a different purpose from status determination. |
| W17 · W3C Bitstring Status List | defines refresh guidance | [credentialSubject.ttl](https://www.w3.org/TR/vc-bitstring-status-list/) | Q3. Does not imply receipt. |
| W18 · RFC 6960 | distinguishes times associated with status and response | [§2.4](https://www.rfc-editor.org/rfc/rfc6960.html#section-2.4) | Q3. Follow-up S411 refines the meaning of age. |
| W19 · RFC 7435 | discusses first-use trust | [§2](https://www.rfc-editor.org/rfc/rfc7435.html#section-2) | Q1. Continuity after acceptance cannot settle the initial truth alone. |
| W20 · Yale statistical decision theory | relates distinguishability to errors | [§4.2](https://www.stat.yale.edu/~yw562/teaching/598/lec04.pdf#page=3) | Q2, Q3. R2 inference applies to identical observations with the stated loss and priors. |
| W21 · RFC 9200 | separates resource authorization from credential possession | [Architecture and protocol](https://www.rfc-editor.org/rfc/rfc9200.html) | Q1. Entitlement is a distinct claim. |

## Post-verification edges and disagreement

| Subject | Relation | Object and locator | Interpretation |
|---|---|---|---|
| R3-T1 | enumerates | P3 → D3 → S, U, [checks](../trials/R3.verify.json) | F3. Twenty rows simultaneously have S = 0 and U = 1 of 2. Q4 alone does not imply Q2. |
| R4-T1 | enumerates | P4 → D4 → V, K, E, [checks](../trials/R4.verify.json) | F4. L1 and L2 give equal K, L3 changes K. Perfect past agreement is compatible with uncertainty about Q3. |
| W12, W13 | appear to conflict with | F4 | The papers address status management with available data. F4 fixes the observer's old information. No observed conflict under the same estimand. |
| W08, W10 | delimit | F3 | An additional independent observation would change the model. F3 stipulates complete observational equality. |
| W14 | leaves unresolved | Q5 | An ordering or delivery advantage requires a different comparison and cannot be inferred from D4. |
| W20 | gives shared mathematical rationale for | F3 and F4 | Both trials use observational equivalence. They are not independent lines of empirical evidence about field behavior. |
