# Salamander Command Center Architecture

## Overview
The **Salamander Command Center** is the master operational control plane for the local computing, scientific, conservation, telemetry, and discovery ecosystem.

```text
                    SALAMANDER COMMAND CENTER
                           CONTROL PLANE
                                │
             ┌──────────────────┼──────────────────┐
             ▼                  ▼                  ▼
        INFRASTRUCTURE       SCIENCE          CONSERVATION
        OPERATIONS          OBSERVATORY       OBSERVATORY
             │                  │                  │
             └──────────────────┼──────────────────┘
                                ▼
                    MAGISKTOP SCIENTIFIC CORE
                         SCIENTIFIC DATA PLANE
                                │
                ┌───────────────┼───────────────┐
                ▼               ▼               ▼
            COLLECTORS      PROCESSING      DISCOVERY
                │               │               │
                └───────────────┼───────────────┘
                                ▼
                          PROVENANCE
                                │
                                ▼
                         CURATED DATA
```

## Boundaries & Principles

1. **User Home Directory Boundary**:
   - `C:\Users\KALIC` is strictly protected and never modified.
   - Sensitive folders (`.ssh`, `.aws`, `.azure`, `.gemini`, `.docker`, AppData) and secret tokens are guarded by strict path security barriers.

2. **Scientific Data Boundary**:
   - Scientific truth remains within `MAGISKTOP-SCIENTIFIC-CORE`.
   - The Command Center consumes health, status, metrics, events, and provenance traces without mutating the underlying scientific database.

3. **Command Safety**:
   - Explicit allowlisted command dispatcher. Arbitrary shell or PowerShell execution is completely blocked.

4. **Provenance Model**:
   - Every scientific discovery is traced through:
     `Discovery -> Algorithm -> Processed observations -> Raw observations -> Source`

5. **Normalized Event & Audit Model**:
   - Every operational change emits a structured `SalamanderEvent` (`event_id`, `timestamp`, `source`, `project`, `event_type`, `severity`, `status`, `correlation_id`, `payload`).
   - Every action records an `AuditRecord` (`audit_id`, `timestamp`, `operator`, `action`, `target`, `result`, `correlation_id`).
