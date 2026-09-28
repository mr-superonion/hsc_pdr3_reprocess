# Null tests — HSC PDR3 v1

[← back to README](README.md) · [histograms](histograms.md)

Mean shear against PSF, photometry, depth/survey properties, shape and
position under the [release selection](README.md#selection), estimator
`Σ e / Σ response` with `e = w_shape ε`. Raw per-tract sums stacked over
the 392 release tracts and bootstrapped over tracts; p-values are per
component against zero and treat bins as independent. Grey histograms are
the sample fraction per bin. Products: `diagnostics-v1_4/`, `figures-v1_4/`
(the 406-tract stack is kept under `figures-v1_4/all_tracts/`).

Whole sample: **40,997,831 objects**, ⟨R⟩ = 0.119, ⟨γ₁⟩ = −0.00035 ± 0.00013,
⟨γ₂⟩ = +0.00015 ± 0.00014 (bootstrap over tracts).

### Mean shear vs PSF

PSF ellipticity is the additive-bias test; leakage would show as a slope.
γ₁ shows no leakage against the i- and z-band PSF (α = −0.0002 ± 0.0023
and 0.0000 ± 0.0024); γ₂ carries α ≈ −0.009 ± 0.002 against PSF e₂ in r and
i (4σ). These values are unchanged from the previous release, so they are a
property of the shape measurement rather than of the selection.

![mean shear vs PSF ellipticity](./figures/meanshear_psf_shape.png)
![mean shear vs PSF FWHM](./figures/meanshear_psf_size.png)

### Mean shear vs photometry

γ₁ is flat in magnitude and S/N (changes of −3 and +3 ×10⁻⁴ across the
full ranges, ≈1σ); γ₂ is flat everywhere.

![mean shear vs magnitude](./figures/meanshear_mag.png)
![mean shear vs S/N](./figures/meanshear_snr.png)
![mean shear vs colour](./figures/meanshear_photometry.png)

### Mean shear vs depth and survey properties

The one residual family: a negative γ₁ that correlates with depth —
`y_flux_err` (5.8σ slope), `i_n_inputs` (−3.4σ; more negative in deeper
regions) — and varies along RA (4.3σ). It is common to all releases and is
not a per-object property; it is an additive term of order 3×10⁻⁴ to be
budgeted, not cut away.

![mean shear vs flux error](./figures/meanshear_fluxerr.png)
![mean shear vs coverage](./figures/meanshear_coverage.png)
![mean shear vs mask fractions](./figures/meanshear_survey.png)
![mean shear vs background](./figures/meanshear_bkg.png)

### Mean shear vs shape

Without an |ε| cut the |ε| axis now runs to 0.35 (weighted down by
`f₂`); γ₁ changes by −6 ×10⁻⁴ across it (1.6σ). The least-resolved bin
(trace < 0.2) sits at γ₁ ≈ −0.9 ×10⁻³, the resolved sample at ≈ −0.2 ×10⁻³
(trend 4.0σ).

![mean shear vs trace and |ε|](./figures/meanshear_shape.png)

### Clusters (positive control)

Tangential shear around CAMIRA (S20A, Oguri+2018) clusters at
0.1 < z_cl < 0.2, sources taken from `release_v1` as is (no photo-z, so the
low-z slice keeps most sources behind the lenses); raw per-tract
lens–source sums stacked and bootstrapped over tracts
(`scripts/cluster_shear.py --release-version 1`, `cluster-test-v1_4/`).

| N_mem | clusters | γ_t total S/N (15 bins, 0.2′–360′) | γ_x null χ²/dof |
|---|---|---|---|
| 15–30 | 243 | 24.5 | 0.97 (p = 0.5) |
| 30–50 | 66 | 19.2 | 0.72 (p = 0.72) |
| ≥ 50 | 19 | 15.2 | 0.73 (p = 0.82) |

γ_t is positive and falls monotonically with radius in every richness bin,
with the ≥ 50 bin reaching γ_t ≈ 0.04 in the inner arcminute; the cross
component is consistent with zero throughout. The previous release
(z 0.08–0.15, two bins, `wsel` weights) gave 16.5σ and 14.6σ.

![cluster tangential shear](./figures/cluster_shear.png)

### Mean shear vs position

With the 14 XMM tracts of the dec −4.14…−2.29 band excluded (they carried
the whole dec → γ₁ signal as one common offset, χ²/dof 8.8 → 1.2), dec is
clean; the RA structure remains.

![mean shear vs position](./figures/meanshear_position.png)
