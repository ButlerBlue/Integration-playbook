# AI Vendor Readiness Assessment

*A framework for evaluating an AI vendor or AI-enabled feature before it touches production data or takes action in your systems: five domains a standard vendor security review doesn't ask about, with gates for each.*

## Why This Needs Its Own Assessment

Most organizations already have a vendor security review. It asks good questions: what data will this vendor touch, how is it encrypted, who has access, what happens if the vendor is breached. That review still matters for an AI vendor. It just isn't enough on its own, because it was built to answer questions about a system that reads and writes data on a schedule. An AI vendor, especially one with any agentic capability, raises a different set of questions that the standard review has no place to put.

A few patterns show up often enough to warrant their own process:

1. **The access question gets answered before the real question is asked.** A standard review confirms what data a vendor can touch. It rarely asks what the vendor does with that data afterward: whether a customer's message is used to train a shared model, how long a prompt is retained, or whether your data ever leaves your tenant's boundary to improve someone else's product.
2. **"API access" and "autonomous decision making" get scoped the same way.** A vendor that writes to a known field on a schedule and a vendor whose tool decides, in the moment, what to read, call, or change next are not the same risk, even if both show up on paper as "has write access to the CRM." The second one needs a boundary on what it can decide, not just what it can touch.
3. **The output itself is nobody's risk.** A security questionnaire checks whether data is encrypted at rest. It has no line for whether the vendor's output can be confidently wrong, and what happens when that output reaches a customer or gets applied to a record before a person looks at it.
4. **Vendor accountability language is written for the wrong failure mode.** Standard contract language anticipates a late sync or a dropped record. It rarely anticipates a generated answer that is fluent, specific, and incorrect, or an agentic action taken on the vendor's own initiative that nobody asked for.
5. **Organizational readiness isn't on anyone's checklist.** A vendor can pass every technical and contractual gate and still fail at your organization, because nobody owns reviewing what the tool produces, nobody knows who turns it off if something goes wrong, and nobody checked whether the people using it understand what it can't be trusted to do. This is a gate, not an afterthought.

The five domains below are built to catch these before a vendor is in production, not after.

## The Five Gates

Run every AI vendor or AI-enabled feature through all five, regardless of how small the pilot is. A tool with a narrow starting scope has a way of growing into a wider one, and the gate is cheaper to apply before launch than to retrofit afterward.

### 1. Data and Training Use

What matters here isn't just what the vendor can access. It's what happens to that data once the vendor has it.

| Question | What "met" looks like | If it's missing |
|---|---|---|
| Does the vendor train on your data? | A written answer, not a sales deck claim: no training on customer data, or training limited to an opt-in tenant you control | Your data, or your customers' data, can end up improving a competitor's or another customer's output, with no way to undo it |
| Where is data retained, and for how long? | A stated retention period and a deletion process you can actually trigger | Data outlives the relationship, with no way to confirm it was purged when the contract ends |
| Does a subprocessor chain exist? | A list of who else touches the data: model providers, hosting, logging and analytics vendors | An incident response plan built around one vendor misses every hop the data actually took |
| Is prompt or input content logged? | A clear answer on whether what your users type is stored, and who can read it | Sensitive input ends up in a log file nobody scoped for sensitivity |

### 2. Identity and Access Scope

This domain doesn't need a new framework. It needs the existing one applied without exceptions for being "just AI." Use the [Third-Party Integrator Security Playbook](03-integrator-security-playbook.md): the responsibility line, OAuth flow selection, and least-privilege permissioning apply to an AI vendor exactly as they apply to any other third-party integration.

The one addition worth calling out: scope the vendor's access to what its stated function needs, not what the API would allow it to reach. A drafting assistant that needs read access to three objects does not need write access to the rest of the org just because the vendor's default integration user ships that way.

| Question | What "met" looks like | If it's missing |
|---|---|---|
| Does the vendor have a documented OAuth flow and scopes? | Named flow, named scopes, matched to the [security playbook](03-integrator-security-playbook.md) | Access is wider than the function requires, and nobody notices until something goes wrong |
| Is the integration user scoped to only what the AI function uses? | Permission set limited to the specific objects and fields the feature touches | A compromised or misbehaving vendor process has the run of the org, not just its corner of it |
| Is there a kill switch? | A documented way to revoke the vendor's access immediately, independent of the vendor's own dashboard | Disabling a runaway process depends on the vendor's own cooperation and timeline |

### 3. Agentic Action and Output Governance

This is the domain standard vendor review has no place for, because most of what it reviews doesn't act on its own. If the vendor's tool can take an action, such as sending a message, updating a record, or calling another system, without a person approving that specific action first, it belongs here.

