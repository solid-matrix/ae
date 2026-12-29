## Summary

<!-- Describe which `ae/*` libraries are affected and what changed. -->

## Verification

- [ ] `python scripts/bump-version.py --check` passes (all library versions synchronized)
- [ ] `ae fmt --check` passes on modified libraries
- [ ] `ae doc --check` passes on modified libraries
- [ ] `ae test` passes in both `debug` and `release` modes
