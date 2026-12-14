# ResearchLoop | Closing review and portable handoff

**Decision, 2026-12-12 (Taipei).** Under A, the meaning and scope of previously trusted evidence are consequential. Distinguish one account from others, one physical object from its copy, and the latest known status from current external reality. F3 and F4 in the [evidence graph](evidence.md) are counterexamples to two logical implications. W08 and W14 are the strongest qualifications. Extra evidence and the availability of a distributed service can change what is observable. Neither trial establishes the security of a deployed authentication or ledger system.

## Step record

| Step | Cycle R3 | Cycle R4 |
|---|---|---|
| Restore and init | Retain R1 research families, R2 uncertainty and the user's subsequent A decision. [Fixed scope](00_scope.md). | Same A. Keep the current external fact distinct from registry-defined membership. |
| Search, map, gaps | S31–S310 and direct texts. Prioritize Q4 → Q2 over unmeasured implementation outcomes. | S41–S410 and direct texts. Prioritize Q3 over the unresolved Q5. |
| Audit, compare, challenge, update | W09 directly defeats the scoped first-use claim. After the first check, add S311 for semantic retrieval. Retain both decisions below. | W12 and W13 directly defeat the generic first-use claim. The strong opposing view concerns availability or a fact defined by the ledger itself. |
| Invent and choose | Invert the idea that distinguishing other people implies distinguishing copies. | Transfer a status question to a library bulletin. Keep the full history equally available. |
| Debate and blind spots | [R3 pre-measurement record](3_before.md), seven responsibilities, eight checks. | [R4 pre-measurement record](4_before.md), same roles and checks. |
| Plan | [R3-T1](../trials/R3.plan.md) | [R4-T1](../trials/R4.plan.md) |
| Run | [R3 provenance](../trials/R3.run.json), [D3](../trials/R3.csv) | [R4 provenance](../trials/R4.run.json), [D4](../trials/R4.csv) |
| Verify | [R3 replay and alternate count](../trials/R3.verify.json) | [R4 replay and alternate count](../trials/R4.verify.json) |
| Score, learn, search again | S312 checked non-transferability after the counterexample. W10 bounds the inference. | S411 checked the semantics of status timestamps. W18 distinguishes time of knowledge from time of production. |
| Reflect, status and report | See below and the third report. | See below and the fourth report. |

This table is an index by action. Each plan was written before its local execution. The consolidated graph and this synthesis were produced afterward. There is no claim of third-party time stamping. One model performed all roles, programming and review. The two earlier desk iterations have no recorded prospective local trials. Records for them are retrospective. No journal path, agents, background scheduling, external publication or live testing.

## Comparator selection and possible falsifiers

The one-trial budgets rotate two underexplored tracks instead of allocating fractional experimental runs. Variants differing only by label names are merged. The controls below are branches of two trials.

| Alternative | Assumption and closest comparison | Prediction, minimal discriminator and uncertainty |
|---|---|---|
| Common, separate and partially shared evidence | W02 motivates a shared class. R3 adds intermediate partitions. | S changes with class size. Count on D3, reject on any control mismatch. Real class boundaries unknown. |
| Per-object attribution from class separation | A challenge to the simple R1 inference. W07–W10 show why the observations need definition. | Equal complete observations imply U = 1. A distinguishing input changes the premise. This is not a measurement of its physical availability. |
| Ordinary vs linked history | W16 is an audit comparator and W12 is a ledger precedent. Both toy inputs receive an ideal past. | Changing representation alone leaves K unchanged. Any paired disagreement defeats the registered numeric forecast. Delivery probability unmeasured. |
| Extra status information | W18 separates knowledge and response times. L3 deliberately changes the available facts. | A truth control must achieve K = 32. Any miss invalidates the control. Real refresh quality remains unknown. |
| Multiple writers | W14 permits a benefit from agreeing on concurrent claims. | Untested rival. A separate comparison could score agreement on identical conflicting fictional entries. No advantage on that outcome would weaken this specific argument. |

## Novelty and negative findings

| Record | Actual result from the project's check_audit.py | Interpretation |
|---|---|---|
| R3 initial, S310 + S37 | exit 1, ok false, maximum G1, expected REFUTED | Inadequate route coverage for the claimed grade. Keep this failed check separate from trial outcomes. |
| [R3 corrected](3_audit.json), add S311 | exit 0, ok true, maximum G2, expected REFUTED | Wu et al. 2016 already cover private, policy-conditioned identity disclosure for peers without prior bilateral relationships in IoT. |
| [R4](4_audit.json), S41 + S42 + S43 | exit 0, ok true, maximum G2, expected REFUTED | CertLedger and Adja et al. each describe blockchain-based revocation status verification. The semantic sample was weak, the direct texts decisive. |

The checker validates the supplied audit record. It does not read the papers or verify the quality of a claim. A grade is a coverage statement. The verdict concerns earlier use of a method or application only. Priority of any combination, implementation, evaluation method or classroom exercise remains unassessed. A defensible contribution is a worked comparison of distinct properties with explicit counterexamples.

## Fixed predictions, outputs and reliability

