---
name: network-study-orchestration
description: |-
  Use when canonical network changes require an account research queue.
  - Identify studies affected by a contact batch.
  - Plan initialization and refresh work.
  Exclude conducting company research or assigning product fit.
---

# Network Study Orchestration

## Responsibility

Connect network changes to versioned company studies without mixing research content into the orchestration layer.

Read [refresh-policy.md](references/refresh-policy.md) before applying the queue.

## Procedure

1. Load companies and product-agnostic screening tiers.
2. Find the newest linked study by `company_id`.
3. Queue `create` when tier A or B lacks a study.
4. Queue `refresh` when a newer contact batch affects the company or the study is stale.
5. Keep current studies `ready` and lower-priority accounts `hold`.
6. Apply only an explicitly bounded number of queue entries.

Preview:

```bash
python scripts/sync_study_queue.py
```

Apply a bounded batch:

```bash
python scripts/sync_study_queue.py --apply --limit 5
```

Write `data/private/network/study_queue.yaml` and initialize studies through `scripts/init_study.py`.

## Decision check

When a contact update and a study refresh coincide, read the [worked decision and counterexample](references/decision-case.md). Apply the existing input restrictions first. If decisive evidence is missing, record the uncertainty and the smallest check that could resolve it.
