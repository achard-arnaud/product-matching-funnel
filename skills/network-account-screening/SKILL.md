---
name: network-account-screening
description: |-
  Use when known accounts need a research priority based on accessible roles.
  - Assess role diversity and delivery proximity.
  - Assign a network tier and explain ties.
  Exclude treating access as company demand or selecting an offer.
---

# Network Account Screening

## Responsibility

Create a product-agnostic research prior from the contact network. Keep it distinct from the observed enterprise demand profile and every product ICP.

Read [scoring-model.md](references/scoring-model.md) before interpreting scores.

## Procedure

1. Load canonical companies and relationships.
2. Count access and role-family signals without treating titles as authority.
3. Score only research attractiveness and likely discovery coverage.
4. Assign tier `A | B | C | D` and confidence.
5. Preserve the standard limitations in every record.
6. Feed tiers A and B into `network-study-orchestration`.

Run:

```bash
python scripts/screen_network_accounts.py
```

Write `data/private/network/account_screening.jsonl`.

## Decision check

When a high tier seems to predict buying intent, read the [worked decision and counterexample](references/decision-case.md). Apply the existing input restrictions first. If decisive evidence is missing, record the uncertainty and the smallest check that could resolve it.
