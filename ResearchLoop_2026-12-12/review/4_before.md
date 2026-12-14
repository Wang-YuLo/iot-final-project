# Cycle R4 | Decisions before measurement

The question in A is whether the observer can establish the latest external status, even when no new status information arrives. S41–S410 and direct checks of primary sources precede registration. Permitted delivery and guaranteed delivery are different assumptions. Review the strongest pro-ledger case as well.

## Evidence map, dissent and ranked gaps

| Evidence edge | What is supported | Remaining gap |
|---|---|---|
| [CertLedger](https://eprint.iacr.org/2018/1071.pdf), contributions and Fig. 3, and [Adja et al.](https://www.lrde.epita.fr/dload/papers/adja.21.elsevier.pdf), abstract and contributions | Certificate revocation on a blockchain is an existing research topic. CertLedger explicitly reasons relative to a client's block view. | A proof about a recorded state need not identify a later state. |
| [NISTIR 8202 §7.3](https://nvlpubs.nist.gov/nistpubs/ir/2018/NIST.IR.8202.pdf) | External data and internally agreed data have different provenance. | A misreported event and a missing update are two separate problems. |
| [Wüst and Gervais](https://www.law.berkeley.edu/wp-content/uploads/2018/08/Do-you-need-a-Blockchain-Karl-Wust-and-Arthur-Gervais.pdf) and [Fabric security model](https://hyperledger-fabric.readthedocs.io/en/release-2.5/security_model.html) | Several writers without a common online operator can make distributed records interesting. Governance and membership still have assumptions. | No measured cost or agreement advantage here. An active quorum is extra service availability. |
| [RFC 9162 §1](https://www.rfc-editor.org/rfc/rfc9162.html#section-1) and [W3C Bitstring Status List](https://www.w3.org/TR/vc-bitstring-status-list/) | Ordinary transparency logs and published status data are relevant rivals. Timely access has its own conditions. | Certificate transparency is about issuance, not a complete revocation service. The trial uses an abstract fully committed history. |

1. Highest decision value, directly testable. When history and its integrity are held constant, can changing representation reveal a later external event?
2. Material alternative. When a group needs to agree on the ordering of competing writes, does a distributed service add value over a single writer? Needs multiple parties and a different outcome, so retain as a qualitative rival.
3. Out of scope. Current external truth, original ownership and the costs of live operation are not established by document inclusion. An error-free external data source would be an added assumption.

**Novelty gate.** See 4_audit.json. Archive of revocation status on a blockchain for verification is G2 REFUTED, checker exit 0. The narrower classroom comparison has no priority claim. Exit 0 checks the consistency of the audit fields only.

## Seven-role review by one model

| Role | Proposal or objection | Decision criterion |
|---|---|---|
| Researcher | Separate who wrote a statement, its content, its inclusion and its timeliness. | Keep external status as the truth label. |
| Inventor | Transfer the distinction to an archive with an opening-hours bulletin. | Both stores have an equal, correct historical prefix. |
| Challenger | A real distributed service can sometimes supply newer information, and it can define the truth for a wholly internal asset. | Include a fresh control. Do not claim a theorem about ledger-defined facts or probability of delivery. |
| Explorer | A single archive can preserve the same known history with a fixed digest. | Give both representations the full prefix and independently fixed integrity commitments. |
| Experimenter | Compare all possible short histories with opposite continuations. | Count paired disagreements and accuracy against the hidden bit. |
| Reviewer | Accuracy alone rewards guessing and might be insensitive to correctness of the history. | Include one simple historical edit check per prefix. No inference of real cryptographic security. |
| Director | Register a transfer trial, keeping the active multiwriter case open. | An observation that contains the later event belongs in the positive control only. |

The strongest dissent changes the conclusion from "blockchains never help" to a conditional claim about a fixed view. A hash chain alone does not model consensus. The counterexample grants an ideal, agreed past and tests only the information available to the observer.

## Eight blind spots

| Area | Assessment | Signal and action |
|---|---|---|
| Assumptions | Critical | If the label is defined by the stored state, the question changes. Use actual external open/closed status. |
| Contradictions | Found | A genuine history may end before a status change. Pair both possible next states. |
| Novelty | Counterexample | Two published precedents prevent a broad first-use claim. |
| Diversity | Risk | A digested archive and a linked history are both local. Include an explicitly unequal-information control. |
| Failures | Risk | A constant output may also get half right. Require exact row checks and both controls. |
| Evaluation | Risk | Correct guesses may be confused with a proof of currency. Separate correctness from observational equivalence. |
| Memory | Carry forward | R3 dealt with origin. Do not relabel origin ambiguity as a status measurement. |
| Process | Limit | A second algorithm by the same model cannot count as outside reproduction. Save raw rows, replay and alternate checks. |
