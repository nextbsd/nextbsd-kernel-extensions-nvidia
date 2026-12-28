# NVKMS firmware-head adopt experiment (E93, nextbsd/nextbsd#1071)

Work in progress, not built by CI. The diff applies at the root of
open-gpu-kernel-modules 595.84 with -p1 and contains trace logging,
the core-state dump, the bisect filter (NBSD_FILTER_GROUPS) and the
adopt path. Findings are on nextbsd/nextbsd#1071. Best build so far:
NBSD_FILTER_GROUPS=0x40.