| Question | What "met" looks like | If it's missing |
|---|---|---|
| Can the tool take action without a human approving it first? | A documented list of actions that are human-reviewed versus autonomous, with the line drawn deliberately | Autonomous actions happen that nobody specifically authorized, and the first time anyone notices is when one goes wrong |
| Is every action the tool takes logged and attributable? | An audit trail showing what the tool did, when, on what record, and under what triggering input | A bad outcome can't be traced back to what caused it, and the same failure can recur silently |
| Can a person undo what the tool did? | A reversal path for the tool's actions, not just for the data the tool reads | An incorrect automated change becomes a manual cleanup project with no record of what changed |
| Is confidently wrong output a named risk? | Someone has written down what happens when the tool is fluent, specific, and incorrect, and who catches it | The first fabricated answer that reaches a customer is also the first time anyone considered the possibility |

### 4. Vendor Accountability

Standard contract language is written around a pipeline that can be late or drop a record. AI failure modes are different, and the contract should say so.

| Question | What "met" looks like | If it's missing |
|---|---|---|
| Does the agreement name AI-specific failure modes? | Language covering generated-content errors and autonomous actions, not only uptime and data loss | A fabricated output or an unwanted autonomous action falls outside what the vendor is contractually on the hook for |
| Is there a defined incident path for bad output or action, not just an outage? | A named escalation contact and response time for "the tool did something wrong," separate from "the tool was unavailable" | A content or action incident gets routed through the same slow path built for downtime, while the damage from a wrong answer keeps compounding |
| Does the vendor disclose model or version changes? | A commitment to notify you when the underlying model changes, since behavior can shift without a visible product update | Output quality or behavior changes with no warning and no corresponding entry in your own change log |

### 5. Organizational Readiness

The vendor can be completely sound and the rollout can still fail, because this domain is about your organization, not theirs.

| Question | What "met" looks like | If it's missing |
|---|---|---|
| Who owns reviewing what the tool produces? | A named person or team, not "whoever notices" | Bad output accumulates quietly because review was assumed, not assigned |
| Do the people using it know what it shouldn't be trusted to do? | Documented limits communicated to users before launch, not discovered through a bad outcome | Users treat output as more reliable than it is, because nobody told them where the edges are |
| Who can turn it off, and do they know they can? | A named person with the access and the standing authority to disable the tool without waiting for a meeting | A problem is identified and sits live anyway, because stopping it wasn't anyone's clearly assigned call |
| Has the pilot's scope been written down, including what would expand it? | A stated starting scope, separate from a stated plan for widening it later | A pilot's access quietly becomes production scope, with no point where that growth was actually decided |

## Disposition

Roll the five gates into one of three outcomes, recorded against the vendor, not left as five separate impressions:

- **Clear.** Every gate is met. The vendor proceeds at the scope reviewed.
- **Conditional.** One or more gates have a documented plan and date to close, and the vendor proceeds only at a scope that doesn't depend on the open gate. For example: read-only, no autonomous actions, until the access-scope gate closes.
- **Blocked.** A gate can't be met, or the organizational-readiness gate has no owner. The vendor doesn't proceed until that changes, regardless of how narrow the pilot is.

Whoever signs the disposition should be named, and the conditional gates should have an owner and a date, not just a description. An open item with no owner is a blocked gate wearing a conditional label.

The [AI Vendor Readiness Assessment template](../templates/ai-vendor-readiness-assessment.md) is the fill-in version of this framework, built to run against one vendor at a time.

## Common Failure Modes

| What went wrong | Consequence | Prevented by |
|---|---|---|
| Training and retention never asked about, only access | Data trains a model or outlives the relationship with no way to undo it | Gate 1 |
| AI vendor scoped like a standard integration, with no attention to autonomous decision making | Access is wider than the function needs | Gate 2 |
| No line drawn between human-reviewed and autonomous actions | Unauthorized actions happen with no one having decided they should be allowed | Gate 3 |
| Contract written for downtime, not for bad output or an unwanted action | A real incident falls outside what the vendor is accountable for | Gate 4 |
| Review of output treated as automatic rather than assigned | Bad output accumulates with no owner catching it | Gate 5 |
| Pilot scope never written down | A narrow pilot becomes production scope with no point where that was decided | Gate 5 |

Related: [Third-Party Integrator Security Playbook](03-integrator-security-playbook.md) for the access and OAuth framework this assessment builds on, and [Partner Integration Intake](16-partner-integration-intake.md) for readiness gates applied to integrations generally.
