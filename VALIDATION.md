# Validation evidence

2026-12-09 · Windows · Python 3.10.11.

- Python behavioral suite: 44 passed.
- Ruff: passed.
- TypeScript and Vite production build: passed.
- npm installation audit: zero reported vulnerabilities at installation time.
- Chrome desktop/mobile navigation: passed; no page JavaScript errors.
- HCL proposal test found and corrected CRLF duplication on Windows.
- HCL parser serialization mismatch found and corrected with explicit quote handling.
- Terraform: all seven roots passed backend-disabled initialization, validation and mock-provider plans.
- Clean installation: archive manifest verified, fresh Windows virtual environment installed, frontend built, demo ran, configuration validated and 44 tests passed. A second installer run passed. Cloud deploy command was rejected as expected. Two equivalent ZIP builds produced identical SHA-256.
- Full security scanner suite, native Linux, live AWS integration: not tested.

Only the described implemented subset is covered. Mock tests cannot establish cloud deployment readiness.

Provider acquisition initially stalled during registry initialization. Reusing the project-local provider cache completed validation. Cache/source directory overlap was corrected. All roots share the same verified 6.28.0 provider hash; registry-supplied archive hashes from bootstrap were retained in each lockfile. No AWS provider plan was executed outside mock tests.
