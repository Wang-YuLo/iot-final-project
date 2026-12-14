# Search record | 2026-12-12, Taipei

## Method and access

R3 and R4 used targeted English queries in Web Search and Literature Search (arXiv). The source cutoff is the review date. Search scope covers general authentication, membership, credentials and records. Retain primary specifications and research papers that directly discuss the property, plus an explicitly delimited counterexample or survey. Exclude vendor promotion, duplicate formats, unrelated populations and missing-text claims. Search strings include any site restrictions. No extra date filter. The source links and evidence locators are in the corresponding numbered report and pre-measurement review.

For each new query, inspect the first returned batch. Sample positions 1, 2, 3 and 6 when available, with the last available position as fallback. Positions refer to blocks returned by the tool. They are neither the total results in an index nor a count of distinct studies. Record and merge alternate editions by work, cite the specific version used. Direct reads and within-document searches are separate from discovery queries. Access to a full text means selected relevant sections could be inspected. It never implies verification of the whole proof.

No exhaustive citation walk, patent review, paywalled database search, unpublished work, all-language search, or independent screening. Counts of distinct publications across all returned records, all abstracts read and all full texts reviewed are unknown. Two novelty ledgers name the directly verified counterexamples individually. A retrieval failure or a weak result does not falsify a hypothesis. The stop rule is decisive prior evidence for the narrow first-use claims and a bounded check of rival explanations for the trials.

## R3 | 12 queries, 183 returned blocks, 45 positions screened

| ID | Route and index | Returned blocks | Screened positions | Exact query | Disposition and new concept |
|---|---|---:|---|---|---|
| S31 | exact · Web | 16 | 1, 2, 3, 6 | `site:rfc-editor.org RFC 9382 SPAKE2 security considerations password offline dictionary online assumptions` | SPAKE2 versions merged under RFC 9382. SPAKE2+ excluded as different model. |
| S32 | terms · Web | 17 | 1, 2, 3, 6 | `site:rfc-editor.org sharing pre shared key group authentication impersonation compromise TLS 1.3 RFC 9257` | Shared-credential scope from RFC 9257. Mirrors merged. Not evidence of a PAKE flaw. |
| S33 | challenge · Web | 18 | 1, 2, 3, 6 | `site:rfc-editor.org RFC EDHOC 9528 key compromise impersonation mutual authentication identity protection policy` | EDHOC versions merged. Context on mutual authentication, not the chosen M2 exemplar. |
| S34 | cross · Web | 22 | 1, 2, 3, 6 | `anonymous credentials selective disclosure linkability revocation proof possession W3C bbs security privacy holder binding anonymous credentials attributes` | Web platform API drafts were weaker evidence for holder binding. Followed W3C data model and BBS instead. |
| S35 | forward · Web | 16 | 1, 2, 3, 6 | `"secret handshake" Balfanz unlinkable revocable backward unlinkability 2025 RSH BU` | RSH-BU and revocable handshake leads only. Publisher access failed on RSH-BU. Use original text and JKT for supported boundaries. |
| S36 | exact · Web | 15 | 1, 2, 3, 6 | `"A2RID" anonymous direct authentication commercial privacy proof revocation Wisse` | A²RID copies merged, application at abstract level only. No absence inference from keyword misses. |
| S37 | forward · arXiv | 1 | 1 | `"private mutual authentication" "Wu" privacy discovery authentication IoT 2016 private service discovery policy assumptions` | Wu et al. preprint. Merge with author PDF found via S310. Terms route in the audit. |
| S38 | semantic · Web | 17 | 1, 2, 3, 6 | `site:w3.org/TR/vc-data-model-2.0 holder subject valid verifiable credential authorization trust revocation` | W3C VC 2.0 subject vs holder definition. Deduplicate dated and current versions. |
| S39 | cross · Web | 13 | 1, 2, 3, 6 | `site:nist.gov digital authentication phishing authentication intent replay resistance key compromise non exportable authentication device 800-63b-4` | NIST human-authentication literature is context. Do not transfer human intent to autonomous observations. |
| S310 | exact · Web | 14 | 1, 2, 3, 6 | `"Privacy, Discovery, and Authentication for the Internet of Things" mutual authentication identity authorization policies cannot discover each other before first interaction Wu Boneh` | Named primary work and mirrors. One direct match, Wu et al. (2016). Exclude similar names without the same evidence. |
| S311 | semantic · Web | 18 | 1, 2, 3, 6 | `two smart devices never met each wants to reveal who it is only to authorized counterparts without a prearranged password private discovery` | Semantic follow-up after checker failure, confirms Wu et al. again. Social-contact comparisons are outside scope. |
| S312 | challenge · Web | 16 | 1, 2, 3, 6 | `non-transferability credentials anonymous credential sharing copy software transferred holder binding non-transferable Camenisch Lysyanskaya limitations` | Post-trial challenge on transferability, keep Pape survey as a limited historical counterpoint. |

