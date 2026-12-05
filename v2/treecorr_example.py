"""Load the HSC PDR3 AnaCal release catalog and measure correlation
functions with TreeCorr.

Release columns:  e1, e2 = wsel * fpfs1_e  (fpfs1_e = w_opt * eps, wsel = detection weight),
                  response = 0.5 * sum_i (wsel d fpfs1_e_i/dg_i + fpfs1_e_i dwsel/dg_i).
                  sel_0, sel_1p, sel_1m, sel_2p, sel_2m = the release cuts passed by the object
                  as measured / with every cut quantity sheared by g1 = +-dg, g2 = +-dg (dg = 0.01).
The sample is the sel_0 rows; the other rows are there only for the selection response.
Per-galaxy shear  g_i = e_i / R,  R = <response>_{sel_0} + R_sel  (one number per sample, never per
object), R_sel = 0.5 sum_j (sum_{sel_jp} e_j - sum_{sel_jm} e_j) / (2 dg N_{sel_0}).  For a subsample, apply
its own cuts (sheared photo-z: release-pz-v2 *_1p ... *_2m) to the same flags and recompute R_sel.

    python treecorr_example.py --release-dir <path>/release-v2 --field XMM --ntract 8
"""
import argparse
import glob
import os

import fitsio
import numpy as np
import treecorr

RELEASE = "release-v2"        # the release folder (relative to the HSC_PDR3 data directory); see --release-dir
DG = 0.01                   # the shear step of sel_1p ... sel_2m (header SELDG)


def load_shear(files):
    """ra, dec [deg] and per-galaxy shear g1, g2 for the sel_0 sample in ``files``."""
    sel = [f"sel_{k}" for k in ("0", "1p", "1m", "2p", "2m")]
    cat = np.concatenate([fitsio.read(p, columns=["ra", "dec", "e1", "e2", "response"] + sel)
                          for p in files])
    s0 = cat["sel_0"]
    r_sel = 0.5 * sum(cat[f"e{j}"][cat[f"sel_{j}p"]].sum() - cat[f"e{j}"][cat[f"sel_{j}m"]].sum()
                      for j in (1, 2)) / (2 * DG * s0.sum())
    cat = cat[s0]
    R = cat["response"].mean() + r_sel                 # sample response, incl. R_sel
    print(f"<response> = {cat['response'].mean():.4f}, R_sel = {r_sel:+.4f}")
    g1 = cat["e1"] / R
    g2 = cat["e2"] / R                                 # e2 unchanged: already in the sky frame
    return cat["ra"], cat["dec"], g1, g2


def release_files(fields=None, ntract=None, release=RELEASE):
    fields = fields or sorted(os.listdir(release))
    files = [p for f in fields for p in sorted(glob.glob(os.path.join(release, f, "*.fits")))]
    return files[:ntract] if ntract else files


def shear_shear(ra, dec, g1, g2, min_sep=1.0, max_sep=200.0, nbins=15):
    """xi_+(theta), xi_-(theta) in arcmin."""
    src = treecorr.Catalog(ra=ra, dec=dec, g1=g1, g2=g2, ra_units="deg", dec_units="deg")
    gg = treecorr.GGCorrelation(min_sep=min_sep, max_sep=max_sep, nbins=nbins, sep_units="arcmin")
    gg.process(src)
    return gg.meanr, gg.xip, gg.xim, np.sqrt(gg.varxip)


def tangential_shear(ra, dec, g1, g2, lens_ra, lens_dec, min_sep=0.2, max_sep=100.0, nbins=15):
    """gamma_t(theta), gamma_x(theta) around the lenses."""
    src = treecorr.Catalog(ra=ra, dec=dec, g1=g1, g2=g2, ra_units="deg", dec_units="deg")
    lens = treecorr.Catalog(ra=lens_ra, dec=lens_dec, ra_units="deg", dec_units="deg")
    ng = treecorr.NGCorrelation(min_sep=min_sep, max_sep=max_sep, nbins=nbins, sep_units="arcmin")
    ng.process(lens, src)
    return ng.meanr, ng.xi, ng.xi_im, np.sqrt(ng.varxi)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--field", default="XMM")
    p.add_argument("--ntract", type=int, default=4)
    p.add_argument("--release-dir", default=RELEASE, help="path to the release-v2 folder")
    a = p.parse_args()
    ra, dec, g1, g2 = load_shear(release_files([a.field], a.ntract, a.release_dir))
    print(f"{len(ra):,} galaxies; std(g1) = {g1.std():.3f}")
    for t, xp, xm, e in zip(*shear_shear(ra, dec, g1, g2)):
        print(f"  theta={t:7.2f}'  xi+={xp:+.3e}  xi-={xm:+.3e}  +-{e:.1e}")
