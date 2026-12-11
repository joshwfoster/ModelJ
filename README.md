# Model J: a Galactic diffuse emission model for Fermi-LAT analyses

Model J is a custom realization of the Fermi-LAT `p8r3` interstellar emission model (`gll_iem_v07`), built from public
inputs with the same gas and inverse Compton subcomponents but with every component kept separate, so that their
normalizations are set by the data in each fit rather than frozen in advance, and without the residual-derived
"patch". It was built for the test of the 20 GeV halo-like excess reported by Totani (2025) and is described in
[paper reference], whose appendix on the construction of Model J is the reference for everything here.

Authors: Joshua W. Foster (University of Wisconsin-Madison), Kailash Raman, Nicholas L. Rodd, Benjamin R. Safdi and
Eve Schoen (Lawrence Berkeley National Laboratory and Leinweber Institute for Theoretical Physics, UC Berkeley).

Model J comprises 32 templates: 20 gas templates, 10 inverse Compton ring templates, and the Sun and Moon. The Sun and Moon templates can be generated based on the data selection. This repository (after using the download script to get all necessary files from the zenodo) following  contains the maps and spectra that define the 30 included templates, the
GALPROP inputs of the inverse Compton component, and fermitools source definitions. The full intensity cubes are on
Zenodo (see "The intensity cubes"). Nothing here has been forward-folded through an instrument response, so the model
can be used with any event class, event type and time range.

## Components

| component | files | what it is | intensity |
|---|---|---|---|
| hi_ring2 .. hi_ring9 | maps/hi_ringK.fits | H I column density of Galactocentric ring K from HI4PI, spin temperature 300 K, assigned channel by channel with the Sofue (2015) rotation curve (R0 = 8 kpc, Theta0 = 238 km/s); rings 0 and 1 hold no H I template, their column is in ring 2 | N(H I) times q_K(E) |
| hi_hvc | maps/hi_hvc.fits | H I at \|v_LSR\| > 90 km/s and \|b\| > 10 deg (high-velocity clouds; no counterpart in gll_iem_v07) | N(H I) times q_local(E) |
| co_ring0 .. co_ring8 | maps/co_ringK.fits | W(CO) of ring K from the CfA composite survey (Dame et al. 2001), with the Planck 2013 Type 3 CO map outside the CfA coverage assigned to the local ring; ring 9 is merged into ring 8 | 2 X_CO W(CO) times q_K(E), X_CO = 1e20 cm^-2 (K km/s)^-1 |
| dnm_pos, dnm_neg | maps/dnm_pos.fits, maps/dnm_neg.fits | dark neutral medium: positive and negative residuals of the Planck GNILC 353 GHz dust optical depth against a non-negative fit of the H I and CO maps over \|b\| > 5 deg, as an equivalent H column; dnm_neg is a column correction and may take a negative coefficient | N times q_local(E) |
| ic_ring0 .. ic_ring9 | Zenodo: mapcubes/ic_ringK.fits | inverse Compton emission of the electrons in ring K from a GALPROP v56 run with the propagation parameters of the S_LZ_6R_30T_150C_2 model of Ackermann et al. (2012) and the H I and CO rings above as the gas; CMB, infrared and optical fields summed | the GALPROP prediction |

Ring edges in Galactocentric radius: 0, 0.15, 0.6, 2, 4, 6, 7, 9, 12, 15, 35 kpc. The emissivity q_K(E) is the pion-decay
plus bremsstrahlung emissivity per hydrogen atom of the same GALPROP model in the plane at the ring's radius (0.075, 0.375,
1.3, 3.0, 5.0, 6.5, 8.0, 10.5, 13.5, 17.0 kpc for rings 0 to 9; 8.0 kpc for the HVC and DNM maps); it sets each gas
component's spectral shape, which only matters within an energy bin when the component's normalization is free per bin.

Not included: the Sun and Moon templates of Model J, which depend on the data selection (make them with gtsuntemp,
averaged over the mission), and the other templates of the analysis, which are not part of Model J: the isotropic
component (the official spectrum for the event class), the Loop I shells, the Fermi bubbles, the point and extended
sources of 4FGL-DR4 (gll_psc_v35), and the dark matter templates.

