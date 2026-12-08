# Model J: a Galactic diffuse emission model for Fermi-LAT analyses

Model J is a Fermi-LAT Galactic interstellar emission model of the same class as the collaboration's
`gll_iem_v07`, built from public inputs with every component kept separate, so that the components can be fit
to the data together with any other template rather than with normalizations frozen in advance. It was built
for the test of the 20 GeV halo-like excess reported by Totani (2025) and is described in [paper reference].
Authors: Joshua W. Foster (University of Wisconsin-Madison), Kailash Raman, Nicholas L. Rodd, Benjamin R. Safdi and
Eve Schoen (Lawrence Berkeley National Laboratory and Leinweber Institute for Theoretical Physics, UC Berkeley).
This repository holds the model: the maps and spectra that define each component, the GALPROP inputs of the
inverse Compton component, and fermitools source definitions. The full intensity cubes are on Zenodo
(see "The intensity cubes"). Nothing here depends on a data selection: the model has not been forward-folded
through any instrument response, so it can be used with any event class, event type and time range.

## Components

| component | files | what it is | intensity |
|---|---|---|---|
| hi_ring2 .. hi_ring9 | maps/hi_ringK.fits | H I column density of Galactocentric ring K from HI4PI, spin temperature 300 K, assigned channel by channel with the Sofue (2015) rotation curve (R0 = 8 kpc, Theta0 = 238 km/s); rings 0 and 1 hold no H I template, their column is in ring 2 | N(H I) times q_K(E) |
| hi_hvc | maps/hi_hvc.fits | H I at \|v_LSR\| > 90 km/s and \|b\| > 10 deg (high-velocity clouds; no counterpart in gll_iem_v07) | N(H I) times q_local(E) |
| co_ring0 .. co_ring8 | maps/co_ringK.fits | W(CO) of ring K from the CfA composite survey (Dame et al. 2001), with the Planck 2013 Type 3 CO map outside the CfA coverage assigned to the local ring; ring 9 is merged into ring 8 | 2 X_CO W(CO) times q_K(E), X_CO = 1e20 cm^-2 (K km/s)^-1 |
| dnm_pos, dnm_neg | maps/dnm_pos.fits, maps/dnm_neg.fits | dark neutral medium: positive and negative residuals of the Planck GNILC 353 GHz dust optical depth against a non-negative fit of the H I and CO maps over \|b\| > 5 deg, as an equivalent H column; dnm_neg is a column correction and may take a negative coefficient | N times q_local(E) |
| loop1_shell_a, loop1_shell_b | maps/loop1_shell_*.fits | Loop I as two geometric shells (Wolleben 2007 geometry: centres (l, b) = (341, 3) and (332, 37) deg, distances 78 and 95 pc, radii 62 to 81 and 58 to 82 pc): the path length through the shell, 1 at its maximum | map times a flat E^2 I |
| bubbles_flat | maps/bubbles_flat.fits | 1 inside the Fermi-bubble boundary of Su, Slatyer and Finkbeiner (2010), 0.808 sr | map times a flat E^2 I |
| ic_ring0 .. ic_ring9 | Zenodo: mapcubes/ic_ringK.fits | inverse Compton emission of the electrons in ring K from a GALPROP v56 run with the propagation parameters of the S_LZ_6R_30T_150C_2 model of Ackermann et al. (2012) and the H I and CO rings above as the gas; CMB, infrared and optical fields summed | the GALPROP prediction |

Ring edges in Galactocentric radius: 0, 0.15, 0.6, 2, 4, 6, 7, 9, 12, 15, 35 kpc. The emissivity q_K(E) is the pion-decay
plus bremsstrahlung emissivity per hydrogen atom of the same GALPROP model in the plane at the ring's radius (0.075, 0.375,
1.3, 3.0, 5.0, 6.5, 8.0, 10.5, 13.5, 17.0 kpc for rings 0 to 9; 8.0 kpc for the HVC and DNM maps); it sets each gas
component's spectral shape, which only matters within an energy bin when the component's normalization is free per bin.
The construction of every component is described in [paper reference], section [Model J].

Not included, because they depend on the data selection or are not part of the model: the isotropic component (use
the official spectrum for the event class, e.g. iso_P8R3_ULTRACLEANVETO_V3_PSF3_v1.txt), the Sun and Moon (make them
with gtsuntemp for the selection), the point and extended sources as folded counts (the source model is given as XML
instead), and the dark matter templates of the halo analysis.

