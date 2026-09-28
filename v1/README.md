# HSC PDR3 AnaCal shear catalog — v1

anacal/fpfs shear measurement on the HSC PDR3 wide coadds (g,r,i,z,y;
detection and shape on r,i,z), 406 tracts in six fields (GAMA09H, GAMA15H,
HECTOMAP, VVDS, WIDE12H, XMM), run through the same xlens pipeline as DP2.
Everything lives under `/global/cfs/cdirs/cosmo/users/xiangchl/HSC_PDR3/`.

| document | contents |
|---|---|
| [null_tests.md](null_tests.md) | mean shear vs PSF, photometry, depth/survey properties, shape, position; cluster tangential shear (positive control) |
| [histograms.md](histograms.md) | 1-D and 2-D distributions of the catalog quantities |

| stage | path | contents |
|---|---|---|
| measurement | `process-v1/<field>/<tract>/<patch>.fits` | 21,088 patch catalogs, per-object PSF, 393 columns |
| merge | `merge-v1_3/<field>/<tract>.fits` | 406 tract catalogs, **95.52 M detections**, S/N²-weighted band combination + optimal weight `w_shape` |
| diagnostics | `diagnostics-v1_4/`, `figures-v1_4/` | per-tract null-test sums and stacked figures under the release selection — [null tests](null_tests.md), [histograms](histograms.md) |
| cluster test | `cluster-test-v1_4/`, `figures-v1_4/cluster_shear.png` | γ_t around CAMIRA clusters, 0.1 < z < 0.2, three richness bins — [positive control](null_tests.md#clusters-positive-control) |
| **release** | `release_v1/<field>/<tract>.fits` | **386 tract files, 40,997,831 objects**, 232 columns, release selection applied, `e1`/`e2`/`response` added |

## Shape catalog (`release_v1`)

One row per primary detection passing the [selection](#selection) below.
`<b>` is `hsc_g`, `hsc_r`, `hsc_i`, `hsc_z`, `hsc_y`.

| column | meaning |
|---|---|
| `ra`, `dec` | sky position [deg] |
| `object_id`, `tract_id`, `patch_x`, `patch_y` | provenance; bootstrap over `tract_id` |
| **`e1`, `e2`** | weighted ellipticity **e = w ε** with `w = w_shape = wsel · w_opt` (detection weight × optimal weight) — what the estimator consumes |
| **`response`** | ½ Σᵢ (w ∂εᵢ/∂gᵢ + εᵢ ∂w/∂gᵢ): shape response + detection response + response of the smooth weight |
| `fpfs1_e1`, `fpfs1_e2` | unweighted band-combined FPFS ellipticity **ε₁, ε₂**, WCS-corrected |
| `fpfs1_de{1,2}_dg{1,2}` | ∂ε/∂g, including the response of the per-object band weights |
| `wsel`, `dwsel_dg{1,2}` | detection weight and its response |
| `w_shape`, `dw_shape_dg{1,2}` | `wsel · w_opt`, w_opt = f₁(S/N)·f₂(\|ε\|²), and its full response (detection + weight) |
| `fpfs1_s2n`, `fpfs1_ds2n_dg{1,2}` | band-combined S/N (same weights as the shape) and response |
| `fpfs1_m00`, `fpfs1_m20` (+ `dm*_dg{1,2}`) | band-combined moments; `trace = (m00+m20)/m00` |
| `esq`, `desq_dg{1,2}` | ε₁²+ε₂² and its response |
| `n_mask_base` | Gaussian-weighted masked fraction [0,1] (bit 0) |
| `n_mask_discontinuity` | INEXACT_PSF fraction (bit 1, never cut on) |
| `bkg`, `dbkg_dg{1,2}` | local background and response |
| `<b>_flux_fpfs1`, `_err`, `<b>_s2n_fpfs1`, `<b>_mag_fpfs1` (+ `d*_dg{1,2}`) | per-band FPFS photometry |
| `<b>_flux_gauss2`, `<b>_mag_gauss2` (+ `_err`, `d*_dg{1,2}`) | fixed-aperture Gaussian photometry — use for magnitudes and colours |
| `<b>_n_inputs` | Gaussian-weighted visit count over the source |
| `<b>_ext_shapeHSM_HsmPsfMoments_{xx,yy,xy,flag}` | PSF second moments at the source, **pixel²** (0.168″/px) |
| `<b>_ext_shapeHSM_HigherOrderMomentsPSF_{03..40}` | PSF moments up to 4th order |

Band combination: per object, ŵ_b ∝ (S/N)_b² over r, i, z (g, y excluded),
with dŵ_b/dg carried into every `*_dg*` column. `w_shape = wsel · w_opt`, w_opt = f₁ · f₂,
f₁(s) = 3 · (s/50)^0.059 / [1 + (14.03/s)^1.64],
f₂(v) = exp(−v/0.0875) · S(v; 0.565, 0.64) with S the quintic smooth step to
0 at |ε| = 0.8 — fitted to minimise std(e)/⟨R⟩ with the full response,
held-out gain 12.4% over `wsel` alone. The weight replaces the |ε| cut.

## Per-object shear

```python
g1 = sum(e1) / sum(response + response_sel)     # ratio of sums, never a mean of ratios
g2 = sum(e2) / sum(response + response_sel)
```

`response` carries the shape response, the detection-weight response and
the smooth-weight response. **`response_sel` (R_sel) — the ±γ response of
the hard cuts — is not a column**, because it depends on the sample. For
the whole release it is, per object,

| | value |
|---|---|
| ⟨response⟩ | 0.3577 |
| R_sel (½(R_sel,1 + R_sel,2)) | **−0.00263** (−0.73% of ⟨response⟩) |
| R_sel,1 / R_sel,2 | −0.00273 / −0.00252 |
| ⟨response⟩ + R_sel | 0.3551 |

computed the xlens way (`analysis/neff.py`): re-apply the hard cuts with
every cut variable shifted by ±dg·dx/dg (dg = 0.01) and take
(Σe|₊ − Σe|₋)/2dg. It comes from the S/N, trace and magnitude cuts; the
depth/seeing cuts and the tract exclusion have no shear response, and
there is no |ε| cut (its role is taken by the smooth `f₂`, whose response
is inside `dw_shape_dg*`). For a subsample (a tomographic bin, a
magnitude slice) recompute it from `merge-v1_3`, which carries the
shifted quantities. Errors: bootstrap over **tracts**, not objects.

### Example: TreeCorr

Define the per-galaxy shear of the **sample** first — one response for the
sample, never per object — then correlate `g1`, `g2` directly
([`treecorr_example.py`](treecorr_example.py) wraps this):

```python
import fitsio, numpy as np, treecorr

cat = fitsio.read(".../release_v1/XMM/8279.fits",
                  columns=["ra", "dec", "e1", "e2", "response"])
R_sel = -0.00263                                   # hard-cut response, whole release
R = cat["response"].mean() + R_sel                 # sample response
ra, dec = cat["ra"], cat["dec"]
g1, g2 = cat["e1"] / R, cat["e2"] / R              # per-galaxy shear; e2 not flipped

src = treecorr.Catalog(ra=ra, dec=dec, g1=g1, g2=g2, ra_units="deg", dec_units="deg")

gg = treecorr.GGCorrelation(min_sep=1, max_sep=200, nbins=15, sep_units="arcmin")
gg.process(src)                                    # xi_+ = gg.xip, xi_- = gg.xim

lens = treecorr.Catalog(ra=lens_ra, dec=lens_dec, ra_units="deg", dec_units="deg")
ng = treecorr.NGCorrelation(min_sep=0.2, max_sep=100, nbins=15, sep_units="arcmin")
ng.process(lens, src)                              # gamma_t = ng.xi, gamma_x = ng.xi_im
```

`g1`, `g2` already carry the weight, so TreeCorr gets unit weights; `e2`
enters unchanged because `MergePipe` has rotated the shape into the sky
frame. For tract-bootstrapped errors keep the raw per-tract sums
(`xi * npairs`) and divide by the stacked response once at the end, as
`scripts/cluster_shear.py` does.

## Selection

Applied in `release_v1` and in the diagnostics; cumulative over the
95,522,639 detections of `merge-v1_3`.

| group | cut | keeps (cumulative) |
|---|---|---|
| basic | `hsc_i_mag_gauss2` < 25.5, `fpfs1_s2n` > 5, trace > 0.05, `n_mask_base` < 0.035; **no \|ε\| cut** | 74.0% |
| per-band magnitude | g < 28, r < 27, i < 25.5, z < 25.5, y < 27.5 (removes the mag = 40 sentinel) | 65.2% |
| coadd depth | `n_inputs` > 3.0 in g,r,i,z,y and i < 10 | 57.3% |
| flux error | `flux_gauss2_err`: g 22–50, r 30–60, i 30–55, z 50–130, y 120–300 | 49.1% |
| PSF FWHM | g 0.45–1.20″, r 0.48–1.10″, i 0.48–0.76″, z 0.48–1.10″, y 0.45–1.20″ | 44.9% |
| tracts | 14 XMM tracts at dec −4.14…−2.29 (8762–8768, 9004–9010) excluded; `w_shape` > 0 | **44.83% (40,997,831)** |

Upstream and not undoable: detection (smooth `wsel`), `n_mask_base` ≤ 0.035
at measurement, `is_primary`, and the work-list cut of 464 loud-noise
patches (21,555 → 21,088). The depth/seeing groups are survey-property
selections: they choose where on the sky the sample comes from, not which
galaxies.

Relative to the previous release (fixed band weights, `wsel` only, i < 25,
i-band S/N > 10, |ε| < 0.4, tighter depth cuts; 21.87 M objects) this is
1.9× the objects and ~2.2× the effective number at the same additive
offsets and the same PSF leakage — see [null_tests.md](null_tests.md).
