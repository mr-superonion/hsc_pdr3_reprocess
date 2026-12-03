"""Load the HSC PDR3 AnaCal release catalog and measure correlation
functions with TreeCorr.

Release columns:  e1, e2 = wsel * fpfs1_e  (fpfs1_e = w_opt * eps, wsel = detection weight),
                  response = 0.5 * sum_i (wsel d fpfs1_e_i/dg_i + fpfs1_e_i dwsel/dg_i).
Per-galaxy shear for a sample is  g_i = e_i / R,  R = <response> + R_sel
(one number per sample, never per object).  R_SEL is the +-dg response of
the release's hard cuts for the whole release; recompute it for a
different subsample (merge-v2_withcut carries the shifted quantities).

    python treecorr_example.py --release-dir <path>/release-v2 --field XMM --ntract 8
"""
import argparse
import glob
import os

import fitsio
import numpy as np
import treecorr

RELEASE = "release-v2"        # the release folder (relative to the HSC_PDR3 data directory); see --release-dir
R_SEL = -0.0018             # per object, whole release (-0.74% of <response> = 0.2467)


def load_shear(files, r_sel=R_SEL):
    """ra, dec [deg] and per-galaxy shear g1, g2 for the sample in ``files``."""
    cat = np.concatenate([fitsio.read(p, columns=["ra", "dec", "e1", "e2", "response"])
                          for p in files])
    R = cat["response"].mean() + r_sel                 # sample response, incl. R_sel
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
