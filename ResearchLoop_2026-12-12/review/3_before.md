# Cycle R3 | Decisions before measurement

Read the charter first. S31–S311 are the actual searches, plus direct access to the cited texts. New question A permits prior trust, with no online referee. Earlier cycles asked different questions. Scenario is a general library credential model.

## Map and triage

| Evidence edge | Question | Counterevidence or boundary |
|---|---|---|
| [RFC 9382 §1](https://www.rfc-editor.org/rfc/rfc9382.html) assumes a shared password. [RFC 9257](https://www.rfc-editor.org/rfc/rfc9257.html) explicitly discusses group PSKs. | Is evidence unique per individual? | A TLS PSK is not a PAKE. The former is a warning about sharing scope, not a finding that SPAKE2 is broken. |
| [TLS CertificateVerify](https://www.rfc-editor.org/rfc/rfc9846.html) establishes possession. [RFC 5280 §3.3](https://www.rfc-editor.org/rfc/rfc5280.html) describes status granularity. | Does credential possession settle current status? | Even authenticating a past statement cannot prove absence of subsequent changes. |
| [Balfanz 2003](https://user.informatik.uni-goettingen.de/~fu/ptls/secrethandshakes03.pdf) assumes enrollment, addresses corruption and notes fairness separately. [Beyond Secret Handshakes](https://ics.uci.edu/~gtsudik/paps/jkt08.pdf) considers linkability. | Is private membership equivalent to custody and fair completion? | Not an implication, and some variants offer stronger conditional properties. |
| [W3C VC 2.0 terminology and §5.1](https://www.w3.org/TR/vc-data-model-2.0/) differentiates holder and subject. [BBS §4.1](https://www.w3.org/TR/vc-di-bbs/) addresses holder binding. | Is an anonymous statement necessarily transferable? | No blanket conclusion either way. The type of evidence matters. |
| [Wu et al., Introduction](https://iot.stanford.edu/pubs/PrivateIoT.pdf) allows privacy under independent policies. [RFC 9200](https://www.rfc-editor.org/rfc/rfc9200.html) separates authorization. | Does a policy match establish common affiliation? | Different organizations may both meet reciprocal policies. |

**Ranked unknowns.** (1) Does zero cross-person ambiguity imply unique original custody? High impact, directly decidable for equal observations. (2) Can a past statement settle a later status? High impact, test separately in R4. (3) Actual protection for one specified implementation. High impact, unknown, cannot be decided by this model. (4) Performance or unlinkability on hardware. No measurements here.

**Audit.** See 3_audit.json. Wu et al. refute the first-use claim about conditional disclosure in IoT. First checker pass returned exit 1, maximum G1 because the record had an exact and a terms search but lacked a semantic search. A new semantic query S311 independently retrieved the same study. Rechecked G2 REFUTED, exit 0. The verifier checks record consistency, not the underlying scientific evidence. No novelty conclusion for the particular teaching exercise.

## Alternatives and seven-role review (one model)

| Role | Proposal or challenge | Deciding observation |
|---|---|---|
| Researcher | Test the exact proposition that evidence can identify a unique physical source. | A case with identical observations and unequal physical owners contradicts uniqueness. |
| Inventor | Compare shared-class labels, per-person labels and mixed partitions under the same copy assumption. | Compare abstract spillover with source ambiguity. |
| Challenger | An attacker who can only see public information is not a holder of a full copy. | Do not use the result to infer passive forgery or real-world compromise. |
| Explorer | Treat evidence like library borrower labels, not particular protocols. | A class of indistinguishable records is an abstract relation, not network behavior. |
| Experimenter | Exhaust the partitions of four labels. | Avoid biased selection of extreme controls. |
| Reviewer | Matching visible attributes alone would not prove identical verification evidence. | Require equality of the complete relevant evidence by assumption. |
| Director | Retain a finite countermodel and defer implementation claims. | A nonzero difference in observations invalidates this specific countermodel. |

Decision after dissent: replace the broad proposal "count compromised devices" with "count other records that cannot be distinguished by the chosen evidence". The former would assume a real attack and an implementation. No role was an independent reviewer.

## Blind spots before registration

| Area | Finding | Observable warning and corrective check |
|---|---|---|
| Assumptions | Critical risk | A copy has fewer facts. Require explicit equal-evidence premise. |
| Contradictions | Evidenced | Two copies of one entitlement may be distinct objects. Test both separately. |
| Novelty | Refuted for the narrow claim | Prior publication on private IoT discovery. Limit claim to pedagogy. |
| Diversity | Covered structurally | Two extremes omit partial sharing. Include every partition at fixed size. |
| Failures | Risk | No controls differ. Declare invalid rather than interpret. |
| Evaluation | Risk | Results might accidentally count self. Exclude the original label from spillover. |
| Memory | Risk | TOFU could be conflated with prior enrollment. Keep C7 assumption A. |
| Process | Untested | A second program by the same author is not independent replication. Use a separate derivation and record this limit. |
