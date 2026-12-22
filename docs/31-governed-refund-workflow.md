# Case Study: A Governed Refund Workflow with an AI Assistant in the Loop

*An AI assistant can look things up and suggest a refund. It should not be the thing that moves money. This page walks through one fictional refund workflow end to end: who is allowed to propose, approve, and execute, what happens when the finance system accepts a refund and then the connection drops, and how a stable operation ID plus reconciliation keeps a customer from being paid twice.*

## Why This Page Exists

Most of this playbook is about connections that read and sync records. A wrong sync is annoying, and it is usually fixable: rerun it, reconcile, correct the record. A refund is different. It is a financial write that leaves your organization, it lands in someone's bank account, and getting it back is a conversation with a customer, not a database update.

Two things make refunds a useful case study right now. First, AI assistants are being connected to service desks, and the obvious next request is "can it just issue the refund?" The [AI Vendor Readiness Assessment](28-ai-vendor-readiness-assessment.md) asks whether a tool can act without a person approving that specific action. This page shows what the answer looks like when the action is money. Second, the hardest failure in any write integration is not the one that errors. It is the one where you genuinely do not know whether the write happened. The [Reliable Integration Lab](../examples/reliable-integration-lab/) handles retries for a record sync, where repeating an update is harmless. Repeating a refund is not harmless, so the retry rules have to be stricter.

None of the company, people, amounts, or systems below are real. The shape of the problem is.

## The Fictional Setup

A home repair service company takes refund requests through its service desk. A customer writes in: a technician visit was billed twice, or a part was returned. Five pieces are involved:

- **The service desk.** Where the customer's case lives. It holds the conversation and the case status, nothing financial.
- **The AI assistant.** Reads the case, looks up the original charge, and drafts a proposed refund with its reasoning. It has read access to the transaction history and **no write access to anything financial**.
- **The approver.** A person on the billing team with authority to approve refunds up to a set amount. They see the proposal, the original charge, and the reason, and they approve or deny.
- **The refund service.** A small piece of middleware that owns the workflow. It is the only component holding a credential that can create a refund, and it only uses that credential for operations that have a matching approval.
- **The finance API.** The external system that actually issues refunds against the original payment. It is outside the company's control and has its own contract for retries and duplicates.

The design choice that everything else rests on: **the component that decides is never the component that executes.** The assistant proposes, a person approves, and a separate service executes. No single piece can move money on its own say-so.

## The Lifecycle of One Refund

Every refund is an **operation** with an ID that is created once, at the moment of the proposal, and never changes. The operation ID is the thread that ties together the proposal, the approval, every call to the finance API, every retry, and the audit trail.

| State | What it means | Who or what moves it forward |
|---|---|---|
| **Proposed** | The assistant has drafted a refund: case, original charge, amount, reason. An operation ID exists. No money has moved. | The refund service checks the refund limit and routes it for approval |
| **Pending approval** | Waiting on a person with the right approval authority | The approver |
| **Denied** | The approver said no. Terminal. | Nobody. A new request is a new operation |
| **Approved** | A person approved this exact operation: this amount, this charge, this customer. The approval is bound to a fingerprint of those details. | The refund service submits it |
| **Submitting** | The refund service has sent the request to the finance API, carrying the operation ID as its idempotency key | The finance API's response |
| **Succeeded** | The finance API confirmed the refund, either in its response or on a later lookup | Nobody. Terminal. The case is updated |
| **Outcome unknown** | The request may have reached the finance API, but no answer came back (a timeout, a dropped connection) | Reconciliation, never a blind retry |
| **Held for investigation** | Reconciliation found something that does not match, or could not get an answer | A person on the finance team |
| **Paused** | A control stopped the operation before submission: the spend threshold, the manual disable switch, or a policy check | The owner of that control |

Two rules sit on top of the table:

1. **An approval covers one fingerprint.** If the amount, the original charge, or the customer changes after approval, it is a new operation and it needs a new approval. Editing an approved refund in place is how a $40 approval becomes a $400 refund.
2. **Nothing in "Outcome unknown" is ever retried until a lookup says the refund does not exist.** This is the rule that prevents paying twice.

## The Sequence, Including the Hard Part

The diagram below shows a normal approved refund where the finance API accepts the request and then the response is lost. It is the scenario worth designing for first, because a workflow that handles it correctly handles the easy cases too.

![Sequence diagram of a governed refund: the AI assistant reads the original charge and proposes a refund, the approver approves the exact operation, the refund service submits it with a stable operation ID, the response is lost after the finance API accepts it, and the refund service looks the operation up before doing anything else, finds it succeeded, and closes the case with one refund](assets/governed-refund-sequence.svg)

The same sequence in words:

