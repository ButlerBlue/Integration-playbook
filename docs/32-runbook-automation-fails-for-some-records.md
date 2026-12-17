# Runbook: Automation That Works for Some Records and Not Others

*How to diagnose a process that completes for one kind of record and quietly stops for another, starting from what differs between the records and who was running the step, and how to correct an earlier diagnosis without losing the room.*

## Why This Needs a Runbook

A downstream record that should be created automatically sometimes isn't. Someone finds that toggling a status, or re-saving the parent, makes it appear. That manual step becomes the workaround, and the investigation drifts toward timing: two processes racing, a sync arriving late, a trigger firing in the wrong order.

Timing is a reasonable first guess and often the wrong one. When a failure is **consistent for one kind of record and absent for another**, the cause is usually something about the record itself or the user the step runs as, not the clock. A race condition produces intermittent failures across every type. A permission or context gap produces the same failure, every time, for one type only.

The cost of getting this wrong is real. Weeks go into chasing timing, the manual workaround becomes part of someone's routine, and every record it touches looks healthy afterward, which hides how many were affected.

## Step 1: Split the Population Before Forming a Theory

1. **List records that failed and records that succeeded** over the same period, from the same entry point.
2. **Compare their shape, not their timestamps.** Payment method, record type, number of line items, presence of an optional child record (a fee, a discount, a tax line), the page or form they came from.
3. **Look for an attribute that is present on every failure and absent on every success.** If one exists, it is your lead. If failures and successes share every attribute, then timing or volume becomes the better theory.

Write the split down in one sentence before going further, for example: "Every card payment fails; no bank-transfer payment does; card payments carry an extra fee line item and bank transfers carry none." That sentence is what you will hand to whoever owns the fix.

## Step 2: Read Who Created Each Related Record, and When

The audit fields on the related records usually tell the story faster than any log.

1. **Pull `CreatedById` and `CreatedDate`** for every record in the chain: the parent, each child, and the downstream record that should have been created.
2. **On a successful record,** expect the whole chain to share one creator and one moment, typically the user that runs the entry point.
3. **On a failed record that was later fixed by hand,** look for a related record whose creator is the person who ran the manual workaround and whose timestamp matches the workaround, not the original transaction.

That second pattern is the signature. It means the step that creates that record did not complete during the original transaction, and only succeeded when a different user ran it later. The manual workaround wasn't fixing timing; it was supplying a user with more access.

## Step 3: Identify the Running User for the Original Step

Ask which user the step actually runs as when nobody is watching:

| Entry point | Typical running user | What to check |
|---|---|---|
| A public site or unauthenticated form | The site's guest user | The guest user's object permissions and sharing (Step 4) |
| A vendor's API connection | The dedicated integration user | That user's permission sets; see [Configuring an API-Only Integration User](04-api-only-user-setup.md) |
| A signed-in person | That person | Their profile and permission sets |
| Scheduled or platform-initiated automation | A system or automated-process user | How the automation is configured to run |

Then confirm, for the specific step that failed, whether it runs **in the user's context or in system context.** Code and declarative automation can be configured either way, and the answer decides whether the running user's permissions matter at all. Confirm this in your org rather than assuming it from the automation type.

## Step 4: Know the Guest User Ceiling in Salesforce

When the entry point is a public site, the running user is the guest user, and Salesforce deliberately limits what that user can do:

- **Object permissions are limited to Read and Create.** Edit, Delete, View All, and Modify All can't be granted to the guest user profile.
- **Guest users can't own the records they create.** Ownership is assigned to a default owner, an active user in the org.
- **Updates and deletes by a guest user only happen in system mode.** Anything running in the guest user's own context can create a record but can't come back and change it.
- **Guest access to existing records comes only through guest user sharing rules,** which grant read-only access.

So a step that creates a record and then edits it, or creates a child and then updates the parent, can succeed for a signed-in user or an administrator and fail for the guest user. If the failure is caught and not surfaced, nothing in the interface shows it.