## R4 | 11 queries, 185 returned blocks, 41 positions screened

| ID | Route and index | Returned blocks | Screened positions | Exact query | Disposition and new concept |
|---|---|---:|---|---|---|
| S41 | exact · Web | 26 | 1, 2, 3, 6 | `blockchain certificate revocation status management CertChain blockchain PKI published revocation certificates decentralized original paper` | Adja et al. online copies merged, direct earlier application. CertChain lead unnecessary for the narrow first-use verdict. |
| S42 | terms · Web | 27 | 1, 2, 3, 6 | `distributed ledger public key infrastructure PKI key revocation registration decentralized certificates Certcoin blockchain MIT` | Certcoin is an adjacent PKI example. CertLedger at rank 6 was directly relevant and checked. |
| S43 | semantic · Web | 24 | 1, 2, 3, 6 | `how can several organizations publish that a digital certificate is no longer valid in a common tamper evident history instead of central authority bitcoin ethereum blockchain` | Semantic discovery returned general certificate management and adjacent documents. No decisive match in sampled items. |
| S44 | cross · Web | 10 | 1, 2, 3, 6 | `site:nist.gov NISTIR 8202 blockchain limitations oracle problem real world data integrity permissioned networks trusted` | Retain NISTIR 8202 on external inputs. Merge mirrors, exclude glossary. |
| S45 | challenge · Web | 18 | 1, 2, 3, 6 | `site:w3.org/TR bitstring status list possible old status cached freshness revocation validity ttl revocation future offline verification` | Multiple W3C versions. Use the recommendation linked in R4 for refresh semantics. |
| S46 | challenge · Web | 23 | 1, 2, 3, 6 | `blockchain freshness stale views offline clients ledger recent state cannot know latest state blockchain light client offline proof freshness research` | Counterevidence on replication and limited views. No borrowed performance estimate. Nature access error excluded. |
| S47 | forward · arXiv | 1 | 1 | `strong consistency blockchain certificate revocation freshness PKI audit offline verification stale data public ledger CertLedger blockchain certificates` | One CertLedger result. Merge with S42 and inspect client view assumptions in full text. |
| S48 | cross · Web | 17 | 1, 2, 3, 6 | `site:rfc-editor.org certificate transparency append-only consistency does not prevent misissuance 9162` | RFC 9162 canonical. Older RFC 6962 and alternate formats merged or superseded. |
| S49 | terms · Web | 12 | 1, 2, 3, 6 | `site:hyperledger-fabric.readthedocs.io membership identity provider trust certificate authority MSP permissioned blockchain users` | Use release 2.5 Fabric security model as one example. Production documentation outside scope. |
| S410 | semantic · Web | 12 | 1, 2, 3, 6 | `"Do you need a Blockchain" Wust Gervais multiple writers trusted third party decide 2018 pdf` | Wüst and Gervais, merge author and repository versions. Read original framework rather than presentation slides. |
| S411 | learning · Web | 15 | 1, 2, 3, 6 | `site:rfc-editor.org RFC 6960 thisUpdate nextUpdate producedAt status known correct revocation freshness interval latest` | Post-trial return to time semantics. RFC 6960 §2.4, canonical HTML. Other renderings and high-volume profile unnecessary. |

## Cross-checks outside the ranked sample

R3 reused named standards and texts from R1 and R2, including the original Balfanz definition and fairness caveat, the Wu author version, original RFCs and W3C texts. Searches inside some documents did not locate an individual keyword. No property is classified as absent for that reason. R4 examined the CertLedger contributions, Fig. 3 and discussion of client headers, the Adja et al. contribution list, NISTIR 8202 §7.3, Wüst and Gervais §3, RFCs 9162 and 6960, and the W3C and Fabric passages cited in the report. R4 also uses the previously reviewed RFC 5280. None of the duplicated arXiv records is an independent confirmation.

