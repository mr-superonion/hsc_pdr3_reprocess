# Maps — HSC PDR3 v2

[← back to README](README.md) · [null tests](null_tests.md) · [photo-z](photoz.md)

HealSparse maps of the release, `maps/v2/hsc_v2_<name>.hsp` (nside_sparse 1024 = 3.4′,
nside_coverage 32, NEST), built by `scripts/make_maps_v2.py`. Property maps are means over the galaxies in each pixel,
with the definitions of the shear diagnostics (HSM PSF moments in arcsec²).

| map | definition |
|---|---|
| `area`, `area_frac` | unmasked area per pixel [arcmin²] and its fraction of the pixel: v2 randoms / 100 per arcmin² |
| `ngal` | release galaxies per pixel |
| `density` | `ngal / area` [arcmin⁻²], pixels at least 20% unmasked |
| `n_inputs_{r,i,z}` | number of input exposures |
| `psf_e_{r,i,z}` | PSF \|e\| = √(e₁² + e₂²), e₁ = (xx − yy)/(xx + yy), e₂ = 2xy/(xx + yy) |
| `psf_e4_{r,i,z}` | PSF \|e⁽⁴⁾\| = √(e4₁² + e4₂²), e4₁ = M40 − M04, e4₂ = 2(M31 + M13) |
| `flux_err_{g,r,i,z,y}` | `flux_gauss2_err` (fixed 0.70″ Gaussian aperture) |
| `psf_fwhm_{g,r,i,z,y}` | PSF FWHM = 2.3548 √((xx + yy)/2) [arcsec] |
| `field` | field index (XMM, VVDS, GAMA09H, WIDE12H, GAMA15H, HECTOMAP) |

```python
import healsparse as hsp
m = hsp.HealSparseMap.read("maps/v2/hsc_v2_density.hsp")
m.get_values_pos(ra, dec, lonlat=True)       # value at positions [deg]
```

Totals: 154,463 occupied pixels, 391.4 deg² unmasked, 61,237,002 galaxies, **43.5 galaxies per
unmasked arcmin²**. In the figures each row keeps every field's true shape on the sky; the rows are at
different angular scales. Colour limits are the 2–98 percentiles.

### Footprint

![unmasked area fraction](./figures/maps/area_frac.png)
![galaxy number density](./figures/maps/density.png)
![galaxies per pixel](./figures/maps/ngal.png)

### Depth

![n_inputs r](./figures/maps/n_inputs_r.png)
![n_inputs i](./figures/maps/n_inputs_i.png)
![n_inputs z](./figures/maps/n_inputs_z.png)

### PSF ellipticity

![PSF |e| r](./figures/maps/psf_e_r.png)
![PSF |e| i](./figures/maps/psf_e_i.png)
![PSF |e| z](./figures/maps/psf_e_z.png)
![PSF |e4| r](./figures/maps/psf_e4_r.png)
![PSF |e4| i](./figures/maps/psf_e4_i.png)
![PSF |e4| z](./figures/maps/psf_e4_z.png)

### PSF size

![PSF FWHM g](./figures/maps/psf_fwhm_g.png)
![PSF FWHM r](./figures/maps/psf_fwhm_r.png)
![PSF FWHM i](./figures/maps/psf_fwhm_i.png)
![PSF FWHM z](./figures/maps/psf_fwhm_z.png)
![PSF FWHM y](./figures/maps/psf_fwhm_y.png)

### Flux error

![flux error g](./figures/maps/flux_err_g.png)
![flux error r](./figures/maps/flux_err_r.png)
![flux error i](./figures/maps/flux_err_i.png)
![flux error z](./figures/maps/flux_err_z.png)
![flux error y](./figures/maps/flux_err_y.png)
