# Datasheet for the scored benchmark

**Purpose and unit.** HerbLens-VN measures classification of introduced species and rejection of previously unseen plant species under a fixed support budget. A sample is indexed by its SHA-256 and taxon key. A condition specifies tier, episode, novel shot count and session, with classifier and scorer where applicable.

**Source and selection.** The authors selected medicinal taxa and image records from Viet Medi Species 2026, checked the stored exact and perceptual hash ledgers, assigned supports and split the known and unknown queries. The immutable RC4 member `manifests/herblens_final_v1_datasheet.md` describes source filtering, duplicate checks, historical exclusions and quality flags at manifest construction time. The attestation in the supplement records the subsequent targeted EVAL.

| Tier | Species | Sessions including S0 | Unique image SHA-256 entries in tier |
| --- | ---: | ---: | ---: |
| T100 | 100 | 9 | 8,650 |
| T200 | 200 | 19 | 15,650 |
| T500 | 500 | 34 | 36,650 |

**Assignment.** The tiers share species and sessions. S0 has 60 base species with ten support images each per episode. Sessions 1–8 introduce five species each, 9–18 introduce ten each, and 19–33 introduce twenty each. Five SHA-disjoint support episodes use nested 1-, 5- and 10-shot novel supports. Each known species contributes 5 SELECT, 5 CAL and 10 EVAL queries. Unknown Plantae cohorts contain 30, 50 and 60 species respectively, with 10 queries per species. The primary T500 endpoint has 5,000 known and 600 unknown images per episode. A separate cohort contains 250 images of 25 fungal taxa. The primary 930-condition analysis uses plant unknowns.

**Contents and joins.** RC4 contains relative image references, taxonomic metadata, frozen assignments and predictions. The supplement contains tabular derivatives. In endpoint predictions, `episode,image_sha256` is unique, `predicted_species` is a known taxon key, `confidence` is a finite score and `accepted` uses the archived hexadecimal threshold. `correct_top1` is empty for unknowns. Use `tier,episode,shot,session` to join CAL to EVAL and add `bank,score` to identify an ablation cell. Missing selective accuracy denotes zero accepted known queries. Five predictions for the same SHA across episodes are repeated measures.

**Limits.** Source-image rights vary by media item. The assets contain no original images, model weights or feature caches. Plant/observation identity is unavailable. Hash matching establishes file identity, with possible dependence between photos of one plant. Pretraining overlap, external-site transfer, recipient recovery of the exact original bytes and field use remain unverified. UFAR is an empirical rate on a particular unknown cohort. Base and unknown taxonomic strata, fixed episodes and a previously observed EVAL limit inference. The benchmark has no clinical or consumption-use validation.

**Maintenance.** Keep the original ZIPs and component identities when citing this version. A changed file set requires its own version and checksums. See the [rights and attribution](THIRD_PARTY_NOTICES.md).