## Files

    maps/                 the 20 gas maps (HEALPix nside 256, RING ordering, Galactic, one column T; units in TUNIT1:
                          1e20 cm^-2 for H I and DNM, K km/s for CO)
    spectra/emissivity.fits
                          EMISSIVITY: q(E) per H atom on the 51 energy nodes at each ring radius (photon s^-1 sr^-1 MeV^-1);
                          COMPONENTS: map, radius, column factor (map unit to cm^-2) and spectrum column of every gas component
    xml/<component>.xml   one fermitools DiffuseSource (MapCubeFunction with a flat PowerLaw of prefactor 1) per component,
                          pointing at mapcubes/<component>.fits; xml/ModelJ_diffuse.xml holds all 30
    galprop/              the GALPROP v56 GALDEF of the inverse Compton run and the H I and CO ring files it used
                          (GALPROP rbands format, 0.25 deg, ten planes)
    get_mapcubes.py       downloads the intensity cubes from Zenodo into mapcubes/ (see below)

## The intensity cubes

Every component is also available as an intensity cube in the format gtsrcmaps reads: all-sky Galactic CAR grid of
0.125 deg (2880 x 1440, pixel centers at l = 180 - 0.125 (i + 1/2), b = -90 + 0.125 (j + 1/2)), 51 energy nodes from 63.2
MeV to 6.32 TeV (10 per decade, the 40 bins of 200 MeV to 2 TeV plus 5 on each side for energy dispersion) in an ENERGIES
extension, float32, photon cm^-2 s^-1 sr^-1 MeV^-1. The 30 cubes (25 GB) are the Zenodo record [DOI]. Running

    python get_mapcubes.py

from this directory downloads them into mapcubes/, where the XML files expect them, and verifies each against the
record's checksum; a cube already present and intact is skipped, so the script can be rerun after an interruption.
Name components to fetch only some of them (python get_mapcubes.py ic_ring5 hi_hvc), or use --list to see the record.

The 20 gas cubes are exactly the product of the map and spectrum given here: the HEALPix map interpolated bilinearly
onto the CAR grid (negative interpolants set to zero), times the column factor, times q(E). The 10 inverse Compton cubes
are GALPROP line-of-sight integrals and exist only as cubes.

## Using the model

Each XML file defines one DiffuseSource with a MapCubeFunction spatial model and a PowerLaw spectrum of index 0 and
prefactor 1, so the source map gtsrcmaps produces is the cube itself folded through the exposure, PSF and, with
edisp_bins > 0, energy dispersion; the cubes carry 5 extra energy nodes on each side of 200 MeV to 2 TeV so that an
exposure padded by edisp_bins = 5 is covered. The paths in the XML files are relative to this directory. For a binned
analysis, build the counts cube, livetime cube and exposure for your selection, then run gtsrcmaps on
xml/ModelJ_diffuse.xml, or on the per-component files for one source map per template, which is how Model J is meant to
be fit: one free normalization per component and energy bin, with rings tied where a region of interest cannot
separate them, as the paper's appendix describes.

## Provenance

HI4PI: HI4PI Collaboration 2016, A&A 594, A116. CO: Dame, Hartmann and Thaddeus 2001, ApJ 547, 792; Planck 2013
results XIII, A&A 571, A13. Dust: Planck 2016 results XLVIII (GNILC), A&A 596, A109. Rotation curve: Sofue 2015, PASJ
67, 75. Cosmic-ray model: Ackermann et al. 2012, ApJ 750, 3 (S_LZ_6R_30T_150C_2); GALPROP v56: Porter, Johannesson and
Moskalenko 2017, ApJ 846, 67. The construction follows the Fermi-LAT gll_iem_v07 technical note (Fermi-LAT
Collaboration 2019) except where [paper reference] says otherwise.

## Citation and license

Please cite [(http://arxiv.org/abs/2612.15648)]. Everything in this repository and in the Zenodo record is released under the MIT
license (https://opensource.org/license/MIT).
