"""Load the HSC PDR3 AnaCal release catalog and feed it to TreeCorr.

The release rows are already selected; the columns to use are
    e1, e2       = w * eps          (w = w_shape = wsel * w_opt)
    response     = 0.5 * sum_i (w d eps_i/dg_i + eps_i d w/dg_i)
The shear of ANY subsample is a ratio of sums, sum(e) / sum(response + R_sel),
so correlation functions are formed from the e columns and normalised by the
mean response of the sample afterwards.  R_SEL is the +-dg response of the
release's hard cuts (whole sample; recompute it for a different subsample).

    python treecorr_example.py --field XMM --ntract 8
"""
import argparse
import glob
import os

import fitsio
import numpy as np
import treecorr

RELEASE = "/global/cfs/cdirs/cosmo/users/xiangchl/HSC_PDR3/release_v1"
R_SEL = -0.000875           # per object, whole release; -0.73% of <response>
COLS = ["ra", "dec", "e1", "e2", "response", "tract_id"]


def load_release(fields=None, ntract=None, columns=COLS):
    """Concatenate the per-tract release files (optionally a subset)."""
    fields = fields or sorted(os.listdir(RELEASE))
    files = []
    for f in fields:
        files += sorted(glob.glob(os.path.join(RELEASE, f, "*.fits")))
    if ntract:
        files = files[:ntract]
    return np.concatenate([fitsio.read(p, columns=columns) for p in files])


def mean_response(cat, r_sel=R_SEL):
    """<response + R_sel>: divide raw correlation functions by this."""
    return float(np.mean(cat["response"])) + r_sel


def shear_catalog(cat):
    """TreeCorr catalog of the weighted ellipticities. e2 goes in UNCHANGED:
    MergePipe has already rotated the shape into the sky frame. Unit weights:
    the weight is already inside e1/e2."""
    return treecorr.Catalog(ra=cat["ra"], dec=cat["dec"], g1=cat["e1"], g2=cat["e2"],
                            ra_units="deg", dec_units="deg")


def shear_shear(cat, min_sep=1.0, max_sep=200.0, nbins=15):
    """xi_+, xi_- in arcmin, response-normalised."""
    gg = treecorr.GGCorrelation(min_sep=min_sep, max_sep=max_sep, nbins=nbins,
                                sep_units="arcmin")
    gg.process(shear_catalog(cat))
    R = mean_response(cat)
    return gg.meanr, gg.xip / R**2, gg.xim / R**2, np.sqrt(gg.varxip) / R**2


def tangential_shear(cat, lens_ra, lens_dec, min_sep=0.2, max_sep=100.0, nbins=15):
    """gamma_t(theta), gamma_x(theta) around lenses, response-normalised.
    For tract-bootstrapped errors keep ng.xi * ng.npairs (the raw sums)
    per tract instead of dividing here -- see scripts/cluster_shear.py."""
    lens = treecorr.Catalog(ra=lens_ra, dec=lens_dec, ra_units="deg", dec_units="deg")
    ng = treecorr.NGCorrelation(min_sep=min_sep, max_sep=max_sep, nbins=nbins,
                                sep_units="arcmin")
    ng.process(lens, shear_catalog(cat))
    R = mean_response(cat)
    return ng.meanr, ng.xi / R, ng.xi_im / R, np.sqrt(ng.varxi) / R


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--field", default="XMM")
    p.add_argument("--ntract", type=int, default=4)
    a = p.parse_args()
    cat = load_release([a.field], a.ntract)
    print(f"{len(cat):,} sources, <response> = {np.mean(cat['response']):.4f}, "
          f"+R_sel = {mean_response(cat):.4f}")
    theta, xip, xim, err = shear_shear(cat)
    for t, xp, xm, e in zip(theta, xip, xim, err):
        print(f"  theta={t:7.2f}'  xi+={xp:+.3e}  xi-={xm:+.3e}  +-{e:.1e}")
