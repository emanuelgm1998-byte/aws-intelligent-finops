# Dependency inventory

Python versions are locked in requirements.lock; frontend versions and integrities in package-lock.json. sbom.cdx.json inventories the installed development environment and frontend lockfile. Optional platform-specific npm packages may be listed without being installed on Windows. The inventory is not a vulnerability scan or legal license approval.

The HCL parser is python-hcl2 8.2.0. Its serialization options are set explicitly to strip string-label quotes; proposal editing uses syntax positions plus structural comparison and preserves comments. Dependency licensing must be reviewed before a commercial distribution. No final product license is selected here.
