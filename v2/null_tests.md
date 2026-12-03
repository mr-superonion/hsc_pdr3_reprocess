# Null tests — HSC PDR3 v2

[← back to README](README.md) · [maps](maps.md) · [photo-z](photoz.md)

Mean shear against PSF, photometry, depth/survey properties, shape and position under the
[release selection](README.md#selection), estimator `Σ e / Σ response` with `e = wsel · fpfs1_e`
(`fpfs1_e` = w_opt · ε). Raw per-tract sums stacked over the release tracts and bootstrapped over
tracts; p-values are per component against zero and treat bins as independent (correlations between
bins are ignored). Grey histograms are the sample fraction per bin. Only the r, i, z (and band-free)
properties are shown: g and y enter neither detection nor shape. Products: `diagnostics-v2_withcut/`,
`figures-release-v2/`; slopes below are weighted linear fits to the binned means.

Whole sample: **61,237,002 objects**, ⟨response⟩ = 0.247, ⟨γ₁⟩ = (−0.17 ± 0.13)×10⁻³,
⟨γ₂⟩ = (+0.09 ± 0.14)×10⁻³.

### Mean shear vs PSF

PSF ellipticity is the additive-bias test; leakage shows as a slope α = dγ/de_PSF.

| | r | i | z |
|---|---|---|---|
| γ₁ vs PSF e₁ | −0.0090 (3.9σ) | +0.0007 (0.3σ) | −0.0020 (0.9σ) |
| γ₂ vs PSF e₂ | −0.0085 (4.1σ) | −0.0090 (4.7σ) | −0.0039 (1.8σ) |

γ₂ leaks at α ≈ −0.008 against the r- and i-band PSF, as in v1 (−0.009): a property of the shape
measurement, not of the selection. γ₁ now shows a similar r-band leakage. Against PSF size the trends are
weak except z (2.9σ in γ₁ and in γ₂); the 4th-order PSF ellipticity e4₁ in r carries a 4.9σ slope in γ₁.

![mean shear vs PSF ellipticity](./figures/meanshear_psf_shape.png)
![mean shear vs PSF 4th-order ellipticity](./figures/meanshear_psf_shape4.png)
![mean shear vs PSF FWHM](./figures/meanshear_psf_size.png)
![mean shear vs PSF 4th-order size](./figures/meanshear_psf_size4.png)

### Mean shear vs photometry

Flat in magnitude, S/N and colour: no slope above 2σ in either component (largest: γ₂ vs r flux error,
2.5σ).

![mean shear vs magnitude](./figures/meanshear_mag.png)
![mean shear vs S/N](./figures/meanshear_snr.png)
![mean shear vs flux error](./figures/meanshear_fluxerr.png)
![mean shear vs colour](./figures/meanshear_photometry.png)

### Mean shear vs depth and survey properties

The residual family of v1 is still there: γ₁ becomes more negative in deeper i-band coverage
(`i_n_inputs`, −4.2σ) and varies along RA (4.9σ; the per-field offsets of the
[README](README.md#per-object-shear)). Mask fraction, background and the PSF-discontinuity fraction show
no slope (< 1σ). It is an additive term of order 10⁻³ per field, to be budgeted, not cut away.

![mean shear vs coverage](./figures/meanshear_coverage.png)
![mean shear vs mask fractions](./figures/meanshear_survey.png)
![mean shear vs background](./figures/meanshear_bkg.png)
![mean shear vs position](./figures/meanshear_position.png)

### Mean shear vs shape

No |ε| cut: f₂ down-weights large |ε|. γ₁ changes by −0.8×10⁻³ per unit |ε| (0.9σ); trace shows no
slope (0.7σ in γ₁, 2.8σ in γ₂). The small-trace excess of the uncorrected v2 PSF is gone with the
per-tract PSF-model correction.

![mean shear vs trace and |ε|](./figures/meanshear_shape.png)

### Distributions

1-D distributions of the release (dereddened magnitude, S/N, flux error, PSF FWHM per band; `n_inputs`;
resolution; |w e|; response) and i-magnitude corner plots against r−i, i−z, response and resolution.

![1-D distributions](./figures/hist_1d.png)
![2-D distributions](./figures/hist_2d.png)
