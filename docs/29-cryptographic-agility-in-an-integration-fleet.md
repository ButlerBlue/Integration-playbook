# Cryptographic Agility in an Integration Fleet: Changing a Signing or Token Mechanism Without Breaking Verification

*How to swap the algorithm, key or credential mechanism underneath a working integration when the two sides are owned by different teams, so the change lands as a planned cutover rather than as a morning of failed requests nobody can explain.*

## Why This Is Harder Than It Looks

Cryptographic agility is the ability to replace a cryptographic component without unnecessarily disrupting operations. In a single application that is a configuration change. Across an integration fleet it is a coordination problem, because of one asymmetry:

**A signing change breaks the verifier, not the signer.**

The system that starts producing a new signature is fine. It does exactly what it was told. The system on the other end, running a library that has never seen that algorithm, rejects everything. And that system usually belongs to somebody else: a vendor, a partner, a different internal team, an application the CRM has no visibility into.

Take the shape this most often arrives in. A CRM sends signed requests through middleware to a financial application. Three parties, two trust boundaries, and at least three places a verification library is pinned to a version somebody chose two years ago. Change the signing algorithm on the CRM side without moving the verifiers first and payment processing stops, at the far end, where the error message will say something unhelpful about an invalid signature.

The whole discipline comes down to one ordering rule, developed in Step 3. Everything else is inventory and proof.

## Step 1: Inventory the Cryptographic Dependencies

You cannot change what you cannot list. This is the same exercise as the integration inventory in [Leading an Integration Fleet Through a Platform OAuth Enforcement Change](13-platform-oauth-enforcement-fleet-migration.md), with different columns.

One row per trust relationship, not per system. Two systems that exchange signed messages in both directions are two rows.

| Column | Why it is on the list |
|---|---|
| **What signs** | The system producing the signature or token |
| **What verifies** | The system checking it. This is the one that breaks |
| **Mechanism** | The algorithm or credential type in use today, named exactly |
| **Verifier library and version** | Pinned versions are where agility actually dies |
| **Who owns the verifier** | A name, not a team. Often a vendor, which sets the timeline |
| **Can it accept two mechanisms at once?** | The single most important field. See Step 2 |
| **Key or secret rotation path** | Whether a change needs a deploy, a config edit or a support ticket |
| **Blast radius** | What stops if verification fails. "Payment processing" and "a nightly report" are not the same risk |

The field that decides the whole plan is whether the verifier can accept the old and the new mechanism simultaneously. Where it can, the migration is routine. Where it cannot, every cutover is a synchronized flag day with both sides on a call, and those should be scheduled, scarce, and rehearsed.

## Step 2: Establish the Compatibility Window

A verifier that accepts both mechanisms at once is what makes a migration safe, because it decouples the two sides. The signer can move on its own schedule, and if it has to move back, nothing on the other end needs to change.

Ask for this explicitly, in writing, before agreeing to any date:

1. **Can the verifier accept both mechanisms at the same time?** If the answer is no, say so in the plan and treat the cutover as an outage-risk event, not a routine change.
2. **How is the accepted set configured?** A config value, an environment variable or a code change, and which of those needs a release.
3. **How long can the window stay open?** Accepting the old mechanism is accepting its weaknesses, so this is a security decision with an end date, not an indefinite state.
4. **What closes it?** Name the step and the owner. A compatibility window nobody closes is how an organization ends up still accepting a deprecated algorithm three years later, and the governance for that is in [Governing Interim Workarounds](14-interim-workaround-governance.md).

## Step 3: The Ordering Rule

**Upgrade every verifier before any signer.**

In that order the worst case is that nothing changes: a verifier that accepts both mechanisms still accepts the old one. In the reverse order the worst case is a production outage at a partner, discovered by their users.

This is the same rule as the token cutover in [Moving a Server-to-Server Integration from Refresh Tokens to Client Credentials](23-refresh-token-to-client-credentials-cutover.md), where the old tokens are revoked only after the vendor has finished switching. Same shape, different layer: make the receiving side ready first, prove it, then move the sending side, then retire the old path.

## Step 4: Prove It With Four Scenarios

Run all four, in a sandbox, and record the result for each trust relationship in the inventory. The first two prove the migration works. The second two prove it fails safely, and they are the ones usually skipped.