## Earlier queries recovered from session context

R1 and R2 are retrospective. These are retained discovery queries, not a claim of complete historical screening. Limits are the earlier preview sizes where recoverable. One arXiv result was available for R1-Q5. Do not infer a full-text read from a preview. Source-level interpretations and prior decisions are in the first two reports. The earlier records do not establish exact search dates for every query. The revocable handshake lead lacked full proof review. A blocked PMC page was replaced by the publisher text in R2. An interface requiring manual comparison was not retained as a solution to the later unattended case.

| ID | Index | Preview limit | Retained query |
|---|---|---:|---|
| R1-Q1 | Web | 5 | `secret handshakes from pairing-based key agreements Balfanz group membership affiliation hiding revocation unlinkable group 2003` |
| R1-Q2 | Web | 3 | `site:rfc-editor.org TLS 1.3 client certificate optional CertificateVerify proves possession identity RFC 8446 certificate authentication authorization` |
| R1-Q3 | Web | 3 | `site:rfc-editor.org RFC 9382 SPAKE2 password authenticated key agreement shared password mutual authentication key confirmation` |
| R1-Q4 | Web | 4 | `site:csa-iot.org matter case pase operational certificates node commissioning fabric mutual authentication setup passcode` |
| R1-Q5 | arXiv | 5 | `private mutual authentication service discovery IoT device group affiliation privacy secret handshake` |
| R1-Q6 | Web | 4 | `"Private Mutual Authentication" "IoT" service discovery Wu Taly Boneh practical implementation policies privacy` |
| R1-Q7 | Web | 5 | `affiliation hiding authenticated key exchange secret handshakes unlinkability group credential revocation acknowledgments critiques Balfanz handshake linkable` |
| R1-Q8 | Web | 3 | `site:rfc-editor.org EDHOC RFC 9528 mutual authentication identity protection privacy active attackers` |
| R1-Q9 | Web | 4 | `"private mutual authentication" unlinkability "Wu" private service discovery efficient IoT authentication access policies 2023 OR 2024 OR 2025 OR 2026` |
| R1-Q10 | Web | 4 | `two devices that have never met do they have a group in common without revealing other groups private handshakes matching certificates IoT membership authentication` |
| R1-Q11 | Web | 2 | `site:rfc-editor.org authentication and authorization distinct resource access secure IoT network credential proof of possession scope ACE rfc 9200 access token` |
| R1-Q12 | Web | 4 | `site:bluetooth.com "Numeric Comparison" user same six digit comparison devices man in the middle confirm pairing security` |
| R1-Q13 | Web | 3 | `"Unlinkable and Revocable Secret Handshake" abstract doi authors "secret handshakes" switch affiliations` |
| R1-Q14 | Web | 2 | `site:usenix.org Privacy Discovery and Authentication for the Internet of Things Wu 2016 IoT identity policies mutual authentication` |
| R1-Q15 | Web | 5 | `"secret handshakes" fairness abort fair identification 2-party affiliation handshake mutual confirmation asymmetric protocol fair exchange` |
| R1-Q16 | Web | 2 | `site:rfc-editor.org definition implicit key authentication explicit key confirmation EDHOC key confirmation message RFC 9528 peer` |
| R2-Q1 | Web | 5 | `authentication impossible "no prior" trust over insecure channel two parties authentication no trusted third party cryptography prior shared information authenticated channel paper` |
| R2-Q2 | Web | 3 | `site:rfc-editor.org peer authentication "prior" opportunistic security identity unauthenticated encryption no prior knowledge server authentication RFC 7435` |
| R2-Q3 | Web | 3 | `site:rfc-editor.org authentication raw public keys identity binding public key out of band RFC 7250 7250 identity` |
| R2-Q4 | Web | 4 | `authentication "no pre-shared" "without a trusted third party" no prior trust assumption user interaction device pairing trust establishment out-of-band survey` |
| R2-Q5 | Web | 3 | `"A Lightweight Hybrid Authentication and Key Agreement Protocol for Decentralized" TTP identity binding out-of-band public key prior fingerprint` |
| R2-Q6 | Web | 4 | `hypothesis testing total variation type I type II error sum equal 1 probability measures same distribution lecture notes statistics simple testing total variation site:edu` |
| R2-Q7 | Web | 3 | `site:rfc-editor.org rfc "trust on first use" identity binding first connection memorized trust leap of faith peer attacks` |
