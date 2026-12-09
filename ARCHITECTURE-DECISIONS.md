# Architecture decisions

1. Local-first Python domain services; cloud credentials are never loaded in development.
2. Financial values use Decimal from strings; unknown prices remain unknown.
3. Plans and state are untrusted inputs, never executed. State ingestion is explicit opt-in.
4. HCL changes require syntax-aware editing and source-hash binding. Unsupported edits become manual recommendations.
5. Dashboard is an independent product interface, not an official AWS console. Architecture diagrams use white backgrounds.
6. No production or savings guarantees. Licensing remains an owner decision.