| # | Scenario | What is being proved | Pass looks like |
|---|---|---|---|
| **1** | Existing mechanism, unchanged | The baseline still works after the verifier upgrade | Request verifies and processes exactly as before. **Run this after upgrading the verifier, before touching the signer.** If it fails, the verifier upgrade itself was the breaking change |
| **2** | Approved replacement mechanism | The new path works end to end | Request verifies and processes identically. Compare the processed result, not just the HTTP status: a request can verify and still be handled differently downstream |
| **3** | Unsupported or withdrawn mechanism | Rejection is safe and loud | Rejected cleanly, with a clear error, no processing, nothing partially written, and a log entry a human can act on. **A silent accept here is the finding that matters most**, because it means the old mechanism was never really retired |
| **4** | Rollback from a failed migration | The decision to go back is cheap | Signer reverted to the old mechanism, requests verify again, no residue: no half-migrated records, no keys deleted that are still needed, no config that only one person knows how to undo |

Scenario 3 deserves the most attention and gets the least. It is the only one that proves the old mechanism is actually gone rather than merely unused. Test it by sending something signed the old way *after* the window is supposed to be closed, and confirm it is refused.

Scenario 4 is only meaningful if it is rehearsed before the real cutover. A rollback plan nobody has executed is a paragraph, not a plan.

## Step 5: Decide What You Will Watch

Pick the signal before the cutover, because afterwards every graph looks suspicious.

- **Verification failure rate**, split by mechanism. The number that matters is failures of the new mechanism, not total failures.
- **Volume on the old mechanism**, which should trend to zero. A floor that never reaches zero is an integration nobody inventoried in Step 1.
- **Downstream processing counts**, not just verification counts. A verified request that is then dropped is a worse failure than a rejected one, because nothing alerts.
- **The first real failure, by name.** Who sees it, and how long before somebody who can act on it hears.

Set the window for how long you watch before declaring it done, and who declares it.

## Step 6: Close It Out

1. Close the compatibility window on the date set in Step 2, and verify with Scenario 3 that the old mechanism is refused.
2. Retire the old keys or secrets, in the order from the token cutover runbook: retire the path first, then the credential.
3. Update the inventory rows rather than deleting them. The next change starts from this list, and the version numbers are the expensive part to rebuild.
4. Record what the compatibility window cost and what it saved. That is the argument for buying agility before the next deadline rather than during it.

## Common Failure Modes

| What went wrong | Consequence | Prevented by |
|---|---|---|
| Signer moved before the verifier was ready | Verification fails at a partner, discovered by their users | Step 3 |
| Verifier library version never recorded | The plan assumes support that the pinned version does not have | Step 1 |
| Inventory built per system instead of per trust relationship | One direction of a bidirectional exchange is missed entirely | Step 1 |
| Compatibility window opened with no closing date or owner | A deprecated mechanism is still accepted years later | Steps 2 and 6 |
| Only the success scenarios tested | Nobody learns the old mechanism is still silently accepted | Step 4, scenario 3 |
| Rollback written but never rehearsed | The plan is discovered to be incomplete during the incident it was written for | Step 4, scenario 4 |
| Verification measured, processing not | A request verifies, is dropped downstream, and nothing alerts | Step 5 |
| Vendor's timeline assumed rather than asked for | The cutover date is set around a verifier that cannot move by then | Steps 1 and 2 |

## A Note on Post-Quantum Migration

The pattern above is mechanism-agnostic on purpose. It is the same work whether the driver is a deprecated hash, a platform retiring a flow, a key length policy, or a move to post-quantum algorithms.

Post-quantum is worth naming because it is the change most likely to force this exercise on organizations that have never done it, and because the inventory in Step 1 is the long-lead item. Building the list of what signs, what verifies, and which library version is pinned where takes months and is useful regardless of which algorithm eventually replaces which.

**Check the current state of the standards before planning against them.** Which algorithms are finalized, which are draft, and which are under consideration changes, and anything written here about specific standards would age badly. [NIST's post-quantum cryptography project](https://csrc.nist.gov/projects/post-quantum-cryptography) is the primary source. Treat a vendor's claim of readiness as a claim to verify against it, not as a fact.

What does not change is the ordering rule and the four scenarios. Those are true of any mechanism swap.

Related: [Retiring the OAuth Implicit Flow](12-retiring-oauth-implicit-flow.md) for the communication sequence when integrators have to move, [Leading an Integration Fleet Through a Platform OAuth Enforcement Change](13-platform-oauth-enforcement-fleet-migration.md) for running it as a program with leadership reporting, and [Moving a Server-to-Server Integration from Refresh Tokens to Client Credentials](23-refresh-token-to-client-credentials-cutover.md) for the single-integration version of the cutover.
