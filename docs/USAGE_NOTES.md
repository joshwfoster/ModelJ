# Using Model J with the fermitools

## Folding

Each XML in xml/ defines one DiffuseSource with a MapCubeFunction spatial model and a PowerLaw spectrum of index 0 and
prefactor 1, so the source map gtsrcmaps produces is the cube itself folded through the exposure, PSF and (with
edisp_bins > 0) energy dispersion. Free the Prefactor to fit a normalization, or, as in the Model J analysis, take the
gtmodel counts cube of each source map as a template and fit one coefficient per template and energy bin. The cubes
carry 5 extra energy nodes on each side of 200 MeV to 2 TeV so that an exposure padded by edisp_bins = 5 is covered.
The paths in the XML files are relative (mapcubes/ for the Zenodo cubes, extended_templates/ for the FSSC templates of
the 4FGL-DR4 release, which are not included here): run from the release root with those directories in place, or edit
the paths.

## Two behaviours of gtsrcmaps (fermitools 2.5.1) on all-sky HEALPix counts cubes

Both were found while building and folding Model J. They affect HEALPix binned analyses; we have not tested WCS grids.

1. Small map templates are misnormalized by a constant factor. For a DiffuseSource whose SpatialMap or MapCube covers a
   small region of the sky, gtsrcmaps returns the true counts multiplied by rfactor^2 (pi/180)^2, which at the default
   rfactor = 2 is 1.2185e-3. Morphology and spectrum are correct. All-sky MapCubes fold correctly. The 59 radial
   extended sources of xml/4FGL_DR4_sources.xml and the 22 FSSC SpatialMap sources are affected; multiply their source
   maps by 1 / (4 (pi/180)^2) = 820.70, or check the folded counts of each against the integral of its catalog spectrum
   times the exposure at its position, as we did.

2. The faint sky of maps with sharp structure is set to zero above a few GeV. gtsrcmaps convolves a diffuse map with
   the PSF by spherical harmonics in single precision and, when the result rings below zero anywhere, sets every pixel
   fainter than the most negative value to zero (Likelihood, ConvolveHealpix::convolve). Maps with bright, sharp
   structure (CO and dark-gas clouds, the inner inverse Compton rings, a cusp at the Galactic centre) ring enough that
   their faint parts are erased once the PSF no longer damps the high multipoles: from about 0.6 GeV for co_ring5,
   from 20 to 60 GeV for most affected components. In the ULTRACLEANVETO PSF3 selection of our analysis, at 1.6 to 2
   TeV, dnm_neg lost 89 percent of its counts in |l| <= 60, 10 <= |b| <= 60 deg, co_ring5 22 percent, ic_ring1 30
   percent, ic_ring0 20 percent, hi_ring9 and ic_ring2 14 percent; 31 of 38 diffuse templates lost more than nothing.
   Unaffected: bubbles_flat, loop1_shell_a and _b, hi_ring6, ic_ring6, the isotropic term and smooth halo profiles.
   The workaround we used: fold map + P with gtsrcmaps, where P is a uniform pedestal large enough to keep the
   convolution positive, and subtract P times the fold of a uniform map (the convolution is linear apart from the
   clip); then set values below five times the single-precision noise of the pedestal to zero. For azimuthally
   symmetric maps the convolution can instead be done exactly as a Legendre series and written as a source map for
   gtmodel.

3. Analytic extended sources (RadialDisk, RadialGaussian) on a HEALPix cube are evaluated only inside a fixed footprint
   at every energy, so the PSF does not spread them at low energy: for the 0.53 deg disk FGES J1745.8-3028 the analytic
   model has 7.8 times fewer counts than a map template at 200 MeV and agrees only above 20 GeV. The 59 such sources of
   4FGL-DR4 keep their catalog shapes in xml/4FGL_DR4_sources.xml; for a HEALPix analysis we replaced each by a
   SpatialMap image built from the catalog radius or sigma (gnomonic, 0.02 deg pixels or finer, unit integral per
   steradian, as the catalog's own templates) with the spectrum unchanged.
