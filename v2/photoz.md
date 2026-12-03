# Photo-z — HSC PDR3 v2

[← back to README](README.md) · [null tests](null_tests.md) · [maps](maps.md)

FlexZBoost (grizy, gauss2) trained on reference redshifts matched to the **release-v2** detections;
project `photoz-v2/` (same recipe as v1, `photoz-v1/`).

## Catalog

`release-pz-v2/<field>/<tract>.fits`, **row-aligned with `release-v2`** (same `object_id` order), the
rows of `merge-pz-v2_withcut` (photo-z of every merged detection) selected by `object_id`.

| column | meaning |
|---|---|
| `object_id` | as in `release-v2` |
| `i_dered` | dereddened i: `hsc_i_mag_gauss2 − a_i` (the model was trained to i ≈ 25.5; flag beyond) |
| `zmode_0` | mode of p(z) |
| `z025_0`, `z160_0`, `z500_0`, `z840_0`, `z975_0` | 2.5 / 16 / 50 / 84 / 97.5 % points of the p(z) CDF |
| `zbest_0` | argmin of the risk with γ = 0.15 (xlens convention) |

Inputs: `hsc_<b>_mag_gauss2 − a_<b>` (`extinction-v2` / `extinction-merge-v2_withcut`), features
`[i, g−r, r−i, i−z, z−y]`, no magnitude errors; p(z) on 601 points over 0 < z < 6. Undistorted catalog
only: no sheared (1p/1m/2p/2m) photo-z and no stored p(z) (`scripts/step9_photoz.py --pdfs` writes them,
≈ 150 GB for the release).

## Training

| step | result |
|---|---|
| references | 1,998,788 redshifts assigned to the 387 release tracts (1.23 M spec, 0.73 M photo-z, 31 k grism) |
| crossmatch | **681,283 matches** (503 k spec, 161 k photo-z, 18 k grism); median separation 0.098″, 98.1% within 0.5″, no object matched twice |
| split / downsample / SOM | **305,639 training** objects; **100,000 test** objects resampled to the release population |
| model | `photoz-v2/data/rail_project_root/projects/hscy3_anacal/data/gold_hscy3_anacal_v0/model_inform_fzboost.pkl`, trained and applied in the same environment (scikit-learn 1.9, xgboost 3.2) |

## Test-set metrics

Bias = median (z_p − z)/(1 + z), σ_NMAD, outliers |Δz|/(1 + z) > 0.15. The test set is dominated by
GAMA09H (COSMOS photo-z references reach faint magnitudes); outside it σ_NMAD is 0.021–0.042.

| sample | estimator | bias | σ_NMAD | outliers | v1 (σ_NMAD / outliers)¹ |
|---|---|---|---|---|---|
| all references | zmode | −0.0020 | 0.071 | 27.5% | 0.083 / 30.1% |
| all references | zbest | +0.0037 | 0.070 | 26.8% | |
| spectroscopic (24,049) | zmode | −0.0031 | 0.028 | 11.7% | 0.033 / 12.6% |
| spectroscopic | zbest | −0.0029 | 0.028 | 11.2% | |

¹ v1: `check_model.py` on 20,000 v1 test objects (zmode); v2 on the same 20,000-object check: all 0.071 / 27.1%, spectroscopic 0.029 / 11.4%.

The p(z) are narrower than v1's at fixed magnitude: by ~14% at i < 24 and ~30% at i > 24.5 (half
width of the 16–84% interval). Their calibration (PIT) has not been tested yet; until it is, treat the
faint-end widths with care.

![photo-z vs reference](./figures/photoz/zphot_vs_zref.png)
![photo-z vs spectroscopic reference](./figures/photoz/zphot_vs_zref_spec.png)
![metrics vs i magnitude (zmode)](./figures/photoz/metrics_vs_imag.png)
![metrics vs i magnitude (zbest)](./figures/photoz/metrics_vs_imag_zbest.png)
![metrics vs i magnitude, spectroscopic (zmode)](./figures/photoz/metrics_vs_imag_spec.png)
![metrics vs i magnitude, spectroscopic (zbest)](./figures/photoz/metrics_vs_imag_spec_zbest.png)
