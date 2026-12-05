# HSC PDR3 AnaCal shear catalog — v2

anacal/fpfs shear measurement on the HSC PDR3 wide coadds (g,r,i,z,y; detection and shape on r,i,z),
406 tracts in six fields (GAMA09H, GAMA15H, HECTOMAP, VVDS, WIDE12H, XMM), run through the same xlens
pipeline as DP2. Paths below are relative to the HSC_PDR3 data directory on NERSC.

| document | contents |
|---|---|
| [null_tests.md](null_tests.md) | mean shear vs PSF, photometry, depth/survey properties, shape, position |
| [maps.md](maps.md) | HealSparse maps of area, number density and survey properties |
| [photoz.md](photoz.md) | FlexZBoost photo-z: training, test-set metrics, catalog columns |
| [treecorr_example.py](treecorr_example.py) | loading the release and correlating it with TreeCorr |

| stage | path | contents |
|---|---|---|
| measurement | `process-v2/<field>/<tract>/<patch>.fits` | 21,079 patch catalogs, per-object PSF with the per-tract PSF-model correction (below) |
| merge | `merge-v2/<field>/<tract>.fits` | 398 tract catalogs, **121.1 M detections**, S/N²-weighted band combination (unweighted shapes) |
| patch selection | `patch_properties-v2.fits`, `patch_selection-v2.fits` | per-patch average survey properties and the patch cuts ([selection](#selection)) |
| merge with patch cuts | `merge-v2_withcut/<field>/<tract>.fits` | the 18,448 passing patches: 107.6 M detections |
| diagnostics | `diagnostics-v2/`, `figures-release-v2/` | per-tract null-test sums and stacked figures — [null tests](null_tests.md) |
| **release** | `release-v2/<field>/<tract>.fits` | **379 tract files, 61,237,002 objects** (`sel_0`) + 546,633 rows selected only under a ±0.01 shear (61,783,635 rows), 336 columns, w_opt applied, `e1`/`e2`/`response`, `sel_*` and the extinction (`<b>_a_ext`, `<b>_mag_gauss2_dered`) added |
| extinction | `extinction-v2/<field>/<tract>.fits` | row-aligned with the release: `object_id`, `a_g…a_y` — see [Extinction](#extinction) |
| photo-z | `release-pz-v2/<field>/<tract>.fits`, `<tract>_pdf.npy` | row-aligned with the release: point estimates for the 5 shear variants, unsheared p(z) — see [photoz.md](photoz.md) |
| randoms | `random/v2/<field>/<tract>/<x>,<y>.fits` | 140.9 M randoms, 100 per arcmin² of unmasked area — see [Randoms](#randoms) |
| maps | `maps-v2/hsc_v2_<name>.hsp` | HealSparse, nside 1024 — see [maps.md](maps.md) |

## What changed from v1

| | v1 | v2 |
|---|---|---|
| noise-bias correction | renoising with an equal-variance noise image | spectral renoising (c = 0.1): far less added noise in the shapes |
| shape kernel | fixed | per band and patch: √2 × PSF-derived width × √1.1 |
| PSF model | HSC PSF as is | per-tract mean residual of the PSF stars, weighted by (m − 14), added to every source's PSF (r, i, z), unit-normalised |
| optimal weight | applied by the merge | applied by the release builder (`scripts/step8_release_v2.py`); refitted with R_sel included |
| survey-property cuts | per object | per **patch**, on the patch averages ([selection](#selection)) |
| objects | 40.997 M | **61.237 M** at the same per-object noise (σ(We)/⟨R⟩ without R_sel 0.3623 vs 0.3612) |

## Shape catalog (`release-v2`)

One row per primary detection passing the [selection](#selection) as measured or under a shear g₁ or g₂ = ±0.01
(`sel_*`); **the sample is `sel_0`**. `<b>` is `hsc_g` … `hsc_y`.

| column | meaning |
|---|---|
| `ra`, `dec` | sky position [deg] |
| `object_id`, `tract_id`, `patch_x`, `patch_y` | provenance; bootstrap over `tract_id` |
| **`e1`, `e2`** | weighted ellipticity **e = wsel · fpfs1_e = wsel · w_opt · ε** — what the estimator consumes |
| **`response`** | ½ Σᵢ (wsel ∂fpfs1_eᵢ/∂gᵢ + fpfs1_eᵢ ∂wsel/∂gᵢ): shape, weight and detection responses |
| **`sel_0`**, `sel_1p`, `sel_1m`, `sel_2p`, `sel_2m` | passes the selection as measured / with every cut quantity shifted by ±0.01·dx/dg₁ or dg₂ (header `SELDG`) |
| `fpfs1_e1`, `fpfs1_e2` | optimally weighted band-combined FPFS ellipticity **w_opt·ε**, WCS-corrected |
| `fpfs1_de{1,2}_dg{1,2}` | ∂(w_opt ε)/∂g = w_opt ∂ε/∂g + ε ∂w_opt/∂g |
| `wsel`, `dwsel_dg{1,2}` | detection weight and its response |
| `fpfs1_s2n`, `fpfs1_ds2n_dg{1,2}` | band-combined S/N and response |
| `fpfs1_m00`, `fpfs1_m20` (+ `dm*_dg{1,2}`) | band-combined moments; `trace = (m00+m20)/m00` |
| `esq`, `desq_dg{1,2}` | **unweighted** ε₁²+ε₂² (what f₂ is defined on) and its response |
| `n_mask_base`, `n_mask_discontinuity` | Gaussian-weighted masked fraction (bit 0) and INEXACT_PSF fraction (bit 1) |
| `bkg`, `dbkg_dg{1,2}` | local background and response |
| `<b>_flux_fpfs1`, `_err`, `<b>_s2n_fpfs1`, `<b>_mag_fpfs1` (+ `d*_dg{1,2}`) | per-band FPFS photometry (kernel follows the PSF) |
| `<b>_flux_gauss{1,2}`, `<b>_mag_gauss{1,2}` (+ `_err`, `d*_dg{1,2}`) | fixed Gaussian apertures, σ = 0.55″ / 0.70″, on the image reconvolved to a 0.4″ Gaussian PSF — use gauss2 for magnitudes and colours |
| `<b>_a_ext`, `<b>_mag_gauss2_dered` | Galactic extinction a_b ([Extinction](#extinction)) and the dereddened gauss2 magnitude `mag_gauss2 − a_b` used by the cuts |
| `<b>_n_inputs` | Gaussian-weighted visit count over the source |
| `<b>_ext_shapeHSM_HsmPsfMoments_{xx,yy,xy,flag}` | PSF second moments, **arcsec²** (FWHM = 2.3548·√((xx+yy)/2)) |
| `<b>_ext_shapeHSM_HigherOrderMomentsPSF_{03..40}` | PSF moments up to 4th order |

The weight is w_opt = f₁(`fpfs1_s2n`) · f₂(`esq`), f₁(s) = 1.6152 · (s/50)^0.0875 / [1 + (10.358/s)^1.5549],
f₂(v) = exp(−v/0.12334) (header `WOPTPARS`). A refit on this selection, with the selection response
included in ⟨R⟩, gives the same σ(We)/⟨R⟩ to four digits (0.3632 held out). On the whole release
σ(We)/⟨R⟩ = **0.3651** with R_sel in ⟨R⟩ (0.3623 without), against 0.4031 for the detection weight alone. Adding a trace dependence does not help (0.3630).

## Per-object shear

g = Σ e / Σ (response + R_sel) for a sample, never a mean of per-object ratios. R_sel, the response
of the hard cuts (magnitudes, colours, r/i/z S/N, trace; every cut variable shifted by ±dg·dx/dg),
is **−0.76% of ⟨response⟩** for the whole release (R_sel ≈ −0.0019 per object, ⟨response⟩ = 0.247).
The magnitude and colour cuts use the dereddened magnitudes; a_b does not respond to shear, so their
responses are those of `mag_gauss2`.
The patch-level cuts, masks and field cuts do not respond to shear. From the release,
R_sel = ½ Σⱼ (Σ_{sel_jp} eⱼ − Σ_{sel_jm} eⱼ) / (2 · 0.01 · N_{sel_0}); for a subsample, apply its own cuts to each
variant (sheared photo-z: `zbest_1p` … in `release-pz-v2`) and use the same formula
([treecorr_example.py](treecorr_example.py)). Errors: bootstrap over **tracts**.

Whole release: ⟨γ₁⟩ = (−0.17 ± 0.13)×10⁻³, ⟨γ₂⟩ = (+0.09 ± 0.14)×10⁻³.

| field | tracts | N | unmasked area [deg²] | n [arcmin⁻²] | ⟨γ₁⟩ [10⁻³] | ⟨γ₂⟩ [10⁻³] |
|---|---|---|---|---|---|---|
| GAMA09H | 81 | 11.38 M | 78.4 | 40.3 | −1.09 ± 0.25 | −0.49 ± 0.31 |
| GAMA15H | 40 | 6.99 M | 39.5 | 49.1 | −1.17 ± 0.36 | +1.15 ± 0.43 |
| HECTOMAP | 35 | 5.10 M | 32.5 | 43.6 | −0.50 ± 0.42 | −0.40 ± 0.36 |
| VVDS | 88 | 13.82 M | 88.1 | 43.6 | +0.21 ± 0.28 | +0.51 ± 0.29 |
| WIDE12H | 114 | 20.28 M | 128.2 | 43.9 | +0.62 ± 0.23 | −0.32 ± 0.24 |
| XMM | 21 | 3.67 M | 24.7 | 41.3 | −0.70 ± 0.52 | +1.24 ± 0.63 |
| **all** | **379** | **61.24 M** | **391.4** | **43.5** | **−0.17 ± 0.13** | **+0.09 ± 0.14** |

The per-field offsets are flat in size (trace) and magnitude: an additive term to budget, not a PSF
effect ([null tests](null_tests.md)).

## Selection

Patch level, on each patch's **average** over its objects (`scripts/patch_cuts_v2.json`): PSF FWHM 0.44–1.2″ in
g, r, i, y and 0.48–1.2″ in z; |⟨e₁⟩|, |⟨e₂⟩| < 0.15 and |⟨e4₁⟩|, |⟨e4₂⟩| < 0.030 (PSF, all bands);
⟨size4⟩ > 2.11 in z; `n_inputs` 3–10 in g, r, z, y and 3–15 in i. 18,448 of 20,730 patches pass.

Object level: dereddened `mag_gauss2_dered` i < 25.5, g < 28, r < 27, z < 26.5, y < 27.5; |g−r|, |r−i|,
|i−z|, |z−y| < 2 (dereddened gauss2); `s2n_fpfs1` > 3 in r, i, z; trace > 0.05; `n_mask_base` < 0.035. **No |ε| cut** (f₂ replaces it).

Sky: XMM dec ≤ −3.0 (removes the coherent γ₁ offset north of it); GAMA09H tracts 9072–9074, 9315, 9316
(a low-density hole); the GAMA09H region 132.5 < RA < 140, 1.6 < Dec < 5 deg excluded by the HSC Y3
cosmic-shear analysis (Li et al. 2023, arXiv:2304.00702) — removed **by position** from every v2 product
(`exclude_regions` in `config/field_cuts_withcut.json`; the 8 tracts fully inside it, 10044–10047 and
10286–10289, also leave the tract-patch list); and 13 patches that only form islands cut off from the main footprint (one
connected region per field, two in HECTOMAP; the last, GAMA15H 9372:2,0 at RA 216.7, Dec −1.45, also leaves
the tract-patch list).

| stage | objects |
|---|---|
| merged detections | 121,138,111 |
| in the passing patches | 107,610,525 (88.8%) |
| **release** | **61,237,002** (50.6%) |

Footprint: 506 deg² of occupied 3.4′ pixels, **391.4 deg² unmasked** (from the randoms) — 43.5 galaxies
per unmasked arcmin².

## Extinction

`extinction-v2/<field>/<tract>.fits`, row-aligned with the release: `a_b = R_b·E(B−V)_SFD98 +
b_mag_offset(tract, patch)` with R = (3.240, 2.276, 1.633, 1.263, 1.075) plus PDR3's per-patch
stellar-sequence zero-point offset (`mag_offsets.csv`); missing or placeholder offsets set to 0 — the
v1 recipe. The release also carries a_b itself (`<b>_a_ext`) and `<b>_mag_gauss2_dered = mag_gauss2 − a_b`.

## Randoms

`random/v2/<field>/<tract>/<x>,<y>.fits`, one file per release patch: the HSC pipeline randoms
(100 per arcmin², i band) restricted to `detect_isPrimary`, the release patches and field cuts, and
the v2 mask — bit 0 of `systematics-v1/<field>/<tract>/mask_<patch>.fits` not set at the random's own pixel.
Columns `id, ra, dec, tract, patch_x, patch_y, x, y, i_n_inputs, adjust_density`. 140,907,399 randoms
= 391.4 deg². The galaxies instead cut the Gaussian-weighted masked fraction (`n_mask_base` < 0.035),
so near mask edges they are removed slightly more aggressively than the randoms.
