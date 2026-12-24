# ADR 0001 — Copy the Proof engine rather than share a package

**Date:** 2026-12-25 · **Status:** proposed (owner to accept in PR #1)

## Decision

GanakProof copies the retrieval engine from GxProof AI (`gxproof-ai` @ 87f16bc), which itself adapted it from AeroProof AI (`aeroproof-ai` @ 4e4e560). Each module keeps a provenance line naming both origins. This is the same decision GxProof (ADR 0001) and YantraProof made.

## Reasons

1. One milestone per PR: a shared package would need a PR in three other repositories before GanakProof M1 could merge.
2. The domain parts differ (record sources, identifiers, system prompt), and the shared parts are small and stable (chunking, embeddings, store).
3. Copies can diverge safely while each prototype is evaluated on its own data.

## When to revisit

(a) a fix has to be made in all four Proofs; or (b) a client engagement needs two Proofs in one deployment.