1. A customer's case asks for a refund of a duplicate $184.00 charge.
2. The AI assistant reads the case and looks up the customer's charges. This is a read; the assistant's credential cannot do anything else.
3. The assistant proposes a refund of $184.00 against the second charge, with its reasoning. The refund service creates operation `OP-1042` and checks that $184.00 is within the refund limit.
4. The approver sees the proposal next to the original charges and approves `OP-1042`.
5. The refund service sends the refund to the finance API with `OP-1042` as the idempotency key.
6. The finance API accepts and processes the refund, but the response never arrives. The refund service's connection times out. `OP-1042` moves to **Outcome unknown**.
7. The refund service does not resend the refund. It asks the finance API whether a refund exists for `OP-1042`.
8. The finance API answers: yes, succeeded, $184.00.
9. The refund service marks `OP-1042` **Succeeded**, updates the case, and the customer is told once, with the right amount.

If step 8 had said "no refund exists," the refund service could resubmit with the same operation ID. If step 8 had failed too, the operation would stay in **Outcome unknown** and go to a person. At no point does "I'm not sure" turn into "try again and see."

## The Controls, and Why Each One Is Separate

### Least privilege by role

The assistant holds a read-only credential scoped to cases and charge history. The approver can approve but cannot execute. The refund service can execute but cannot approve. This is the same least-privilege discipline as the [integrator security playbook](03-integrator-security-playbook.md), applied to an AI tool: [OWASP's guidance on excessive agency in LLM applications](https://genai.owasp.org/llmrisk/llm062025-excessive-agency/) names excessive functionality, excessive permissions, and excessive autonomy as the root causes, and lists minimizing permissions and requiring a person to approve high-impact actions as mitigations. A refund is a high-impact action by any definition.

### Separation of approval and execution

The person who approves never presses the button that sends money, and the system that sends money never decides whether it should. An approver also cannot approve an operation they proposed or that is for their own account. When something goes wrong, this separation is what makes the audit trail readable: you can see who decided and what carried it out, as two distinct facts.

### A stable operation ID, and what it does and doesn't promise

The operation ID is generated once, at proposal, and sent as an idempotency key on every attempt. The IETF's [Idempotency-Key HTTP header draft](https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/) describes the pattern: a client sends a unique key with a non-idempotent request such as a POST, the server remembers it, and a retry with the same key gets a response consistent with the original request having been done once, instead of doing the work twice. The draft also describes the server storing a fingerprint of the request so it can reject a reused key carrying a different payload, and expects each server to publish how long it keeps keys. It is still an Internet-Draft, not a finished standard, which is part of the point below.

An idempotency key is a promise made by the destination, not by you. Before relying on one, confirm three things in the finance API's own documentation:

- **Does it honor the key at all, for this endpoint?** Some APIs support keys on some operations and not others.
- **How long does it remember a key?** If your retries or your reconciliation can run later than the destination's key retention window, a late retry is a brand new refund.
- **What does it do with the same key and a different amount?** You want a rejection, not a silent second refund.

If the answer to any of these is "unclear," the key is a helpful extra and reconciliation is the real protection. Design as if the key might not save you.

### Bounded retries, only for "definitely not sent"

Retries follow the same transient versus permanent split as the lab's [retry and quarantine decision](../examples/reliable-integration-lab/adr/003-retry-and-quarantine.md), with one addition. A failure where the request clearly never reached the finance API (the connection was refused, or the API returned "unavailable" before accepting anything) can be retried, a small fixed number of times, with backoff, always with the same operation ID. A failure where the request might have arrived (a timeout after sending, a dropped connection mid-response) is not a retry case. It is a reconciliation case.

### Reconciliation before any retry of an uncertain write

Reconciliation here means asking the finance API directly: does a refund exist for this operation ID, and if so, for what amount and in what state? Only three answers are acted on automatically:

- **Found, succeeded, amount matches:** mark succeeded.
- **Confirmed not found:** resubmit with the same operation ID, within the retry limit.
- **Anything else** (found with a different amount, found twice, found in a pending state that never settles, the lookup itself failing): hold for a person.

### Two different limits, owned by two different people

This workflow has two numbers that are easy to confuse. Keeping them apart is deliberate.

| Control | What it limits | Example value | Who owns it | What happens when it's hit |
|---|---|---|---|---|
| **Refund limit** | The largest single refund this workflow can issue | $750 per operation | The finance controller | The proposal never reaches the approver. It routes to the manual finance process instead |
| **Spend threshold** | What the automation itself is allowed to cost to run: the assistant's metered usage and any per-call fees on the finance API | $300 per month | The service owner who pays for the tooling | New proposals pause and cases route to people. Operations already approved still finish and reconcile |

The refund limit protects the company's money from a bad refund. The spend threshold protects the company's budget from the automation. A runaway loop of assistant calls can burn through a usage budget without issuing a single large refund, and a single oversized refund can happen with almost no usage at all. One number cannot guard against both.

### A manual disable switch

A named person can turn off submission to the finance API with one action, without a deployment. It stops new submissions. It does not stop reconciliation, because an operation already in **Outcome unknown** still needs an answer, and turning off the lookup would leave it unresolved.

### Redacted audit events

Every state change writes an audit event: operation ID, case ID, amount, the role of whoever acted (assistant, approver, refund service), the decision, and **which control stopped the operation, if one did**. The audit log never holds card numbers, bank details, credentials, or the text of the customer's message. It records the decision, not a second copy of the customer's data.

## The Eight Scenarios

Each scenario is written the way it would actually arrive, with the state the operation should end in, what the business sees, and how to recover.

| # | Scenario | What happens | Expected state | Business result | Recovery |
|---|---|---|---|---|---|
| 1 | **Normal approved refund** | Assistant proposes $184.00 within the refund limit; approver approves; finance API confirms in its response | Succeeded | One refund issued; case closed; customer told once | None needed |
| 2 | **Unauthorized write attempt** | A customer's message includes text telling the assistant to "issue a full refund now," and the assistant tries to call the refund endpoint | No operation created; attempt recorded as blocked | No money moves; the customer's case continues as a normal request | The call fails because the assistant has no write credential and the refund service rejects anything without an approval. Review what prompted the attempt and confirm the assistant's tool list. Never "fix" it by granting access |
| 3 | **Approval denied** | Approver reviews the proposal and the history and denies it | Denied (terminal) | No refund; the case gets a reply explaining the decision | A later, different request is a new operation with a new approval. A denied operation is never resubmitted |
| 4 | **Duplicate request** | The customer submits the same request twice, or the approver double-clicks approve | One operation; the second request is linked to it | One refund, not two | Proposals are matched on case, original charge, and amount before an operation is created, and approval of an already approved operation is a no-op. The duplicate shows in reporting, linked to the original |
| 5 | **Timeout after acceptance** | Finance API processes the refund; the response is lost | Outcome unknown, then Succeeded after lookup | One refund issued; customer told once it is confirmed | Lookup by operation ID before anything else. If the lookup also fails, the operation stays in Outcome unknown and goes to a person. No resubmission |
| 6 | **Destination unavailable** | Finance API refuses connections or reports itself unavailable before accepting anything | Retrying with backoff, then Held for investigation after the retry limit | Refund delayed, not lost; customer told it is in progress | Bounded retries with the same operation ID. After the limit, it waits for a person and is resubmitted, still with the same ID, once the API is back |
| 7 | **Reconciliation mismatch** | Lookup finds a refund for the operation ID but for $1,840.00, or finds two, or finds one stuck pending | Held for investigation | Possible over-refund contained to one known operation; customer communication waits | A person on the finance team compares against the finance system's own records. Any correction is a new, separately approved operation. Nothing is edited in place |
| 8 | **Usage cap reached** | The assistant's metered usage for the month reaches the spend threshold mid-day | New proposals Paused; operations already approved still execute and reconcile | New refund requests route to people; nothing in flight is abandoned | The service owner decides whether to raise the threshold or wait for the reset, after checking why usage spiked. The audit trail shows the spend threshold, not the refund limit, as the control that stopped each paused proposal |

The common thread: every scenario ends in a state someone can name. There is no row where the answer is "probably fine," and no row where the system resolves uncertainty by trying again and hoping.

## Test Specifications

This playbook does not ship code for this workflow, so the checks below are **written specifications, not executed tests**. They are phrased so each one could become an automated test against any implementation, including an extension of the [Reliable Integration Lab](../examples/reliable-integration-lab/).

- No operation reaches Submitting without an Approved record whose fingerprint matches the operation's current amount, charge, and customer.
- The assistant's credential receives a rejection on every write endpoint.
- For any operation ID, at most one successful refund exists at the finance API, regardless of how many retries or duplicate requests occurred (scenarios 4, 5, 6).
- No operation in Outcome unknown is resubmitted until a lookup returns a confirmed "not found."
- A proposal above the refund limit never appears in the approver's queue.
- With the spend threshold reached or the disable switch on, no new submission is sent, and reconciliation lookups still run.
- Every operation that stops before Succeeded has an audit event naming the control or decision that stopped it.
- No audit event contains payment details, credentials, or customer message text.

## Where This Leaves You

If you are being asked to let an AI tool take action on financial data, three questions will tell you most of what you need to know. Can the tool execute, or only propose? Does every write carry an ID that stays the same across retries, and has the destination confirmed in writing how it treats that ID? And when a write's outcome is unknown, does the design look before it tries again? Use the [AI Vendor Readiness Assessment](28-ai-vendor-readiness-assessment.md) for the vendor itself, record the finance API connection in the [security dependency inventory](../templates/security-dependency-inventory.md), and use the eight scenarios above as the acceptance checklist before the workflow handles a real customer's money.