| Trial and metric | Frozen prediction, confidence | Observed | Status |
|---|---|---|---|
| R3-T1 H1 | Four controls each at S = 0 and S = 3, 1.00 | 4/4 and 4/4 | supported |
| R3-T1 H2 | U = 1 of 2 for every pair, 1.00 | 60/60 pairs | supported |
| R3-T1 H3 | S = 0 together with U = 1 in 20 rows, 0.99 | 20/60, histogram of S is 20, 24, 12, 4 | supported |
| R4-T1 H1 | V = 16 pairs per representation, 1.00 | 16/16 each | supported |
| R4-T1 H2 | K = 16 for L1 and L2, zero disagreement, K = 32 for L3, 1.00 | 16/32, 16/32, 0/32 disagreements, 32/32 informed | supported |
| R4-T1 H3 | E = 16 for both fixed references, 0.99 | 16/16 each, per history | supported |

**Verification decision.** Both trials confirmed for their finite models. Windows Python 3.14.7. Primary runs used 0.090 s and 0.086 s of reported command wall time. These are execution records, not comparable performance benchmarks. Each replay agreed with saved CSV rows after newline normalization. Alternative programs verified plan and generator hashes, census membership, controls and row values. R3 also matched the combinatorial count 4 × choose(3,S) × Bell(3−S). R4 checked the digests by an unrolled calculation. See the [replay instructions](../README.md).

No split, estimation, fitting, seed selection or outcome-dependent tuning. Equal priors and forced decisions define the ties. L3 alone receives the hidden label deliberately. No unseen cases inside the finite domains, no sampling intervals, no failed or inconclusive trial runs. The strongest threats are the equality premise in R3 and the omission of information-delivery dynamics in R4. Neither replay establishes external validity. The conclusions are logical implications of the assumptions. The software checks arithmetic and completeness, not empirical prevalence.

## Scores and updates

| Default weight | R3 | R4 | Reason |
|---|---:|---:|---|
| Performance 30% | unknown | unknown | No deployed method, target gain or common field baseline. R4's observed toy difference is zero percentage points. |
| Novelty 20% | 0 | 0 | Only for the two specific first-use claims with known equivalents. No credit or penalty inferred for any other claim. |
| Information gain 20% | 1 | 1 | The finite counterexamples each resolve the stated sufficiency question. Zero would mean the question remained undecided. |
| Reproducibility 15% | unknown | unknown | Local replay, no independent repeat. |
| Diversity 10% | unknown | unknown | The application questions differ, the underlying indistinguishability argument is shared. |
| Simplicity 5% | unknown | unknown | No implementation costs for competing end-to-end systems. |

No weighted totals or cross-system ranking. R1's pedagogical preferences are historical and use a different scale.

**Updated beliefs, 2026-12-12.** R1 favored privacy and fairness as engaging topics. R2 withdrew any implication that enrollment disappears. The user then selected A. R3-T1 establishes that unrelated accounts can be isolated in the model while the original remains ambiguous. R4-T1 establishes that agreeing on the past still leaves room for two different external states. S312 and S411 sharpen these limits. An initially discounted idea worth retaining is agreement between multiple institutions, provided shared ordering really is the question. A shorter alternative to either program is to show a single pair of equal observations with opposite truths. Exhaustive counts add a check of controls and denominators.

## Reflection and stop

A full periodic review is not yet due. This requested short review covers both confirmed trials. All six frozen yes/no predictions about the counts held. As a descriptive calibration check using the three forecasts per trial, mean squared probability error is (0 + 0 + 0.01²) / 3 ≈ 0.0000333 for each trial. These are six correlated conditional forecasts within **two** reviewed deterministic trials. No separate joint probability of whole-trial success was preregistered, so no joint trial Brier score is inferred. This cannot establish forecasting skill or field confidence.

The main risk is testing a consequence of a definition and claiming a discovery about devices. A counterexample resolves sufficiency, while it says nothing about frequency. A different observable would change the model. A failed census or disagreement with the formula would instead point to measurement error. S311 corrected a search-record omission, no trial metrics changed. Both topics share a failure mode, so this is limited exploration, not evidence that all alternatives are exhausted.

**Proposed process change only.** On a future pair of matched classroom evaluations, compare the current written review with an extra single-row question asking what fact changes between controls. Keep the same questions, time, evidence and scoring. Allow two minutes within the same review time for the prompt. Retain it only if it catches at least one additional hidden input difference without raising false alarms or exceeding time. Otherwise revert. No comparison was run and no workflow files were changed.

**Handoff.** R3 used 12/12 discovery queries and 1/1 trial. R4 used 11/12 queries and 1/1 trial. Each had a recorded verification replay and an alternate check. A final packaging check separately reran both generators, both verifiers and both audit checks, with the same outputs and exit 0. These replays do not count as new trials. Two attempts, two reviewed trials, none pending, no remaining experimental budget. One unused discovery slot in R4. Stop because the bounded questions are answered and both trial caps are reached. Highest-value next check if the objective changes to Q5: compare the same fictional archive entries under the same delivery schedule, score disagreement between readers separately from unknown external truth, and keep article age fixed. A repeatable improvement on reader agreement would support a governance benefit. It would leave the missing-information counterexample intact. No independent empirical conclusions are available.
