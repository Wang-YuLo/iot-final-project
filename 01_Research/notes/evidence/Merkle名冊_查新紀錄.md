# Merkle 名冊：查新紀錄與判定

[Current proposal](../../../02_Proposal/首次見面時的成員身分驗證_Merkle名冊.md) · [Decision and trial plan in Chinese](../proposals/08_Merkle名冊查新與實驗計畫.md)

## Decision

Keep the roster proposal as an engineering comparison. The earlier 52.4% figure compares proof digests only against root reconstruction with eight synthetic leaves. It says nothing about priority or total airtime. It was not rerun here. Two broad claims fail. The exact composition and a new storage variation have limited evidence. No validation priority is claimed.

| Claim and checked record | Verdict | Strongest evidence | Defensible statement |
|---|---|---|---|
| [First omission of known path suffix](audit/R6_01.json) | REFUTED G1 | A | Reuse an existing proof reduction principle. |
| [First UAV membership use of Merkle paths](audit/R6_02.json) | REFUTED G1 | B | Use a known application category. |
| [First-contact reciprocal truncation from personal paths](audit/R6_03.json) | LIMITED G2 | A, B, C, D | Derive the cutoff from two roster positions without prior contact. No inspected passage settled priority for all conditions together. |
| [Same-width public-key substitution](audit/R6_04.json) | LIMITED G2 | D, E | Evaluate storing reconstructible input instead of the bottom hash. No priority claim. |
| [First experimental comparison](audit/R6_05.json) | UNASSESSED G0 | No dedicated search | Proposed validation only. |

## Mechanism comparison

M = present, D = differs, ? = not established by the inspected passage. The last column concerns the proposed additional change, not a prerequisite for the original claim. Primary texts were accessible and read selectively. A full access tag in a record does not imply every page was screened.