The fix is not to widen the guest user's access; the platform won't allow it, and you wouldn't want it. The fix is to change where the step runs: move the follow-up update into logic that is designed to run in system context, scoped tightly to the records the transaction just created. Make that change in a sandbox first, and have the owner of that code review it.

## Step 5: Capture the Actual Error

Theories end when you can see the error.

1. **Set a user-based trace flag on the running user.** For a public site, find the guest user's name under the site's public access settings, then add a debug log trace flag for that user with an appropriate debug level.
2. **Reproduce once, in a sandbox,** through the same entry point and with the record shape that fails.
3. **Look for exceptions that were caught and not rethrown or logged.** A catch block that records nothing turns a loud failure into a silent one. If you find one, the fix includes surfacing the error, not just removing its cause.
4. **Remove the trace flag when you are done.** Every visitor to a public site shares one guest user, so its logs fill quickly and add noise for everyone else.

## Step 6: Route the Fix by Where the Step Lives

The team that reported the failure, the team that owns the payment or form product, and the team that owns the code that broke are often three different groups. Assign the fix to the owner of the step that failed.

| Finding | Owner | What you hand them |
|---|---|---|
| The failing step is in code or automation you build and package | Your developer or packaging owner | The one-sentence split from Step 1, the audit trail from Step 2, and the log from Step 5 |
| The failing step is in a vendor's product | The vendor, with numbered questions | The same evidence, plus the exact record shape that fails |
| The running user's access is misconfigured in one client org | Whoever administers that org's configuration | The specific permission or sharing gap, confirmed in sandbox |

If a vendor's investigation points back at your own code, say so plainly and take it. Evidence that moves ownership is good news: it means the fix is now in the hands of someone who can make it.

## Step 7: Retire the Manual Workaround

The manual fix kept records moving, which was the right call. Now close it out:

1. **Size the backlog.** Use the split from Step 1 to find every affected record in the window, not only the ones someone noticed.
2. **Decide how each one gets repaired,** and by whom, before the code fix ships.
3. **Set an end date for the workaround** tied to the fix reaching production, and tell the people running it when to stop.

See [Governing Interim Workarounds](14-interim-workaround-governance.md) for keeping a workaround a bridge rather than a permanent process.

## Correcting an Earlier Diagnosis

Investigations like this one often go through a wrong theory first. When new evidence overturns one you put forward:

1. **Say it once, in the same place you made the earlier call.** "This changes the diagnosis" is enough. Don't repeat the correction in every later message.
2. **Credit the person whose instinct was right,** by name, in front of the same audience. It costs nothing and it teaches the team that an early hunch is worth raising.
3. **Restate the new mechanism in one or two plain sentences,** so anyone skimming the thread leaves with the right picture.
4. **End with the next concrete ask and its owner.** A correction that ends in a clear next step reads as progress, not as a reversal.

## Common Failure Modes

| What went wrong | Consequence | Prevented by |
|---|---|---|
| Timing assumed because the workaround "re-runs" the step | Weeks spent on the wrong cause | Step 1 |
| Only timestamps compared, not record shape | The one differing attribute is missed | Step 1 |
| Audit fields on related records not read | The workaround's real effect stays hidden | Step 2 |
| Running user assumed to be an administrator | Permission gaps never considered | Step 3 |
| Guest user access widened to make the error go away | A security gap opened, and often refused by the platform anyway | Step 4 |
| Exception caught and not logged | The failure stays silent after the fix | Step 5 |
| Fix routed to whoever reported it | It waits with a team that can't change the code | Step 6 |
| Workaround left running after the fix | Two processes creating the same records | Step 7 |
| A corrected diagnosis repeated or softened | The thread stays confusing; trust erodes | Correcting an Earlier Diagnosis |

Related: [Status Discipline for Vendor Fixes](21-vendor-fix-status-discipline.md) for keeping updates honest while a vendor investigates, the [Defect Escalation Brief](../templates/defect-escalation-brief.md) for handing the evidence to the owner, and [Runbook: Records Missing from an Incremental Sync](10-runbook-records-missing-from-sync.md) for the related case where records never arrive downstream.
