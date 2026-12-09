# Verify the download and replay recorded scores

Download the three ZIPs and SHA256SUMS from the same version. Run `sha256sum -c SHA256SUMS` in the download directory, or compare each output of PowerShell `Get-FileHash -Algorithm SHA256 *.zip` with the corresponding full digest.

Extract the benchmark, score tools and supplement to separate directories named `benchmark`, `companion` and `supplement`. With Python 3.11 or later, run the following commands from their parent directory.

```text
python -I -B benchmark/release.py verify benchmark
python -I -B benchmark/release.py verify companion
python -I -B benchmark/release.py verify supplement
python -I -B benchmark/audit_v1.py --root benchmark
python -I -B companion/score_condition.py --rc4 benchmark --tier 100 --session 8 replay --episode E1 --shot 5 --method teen --scorer B1
python -I -B supplement/verify_endpoint.py benchmark companion supplement
```

The example v1 condition gives AUOSCR 0.5198 and Top-1 0.618. The last command checks membership, correctness, acceptance and five stored metrics in each primary episode. No feature extraction is required. For new submissions, see the score tool README.

## Finding an estimate

Within the supplement, `post_review_v2/artifacts/targeted_margin_r1/` contains the SELECT grid and selection lock, 930 CAL thresholds in hexadecimal, the historical EVAL attestation, 930 EVAL rows, four ablation cells per condition and 28,000 endpoint predictions. Join by tier, episode, shot and session. At T500 S33 10-shot, pair predictions with the benchmark's SimpleCIL B1 records on episode and image SHA. Exclude fungi for the primary analysis. The five-test Holm family uses multi/margin minus B1. In `post_review_v2/artifacts/final_fscil_holm.csv`, the 27-test family uses TEEN minus SimpleCIL. Base Drop is in percentage points. The intervals are pointwise.

## Historical experiment identity

The public frozen JSON stores a portable relative locator in `model_identity.manifest_used`. Its file SHA differs from the file SHA used by the original runner. Historical selection locks, thresholds, manifest hashes and EVAL attestations still refer to the original experiment. The original runner must reject the public projected file if used as the exact private configuration. Retain this check when using the source.

Score-level replay works with these three archives. Rerunning the historical feature-based pipeline requires the byte-identical original configuration, authorized SHA-matching feature caches and original inputs. Re-running the original statistical runner also requires partition files and receipts in its research layout. The public projection records both config hashes in the benchmark's `PROJECTION.json`. The observed EVAL attestation is evidence from the historical run. No re-attestation is claimed for absent tensors.
