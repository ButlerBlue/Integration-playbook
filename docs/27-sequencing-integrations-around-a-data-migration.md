# Sequencing Several Integrations onto an Org During a Data Migration

*How to bring multiple vendor integrations and an internal sync live on one client org while a data migration is still finishing: the gates that protect record keys, how to share one API allowance on purpose, and who flips each switch.*

## Why This Needs a Sequence

A new client launch rarely arrives one integration at a time. The org is still being loaded or cleaned up by a migration team, an internal sync is waiting to start, and two or three vendors are ready to connect the moment someone says go. Each of those workstreams has its own owner and its own plan. None of them owns the order they land in.

They collide in two places:

- **Record keys.** Integrations match records by the Salesforce record `Id` (see [Identity Keys vs. Record Keys](09-identity-vs-record-keys.md)). If the migration deletes and reloads a record after an integration has stored its `Id`, every downstream reference to it is now pointing at nothing, and nothing errors to tell you.
- **The API allowance.** Salesforce enforces its daily API allocation against the total of all API calls made to the org, not per user and not per integration. Calls from installed managed packages count too. A migration's validation queries, a sync's polling, and a vendor's first full read all draw from the same pool.

Getting the order wrong does not usually fail loudly on launch day. It fails a week later, as orphaned records downstream or an org that stops accepting API calls in the middle of the business day. The sequence below exists so the person running the launch can answer "can we turn the next one on?" with evidence instead of hope.

## Step 1: Gate on Stable Record IDs, Not on Perfect Data

The question to ask the migration owner is narrower than "is the data done?" It is: **will any record on the objects these integrations key on be deleted and recreated from here on?**

| Still happening in the migration | Safe to open integration access? | Why |
|---|---|---|
| Field values being corrected (statuses, roles, addresses) | Yes, usually | The `Id` survives an update. The integration will pick up the corrected values as ordinary changes. |
| Duplicate records being merged | No, not on that object | Merging keeps one record and deletes the other. Anything that stored the losing `Id` is orphaned. |
| Records deleted and reloaded from a corrected file | No | Every reloaded record gets a new `Id`. |
| Parent records still being restructured | No, for the children | Child records may be reparented or recreated along with them. |

Name the objects explicitly in the ask, and say why the answer matters: "None of these record IDs can change once the vendors connect." A migration team that hears "is the data done?" will reasonably answer "not quite," and you will wait for perfection you do not need. A team that hears the narrower question can usually say yes well before the last correction lands.

Write the answer down, with who gave it and when. If an `Id` changes later, that record is what tells everyone the gate was crossed on purpose.

## Step 2: Spend the Shared API Allowance on Purpose

While the migration is running heavy validation queries, inserts, and deletes, keep the allowance clear for it. Starting a vendor's initial read on top of that is how an org reaches its daily ceiling mid-migration.

1. **Say out loud that you are protecting headroom, and for whom.** Client-facing colleagues may not know the allowance is shared. A short explanation, in plain words, prevents someone from approving a vendor's start date that quietly collides with the migration.
2. **Ask the person closest to the migration work a direct question.** Not "how is it going?" but "does the migration still need heavy, high-volume API access, or are we past the point where it would collide with the next integration coming online?" The person closest to the work answers this better than the project plan does.
3. **Release the headroom explicitly.** When the answer is yes, record it the same way as the Step 1 gate. "We are past it" is a decision someone made, not a state the org drifted into.
4. **Watch usage after each new consumer starts.** The API Usage section of System Overview in Setup shows requests over the last 24 hours, and the REST `limits` resource returns `DailyApiRequests` with the maximum and remaining allocation. Check it the day after each integration's first full run, before you open the next one.