| Reference | Personal proof from same roster as peer | Shorten at a locally known subtree | Compute cut from two positions before any prior contact | Mutual live credential check | Reuse bottom slot for a public key |
|---|---|---|---|---|---|
| Original proposal | M | M | M | M by design | D |
| A. [RFC 7574, 2015, §5.3](https://www.rfc-editor.org/rfc/rfc7574.html#section-5.3) | D, chunks | M | D, receipt history | D, content integrity | ? |
| B. [A Post-Quantum Authentication and Key Agreement Scheme for Drone Swarms, 2025, §3.3, Fig. 3](https://doi.org/10.3390/electronics14173364) | D, edge verifier | D, root check | D | ? for two equal peers | ? |
| C. [A certificateless identity authentication scheme for UAVs via blockchain sharding, 2026, §4.4](https://doi.org/10.1016/j.jnlest.2026.100346) | ? | D, full shard update | D, path from KC | ? | ? |
| D. [Ephemeral Keys Authenticated with Merkle Trees and Their Use in IoT Applications, 2021, §§3–4](https://doi.org/10.3390/s21062036) | D, ephemeral keys | D, path to root in §3 | ? | ? | D, proof hashes |
| E. [EDHOC, RFC 9528, 2024, §§3.5, 6, 9.1](https://www.rfc-editor.org/rfc/rfc9528.html#section-3.5) | ? | ? | ? | M, method 0 | ?, prior credential reference only |

A is the strongest challenge. Its example identifies the hashes already available after the receiver has acknowledged chunks 0 and 1. For chunk 7 the upper branch can be omitted. Given an equal known subtree, verifying at that subtree is the same mathematical operation as the proposal. In the no-acknowledgment case the cited rule lacks that input. The proposed preloaded path supplies it. E already permits credential references. Neither reference establishes the entire new combination. B and C show why an application label or blockchain terminology cannot carry the contribution.

## Search and screening

Cutoff 2026-12-14, Taiwan. One model. No independent reviewer, journal, experiments or external submission. English and Chinese, no date or domain filter. Civil IoT credentials, Merkle inclusion and related caching in other disciplines. Include primary standards, drafts and research describing input, state or transmitted proof. Generic blockchain mentions and protocol names without matching operations do not settle a claim. Web results and arXiv retrieval summaries were leads only. Direct reads of A–E above and [RFC 9162 §2.1.3](https://www.rfc-editor.org/rfc/rfc9162.html#section-2.1.3), [RFC 8032 §5.1](https://www.rfc-editor.org/rfc/rfc8032.html#section-5.1) and [Bitcoin header format](https://developer.bitcoin.org/reference/block_chain.html) informed the comparison and representation assumptions.

22 queries, 419 returned text blocks including duplicates. Screened short excerpts at ranks 1, 2, 3 and 6 per query (88 positions), plus selected Q5 leads 4, 5 and 15. Q5 also received a title scan. Blocks are not unique papers. Merge by RFC, DOI, then title and year, e.g. Q5/15 and Q9/1, Q5/5 and Q21, mirror copies of RFC 7574 and Q14. Five distinct comparison records above, three background checks. Numbers of unique papers across all hits, of unread papers and of abstracts inspected as complete abstracts are unknown. Q1–8 suggested known-node caching and path overlap. Q9–12 added the closest direct streaming and UAV baselines. Q13–22 tested replacement of a stored hash by its input and followed citation leads. The attempted forward and backward searches mostly returned mirrors or index pages. No completed citation graph, exhaustive patent search, subscription indexes, or independent screening. Grades deliberately reflect these limits. Stop at 22 targeted queries plus passage checks. A source describing reciprocal proofs at enrollment, or an implementation storing a sibling key in lieu of its digest, would most change the judgment. Next inspect full texts and citing works on key directories, symmetric proof reuse and credential caching.

| ID | Source | Route | Blocks | Literal query |
|---|---|---|---:|---|
| Q1 | Web search | exact | 18 | "Merkle" "own authentication path" mutual authentication proofs reduce size devices tree |
| Q2 | Web search | terms | 18 | "Merkle" "own proof" shorter paths authentication witness compression cached proof peers common prefix |
| Q3 | Web search | semantic | 22 | two leaves Merkle tree verify second leaf using first proof send only nodes up to lowest common ancestor membership certificate authentication device |
| Q4 | Web search | cross | 18 | "Merkle" "shortened" authentication paths caching common subtree shortened hash chains multicast digital signature Wong Lam cached nodes |
| Q5 | Web search | terms | 22 | Merkle tree wireless sensor network "authentication path" mutual authentication IoT group membership communication Merkle proofs shorter local path drone member |
| Q6 | Web search | terms | 18 | 默克爾樹 身分認證 認證路徑 共用 節點 縮短 無人機 交互認證 |
| Q7 | arXiv search | semantic | 12 | Merkle authentication paths proof compression membership caching common ancestor secure group communications |
| Q8 | Web search | challenge | 24 | "Merkle" cache validated hash stop verification first known node certificate validation cached hash Wong Lam packet authentication shorter proofs bandwidth verifier |
| Q9 | Web search | exact | 18 | "Merkle tree" UAV "mutual authentication" authentication path UAVs public keys membership root drones verification authentication path drones |
| Q10 | Web search | challenge | 20 | "merkle" "authentication path" lowest common ancestor shorter proof receiver leaves cached certificate peer sibling hashes authentication bandwidth "Merkle" |
| Q11 | Web search | cross | 18 | "proof layers" common ancestor bit torrent hash request merkle proof omit levels recursive cached node BEP52 |
| Q12 | Web search | exact | 18 | "RFC 7574" section 5.3 peer to peer HAVE uncle hashes previous peer proof root optimization |
| Q13 | Web search | challenge | 20 | Merkle tree "sibling public key" authentication path leaf storing public key in place of hash proof size compressed keys Merkle inclusion authentication |
| Q14 | Web search | semantic | 20 | "public keys" merkle authentication path replace leaf hash raw public key instead of hashing sibling public key caching membership certificate savings key lookup Merkle IoT |
| Q15 | Web search | terms | 19 | "sibling leaf" "public key" Merkle tree authentication path "instead of" key hashes verification sibling public keys |
| Q16 | Web search | cross | 26 | "Merkle tree" raw leaf value instead of leaf hash sibling preimage authentication paths data public keys verifying adjacent leaves compression |
| Q17 | Web search | forward | 18 | "RFC 7574" "uncle hashes" authenticated streaming Merkle verification improvements cached hashes receiver integrity |
| Q18 | Web search | exact | 23 | Merkle 1980 public key cryptosystems tree authentication 1987 digital signature Merkle tree Bitcoin developer guide merkle root block headers |
| Q19 | Web search | challenge | 25 | "authentication path" Merkle leaf preimage instead of hash sibling public key authentication compression certificate prefetch Ed25519 public key cache IoT |
| Q20 | arXiv search | terms | 12 | "Merkle" "adjacent" keys proof optimization public key certificates storing the sibling public key Merkle key directory membership |
| Q21 | Web search | exact | 18 | "A certificateless identity authentication scheme for UAVs via blockchain sharding" DOI |
| Q22 | Web search | backward | 12 | "RFC 7574" "DECADE" peer to peer streaming Merkle tree "PPSPP" swift low overhead hashes history drafts authentication |

ResearchLoop check_audit.py accepted all five records after lowering the first two coverage labels to G1. It checks internal consistency, not novelty. Trial M6-T1 is a plan only.
