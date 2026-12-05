# AI Vendor Readiness Assessment

Fill this in for one AI vendor or AI-enabled feature before it goes live, pilot or production. Pairs with [AI Vendor Readiness Assessment](../docs/28-ai-vendor-readiness-assessment.md) for the reasoning behind each gate. Re-run it whenever the vendor's scope changes, not just at initial intake.

## 1. Vendor and Scope

| Field | Value |
|---|---|
| Vendor name | [vendor name] |
| Feature or tool being assessed | [the specific tool or feature, not just the vendor's full product line] |
| Stated function | [what this tool is supposed to do, in one sentence] |
| Requested scope | [objects, fields, systems the tool will touch] |
| Pilot or production | [pilot / production] |
| Assessment date | [date] |
| Assessed by | [name] |

## 2. Data and Training Use

- [ ] Vendor has confirmed in writing whether customer data is used for model training
- [ ] Retention period is stated: [period]
- [ ] Deletion process confirmed and triggerable by you, not vendor-initiated only
- [ ] Subprocessor list obtained: [list, or "none disclosed" if the vendor won't provide one]
- [ ] Prompt or input logging confirmed: [logged / not logged / unknown]

Open items: [list, or "none"]

## 3. Identity and Access Scope

- [ ] OAuth flow documented: [flow name]
- [ ] Scopes documented: [list]
- [ ] Integration user's permission set limited to the stated function's objects and fields only
- [ ] Kill switch confirmed, independent of the vendor's own dashboard: [how, and who can pull it]

Open items: [list, or "none"]

## 4. Agentic Action and Output Governance

- [ ] List of autonomous, non-human-reviewed actions, if any: [list, or "none, all actions are human-reviewed"]
- [ ] Action logging confirmed: what's captured, where it's stored
- [ ] Reversal path confirmed for each autonomous action type
- [ ] Owner named for reviewing confidently-wrong output: [name]

Open items: [list, or "none"]

## 5. Vendor Accountability

- [ ] Agreement names AI-specific failure modes, not only uptime and data loss: [cite the clause, or "not yet added"]
- [ ] Incident escalation path for bad output or action, separate from the outage path: [contact, response time]
- [ ] Vendor has committed to notifying you of model or version changes: [yes / no]

Open items: [list, or "none"]

## 6. Organizational Readiness

- [ ] Review owner named: [name]
- [ ] User-facing documentation of the tool's limits exists and was distributed before launch
- [ ] Named person with standing authority to disable the tool: [name]
- [ ] Pilot scope written down, separate from any plan to widen it: [scope and plan to widen, or "n/a, this is the production scope"]

Open items: [list, or "none"]

## 7. Disposition

| Gate | Status (Met / Conditional / Blocked) | Owner if open | Date to close |
|---|---|---|---|
| 1. Data and Training Use | | | |
| 2. Identity and Access Scope | | | |
| 3. Agentic Action and Output Governance | | | |
| 4. Vendor Accountability | | | |
| 5. Organizational Readiness | | | |

**Overall disposition:** [Clear / Conditional / Blocked]

**Scope approved at this disposition:** [full scope requested, or the limited scope it's conditioned on]

**Signed off by:** [name, date]