If an alert fires anyway, the response is in [Responding to an Org's API Limit Alert](07-api-limit-alert-response.md). The point of this step is to make that page unnecessary.

## Step 3: Open Access One Integration at a Time

Decide the order before anyone asks, and publish it to the vendors and the client team together so nobody negotiates their own slot.

| Order by | Reasoning |
|---|---|
| What other integrations depend on | If a vendor reads data that the internal sync writes, the sync goes first. |
| Expected volume on first run | Start the heaviest initial read when the allowance has the most room, not last when it has the least. |
| Readiness, not enthusiasm | A vendor who is ready but whose dependencies are not waits. Being first to ask is not a reason to go first. |

One at a time means you can attribute any spike, error, or data problem to the consumer that just started. Three integrations turned on the same morning give you one problem with three suspects.

## Step 4: Provision and Hand Off Every Vendor the Same Way

Every vendor on the launch gets the same package, in the same order, through the same channels. The full provisioning standard lives in the [Third-Party Integrator Security Playbook](03-integrator-security-playbook.md) and the division of work in [Partner Integration Intake](16-partner-integration-intake.md). For a multi-vendor launch, the steps that matter most are:

1. **Create the production integration user and test it yourself** against the objects and fields in scope before anyone else touches it. A vendor's first production call should not be how you find a missing permission.
2. **Deliver credentials over the secure credential-exchange channel only.** Not in the shared project channel, not by email, even when the project channel feels private.
3. **Have the vendor activate their own login** (for example, through a password reset you trigger) so the credential is never known to anyone but its owner.
4. **Post a short confirmation in the shared channel** that the user is ready and credentials were delivered, without the credentials. Copy the client lead and your manager so status is visible without a meeting.
5. **Ask the vendor for exactly what the next owner needs** to finish the client-facing setup, such as the link details or identifier their side expects, so that handoff does not stall on a question nobody asked.

Using one sequence for every vendor is what makes a three-vendor launch reviewable. Anyone can look at the shared channel and see who is at which step.

## Step 5: Know Which Credential Each Component Runs As

Middleware and sync tools often use more than one Salesforce login for one integration: one for a managed data sync, another for the runtime that serves API requests or runs scheduled jobs. Granting a permission to the wrong one fixes nothing and leaves extra access behind.

- **Inventory every credential per integration** with what it powers: sync, runtime, scheduled job, reporting. One row per credential, not per vendor.
- **Confirm the run-as user before changing permissions.** [Packaging a Partner Integration](18-packaging-integration-for-reuse.md#confirm-which-user-the-connection-actually-runs-as) covers how to check.
- **Confirm whether your tooling manages the permission set.** Some tools reconcile their own permission sets on a schedule. If yours does, a manual edit may be overwritten on the next reconcile, which means the fix disappears silently and the extra grant you made while investigating may or may not survive. Make the change through the tool's own configuration, and remove anything you added by hand while diagnosing.

## Step 6: Hand the Final Switch to Its Owner

The last step of most launches is configuration that exposes the integration to end users: a link, a tile, a navigation item on the client-facing site. That configuration usually has its own owner, and it should stay theirs even when you have the access to do it yourself.

Give the owner three things in one message:

1. **The trigger.** "Once the vendor gives the go-ahead in [this thread]," with a link to the thread, so they are not guessing when it is time.
2. **The documented steps.** A link to the existing procedure, not a retyped version of it. If the procedure does not exist yet, that is the gap to fix, not something to paper over in a chat message.
3. **Visibility.** Copy the client lead and your manager so the handoff is on record.

This is how a launch scales past the person running it. The owner learns the step once, and the next launch does not route back through you.

## Step 7: Test the Whole Path with a Real Change Before the Date

Before the production date, make one ordinary edit in sandbox to a record in scope and follow it all the way downstream.

- **Pick a field the client will actually change**, such as an email address or a status, not one chosen because it is easy to test.
- **Edit related records too.** If the sync reads fields from a related record but decides what changed using the primary record's timestamp, an edit to only the related record may never be picked up. Confirm in your sync's configuration which record's modification timestamp it filters on. [Records Missing from an Incremental Sync](10-runbook-records-missing-from-sync.md) covers the wider family of changes that never trigger a sync.
- **If the change does not arrive, separate the causes before you escalate:** is the object mapped at all, does the query select that field, does the run-as user have access to it, or is it a logging gap that hides a change that did arrive? Each has a different owner.
- **Record the result,** including when the test edit was your own. A test edit nobody can account for becomes someone else's investigation next week.

## Who Owns What

| Decision or task | Owner | Consulted | Informed |
|---|---|---|---|
| Record IDs are stable on in-scope objects (Step 1) | Migration owner | Integration lead | Client lead, manager |
| Release of protected API headroom (Step 2) | Integration lead | Migration owner | Client lead |
| Order integrations go live (Step 3) | Integration lead | Vendors, internal sync owner | Client lead, manager |
| Production users and credential delivery (Step 4) | Integration lead | Vendor technical contact | Client lead |
| Vendor build ready for production | Vendor | Integration lead | Client lead |
| Client-facing configuration (Step 6) | Configuration owner | Integration lead | Client lead, manager |
| End-to-end test result (Step 7) | Integration lead | Internal sync owner | Manager |

## Reporting the Launch Upward

Leadership does not need the steps. It needs to know which gate each integration is waiting on and whether that gate is inside the team's control. A one-line status per integration covers it:

| Integration | Waiting on | Owner of that gate | Measured against |
|---|---|---|---|
| [Integration name] | [e.g., Record ID gate on in-scope objects] | [Migration owner] | [Launch date] |

Fold this into the [Weekly Integration Status Report](../templates/weekly-integration-status-report.md) during launch weeks. The [Multi-Integration Launch Plan](../templates/multi-integration-launch-plan.md) template holds the full tracker.

## Common Failure Modes

| What went wrong | Consequence | Prevented by |
|---|---|---|
| Integrations opened while the migration was still recreating records | Downstream systems hold IDs that no longer exist; no errors surface | Step 1 |
| Waiting for "data done" when only field corrections remained | Launch delayed for no technical reason | Step 1 |
| Vendor's initial read started during heavy migration work | Org reaches its daily API ceiling; every integration stalls | Step 2 |
| Several integrations turned on the same day | Any spike or data problem has several possible causes | Step 3 |
| Credentials pasted in a project channel | Credential exposure; rotation required before launch | Step 4 |
| Permission granted to the wrong component's user | Problem persists, and extra access remains | Step 5 |
| Manual edit to a tool-managed permission set | Fix silently reverted on the next reconcile | Step 5 |
| Integration lead makes the client-facing change because they can | The owner never learns it; every launch routes through one person | Step 6 |
| Only primary-record edits tested | Related-record changes fail silently after launch | Step 7 |
