# Photo-z — HSC PDR3 v2

[← back to README](README.md) · [null tests](null_tests.md) · [maps](maps.md)

FlexZBoost (grizy, gauss2) trained on reference redshifts matched to the **release-v2** detections;
project `photoz-v2/`.

## Catalog

`release-pz-v2/<field>/<tract>.fits`, **row-aligned with `release-v2`** (same `object_id` order; all
61,783,635 rows, the `sel_1p … sel_2m` ones included), computed on the release itself
(`step9_photoz.py --pdfs`). `<s>` is `0` (as measured) or `1p`, `1m`, `2p`, `2m`: magnitudes shifted by
±0.01 · `dmag_gauss2_dg1` / `dg2`, i.e. the photo-z the object would have under a shear g₁ or g₂ = ±0.01
(for the selection response of a tomographic cut).

| column | meaning |
|---|---|
| `object_id` | as in `release-v2` |
| `i_dered` | dereddened i: `hsc_i_mag_gauss2 − a_i` (the model was trained to i ≈ 25.5; flag beyond) |
| `zmode_<s>` | mode of p(z) |
| `z025_<s>`, `z160_<s>`, `z500_<s>`, `z840_<s>`, `z975_<s>` | 2.5 / 16 / 50 / 84 / 97.5 % points of the p(z) CDF |
| `zbest_<s>` | argmin of the risk with γ = 0.15 (xlens convention) |

p(z) of the unsheared catalog: `release-pz-v2/<field>/<tract>_pdf.npy`, float32 array N × 601, row i = row i
of the release; columns on the grid `release-pz-v2/zgrid.npy` (0 ≤ z ≤ 6, step 0.01); each row integrates to 1.

Inputs: `hsc_<b>_mag_gauss2 − a_<b>` (`extinction-v2`), features
`[i, g−r, r−i, i−z, z−y]`, no magnitude errors; p(z) on 601 points over 0 ≤ z ≤ 6 (≈ 150 GB in all).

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

| sample | estimator | bias | σ_NMAD | outliers |
|---|---|---|---|---|
| all references | zmode | −0.0020 | 0.071 | 27.5% |
| all references | zbest | +0.0037 | 0.070 | 26.8% |
| spectroscopic (24,049) | zmode | −0.0031 | 0.028 | 11.7% |
| spectroscopic | zbest | −0.0029 | 0.028 | 11.2% |

The calibration of the p(z) widths (PIT) has not been tested yet; until it is, treat the faint-end
widths with care.

![photo-z vs reference](./figures/photoz/zphot_vs_zref.png)
![photo-z vs spectroscopic reference](./figures/photoz/zphot_vs_zref_spec.png)
![metrics vs i magnitude (zmode)](./figures/photoz/metrics_vs_imag.png)
![metrics vs i magnitude (zbest)](./figures/photoz/metrics_vs_imag_zbest.png)
![metrics vs i magnitude, spectroscopic (zmode)](./figures/photoz/metrics_vs_imag_spec.png)
![metrics vs i magnitude, spectroscopic (zbest)](./figures/photoz/metrics_vs_imag_spec_zbest.png)