## Files

    maps/                 the 20 gas maps (HEALPix nside 256, RING ordering, Galactic, one column T; units in TUNIT1:
                          1e20 cm^-2 for H I and DNM, K km/s for CO) and the 3 energy-independent maps (all-sky
                          Galactic CAR, 0.125 deg, 2880 x 1440, dimensionless)
    spectra/emissivity.fits
                          EMISSIVITY: q(E) per H atom on the 51 energy nodes at each ring radius (photon s^-1 sr^-1 MeV^-1);
                          COMPONENTS: map, radius, column factor (map unit to cm^-2) and spectrum column of every gas component;
                          REFERENCE: the flat E^2 I = 4e-5 MeV cm^-2 s^-1 sr^-1 spectrum of the energy-independent maps
    xml/<component>.xml   one fermitools DiffuseSource (MapCubeFunction with a flat PowerLaw of prefactor 1) per component,
                          pointing at mapcubes/<component>.fits; xml/ModelJ_diffuse.xml holds all 33
    xml/4FGL_DR4_sources.xml
                          the 7195 point and extended sources of 4FGL-DR4 (gll_psc_v35) with their catalog spectra. The 59
                          RadialDisk and RadialGaussian sources are given as SpatialMap templates (ext_templates/, see
                          docs/USAGE_NOTES.md); the 22 catalog SpatialMap sources reference the FSSC templates of the
                          4FGL-DR4 release (Extended_14years/Templates) as extended_templates/<file>: place or link that
                          directory under that name
    galprop/              the GALPROP v56 GALDEF of the inverse Compton run and the H I and CO ring files it used
                          (GALPROP rbands format, 0.25 deg, ten planes)
    docs/USAGE_NOTES.md   how to fold the model with gtsrcmaps, and two fermitools 2.5.1 behaviours on HEALPix grids that
                          affect it

## The intensity cubes

Every component is also available as an intensity cube in the format gtsrcmaps reads: all-sky Galactic CAR grid of
0.125 deg (2880 x 1440, pixel centres at l = 180 - 0.125 (i + 1/2), b = -90 + 0.125 (j + 1/2)), 51 energy nodes from 63.2
MeV to 6.32 TeV (10 per decade, the 40 bins of 200 MeV to 2 TeV plus 5 on each side for energy dispersion) in an ENERGIES
extension, float32, photon cm^-2 s^-1 sr^-1 MeV^-1. The 33 cubes (28 GB) are the Zenodo record [DOI]. Place them under
mapcubes/ next to xml/ and the XML files resolve.

The 23 gas and energy-independent cubes are exactly the product of the map and spectrum given here: a gas cube is the
HEALPix map interpolated bilinearly onto the CAR grid (negative interpolants set to zero), times the column factor, times
q(E); an energy-independent cube is the 2D map times the REFERENCE spectrum. The 10 inverse Compton cubes are GALPROP
line-of-sight integrals and exist only as cubes.

## Using the model

For a fermitools binned analysis: build your counts cube, livetime cube and exposure for your selection (exposure
padded by 5 energy bins on each side if you use energy dispersion), then run gtsrcmaps on xml/ModelJ_diffuse.xml and
xml/4FGL_DR4_sources.xml (or on the per-component files, one source map per template, which is how Model J is meant
to be fit: one free normalization per component and energy bin). Read docs/USAGE_NOTES.md first: on a HEALPix counts
cube, gtsrcmaps of fermitools 2.5.1 misnormalizes small map templates by a constant factor and erases the faint sky of
maps with sharp structure above a few GeV; both are documented there with the workarounds we used.

## Provenance

HI4PI: HI4PI Collaboration 2016, A&A 594, A116. CO: Dame, Hartmann and Thaddeus 2001, ApJ 547, 792; Planck 2013
results XIII, A&A 571, A13. Dust: Planck 2016 results XLVIII (GNILC), A&A 596, A109. Rotation curve: Sofue 2015, PASJ
67, 75. Loop I geometry: Wolleben 2007, ApJ 664, 349, with the centres of Ackermann et al. 2014, ApJ 793, 64. Bubble
boundary: Su, Slatyer and Finkbeiner 2010, ApJ 724, 1044, as distributed with NPTFit (Mishra-Sharma, Rodd and Safdi
2017). Cosmic-ray model: Ackermann et al. 2012, ApJ 750, 3 (S_LZ_6R_30T_150C_2); GALPROP v56: Porter, Johannesson and
Moskalenko 2017, ApJ 846, 67. Source catalog: 4FGL-DR4, Ballet et al. 2023 (arXiv:2307.12546), gll_psc_v35 and its
Extended_14years templates (https://fermi.gsfc.nasa.gov/ssc/data/access/lat/14yr_catalog/). The construction follows the Fermi-LAT gll_iem_v07 technical note (Fermi-LAT
Collaboration 2019) except where [paper reference] says otherwise.

## Citation and licence

Please cite [paper reference]. Everything in this repository and in the Zenodo record is released under the MIT
licence (LICENSE).
