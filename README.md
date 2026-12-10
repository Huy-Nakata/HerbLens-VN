# HerbLens-VN

**HerbLens-VN v1.0.0** is a scored benchmark for few-shot class-incremental and open-set recognition of Vietnamese medicinal plants. Three nested tiers share 60 base species. The largest tier ends with 500 known species. Its primary endpoint comprises 5,000 known queries and 600 unknown plant queries evaluated under five fixed support episodes.

[Download v1.0.0](https://github.com/Huy-Nakata/HerbLens-VN/releases/tag/v1.0.0) · [Datasheet](DATASHEET.md) · [Citation](CITATION.cff)

| File | Contents |
| --- | --- |
| `herblens-benchmark-v1.0.0.zip` | Split manifests, episode assignments, frozen settings, v1 per-image predictions, aggregate results and verification tools. |
| `herblens-score-tools-v1.0.0.zip` | Standard-library evaluator for score replay and manifest-matched submissions. |
| `herblens-research-supplement-v1.0.0.zip` | Locked multi-prototype implementation, 2×2 ablation, 930 EVAL conditions, primary endpoint predictions and inference tables. |
| `SHA256SUMS` | Download checksums for all three ZIPs. |

At T500 S33, 10-shot, five-episode mean AUOSCR increased from 0.43461 for single-prototype B1 to 0.45874 for two centroids with a species-level margin. UFAR increased from 6.33% to 7.60%. EVAL had been inspected in earlier work. The benchmark measures performance on fixed image assignments. Independence at the plant or observation level remains unverified.

The public projection replaces one machine-specific path in the historical frozen configuration. The companion and supplement preserve the reported scores, thresholds, source and historical locks. [Reproduction guide](REPRODUCIBILITY.md) · [Release provenance](PROVENANCE.md)

Đoàn Nhật Huy and Trần Đình Quang. Project software is licensed under MIT. Eligible project-authored data and documentation are licensed under CC BY 4.0. The source dataset retains its own attribution. [Component terms](LICENSES.md) · [Credits](THIRD_PARTY_NOTICES.md)

## Cite the benchmark

N. H. Đoàn and Đ. Q. Trần, “HerbLens-VN: Few-Shot Class-Incremental and Open-Set Recognition of Vietnamese Medicinal Plants.” Zenodo, Dec. 09, 2026. doi: 10.5281/ZENODO.25017102. [Version DOI](https://doi.org/10.5281/zenodo.25017102) · [Zenodo record](https://zenodo.org/records/25017102) · [BibTeX](CITATION.bib)
