# ADR-012: Use the managed event bus for cross-domain events

Status: Accepted (March 2026)

Context: point-to-point file transfers between domains cause late data and duplicate processing.
Decision: new cross-domain integrations publish domain events to the managed event bus. Events carry an idempotency key. Consumers must be idempotent.
Consequences: teams need event schema reviews; the Platform team runs the bus; mainframe systems integrate through a file-to-event adapter rather than direct publishing.
