# After the Send: Triaging Replies to a Fleet-Wide Integration Notice

*What to do in the days after you notify every integrator about a platform change: sorting each reply into a clear next step, repairing the contact records the send exposed, and turning the results into a status leadership can read.*

## Why the Replies Matter More Than the Send

Most of the planning effort for a platform change goes into the announcement itself: scope, inventory, wording, timing. That work is covered in [Retiring the OAuth Implicit Flow](12-retiring-oauth-implicit-flow.md) and [Leading an Integration Fleet Through a Platform OAuth Enforcement Change](13-platform-oauth-enforcement-fleet-migration.md).

The send is also the most complete test your vendor contact records will get all year. Within a day you learn which contacts are still current, which vendors are already ahead of you, which ones built something you didn't know about, and which help desks have no idea who you are. If those replies are handled one at a time as ordinary email, that knowledge stays in an inbox. If they are triaged, it becomes an accurate integration register and the first real readiness status for the program.

## Step 1: Send So That Replies Are Easy to Sort

A few choices at send time decide how much work the replies take.

1. **One message per integration, not one blind-copied blast.** Each reply then lands in a thread that already names the vendor and the client, and nobody's reply is accidentally sent to everyone.
2. **Name the client and the integration in the opening paragraph.** A vendor serving several of your clients needs to know which connection you mean, and so does their help desk.
3. **Say plainly whether action is required.** "Your integration is unaffected and there is nothing you need to do right now" is a complete and useful sentence. Most replies to a no-action notice are confirmations, and they are quick to close.
4. **Point to documentation first, and invite questions after.** Questions the documentation already answers can then be closed with a link.
5. **Log the send** against each integration in your register, with the date, so "contacted" is a fact rather than a memory.

## Step 2: Sort Every Reply into One Category

Every reply, and every non-reply after a period you define in advance, gets exactly one label.

| Reply | What it tells you | Your next step | Register update |
|---|---|---|---|
| **Already on the target pattern** | The vendor is ahead of the change | Thank them; confirm nothing further is needed | Mark ready; record the pattern they use |
| **Staying on a working alternative by design** | The vendor built their own approach and has a reason to keep it | Acknowledge the reason; confirm the option is on record for them | Record the choice and the reason; revisit at the next notice |
| **Wants to get ahead of the change** | Goodwill and an early adopter | Confirm you will notify them when dates exist; offer documentation | Mark as planning to migrate |
| **Forwarded to another team or named a new contact** | Your contact was the wrong person, or the right one has changed | Thank them and move the thread to the named contact | Replace the contact; keep the old one in history |
| **Bounced: address no longer valid** | The contact left, and nobody told you | Route through the client (Step 3) | Mark contact invalid; open a repair item |
| **Vendor help desk asks who you are** | You are not the vendor's account holder; the client is | Establish standing (Step 4) | Note the account holder and the help desk route |
| **Question answered by the documentation** | The notice worked; the reader needs a pointer | Reply with the specific link | No change |
| **No reply** | Unknown | One follow-up after the window; then treat as unconfirmed | Mark unconfirmed, never ready |

Two rows deserve emphasis. "Contacted" is not "ready," and "no reply" is not "unaffected." The register should never move an integration to ready on silence.

## Step 3: Repair a Bounced Contact Through the Client

When a vendor contact bounces and you have no backup, the instinct is to search the vendor's website for a general inbox. Resist it as the first move.

1. **Remember who owns the vendor relationship.** In most client integrations, the client signed with the vendor and administers that account. The client knows who replaced the person who left; the vendor's general inbox often doesn't know your integration exists.
2. **Ask through the client-facing owner,** in one short internal message: which client, which vendor, that the contact bounced, that there is no backup, and the single question you need answered.
3. **If the same person was the contact for several clients,** send one internal ask per client. Each client may have a different replacement, and mixing them in one thread invites the wrong contact landing on the wrong client's record.
4. **Record a backup contact** for every integration once this round is repaired. A named primary plus a role-based or secondary contact is the standard that would have prevented the gap.

> Hi [Client-facing owner], [Client]'s [Vendor] contact, [Name], bounced when I sent the [change] notice to vendors. The bounce says the address is no longer valid, and we have no backup contact there. Could you ask [Client] who's handling [Vendor] now? That's all I need to get the notice to the right person.

## Step 4: Establish Standing with a Vendor Help Desk

A message sent to a general support address is often answered by a help desk that searches for you as a customer, doesn't find you, and asks who you are. That is good practice on their part, not an obstacle. Answer it in a way that makes verification easy:

1. **State the relationship in one sentence:** who you are to the client, and what you built or maintain.
2. **Name the account holder.** Make it clear the client holds the account and you are their technology vendor for this connection, not a separate customer.
3. **Say why you are writing,** including that the original contact bounced, so the help desk understands the request is about keeping records current.
4. **Invite them to verify with the client first,** if that is their process. Offering it removes any suggestion that you are asking them to bypass their own controls.
5. **Never send credentials, record details, or client data** in this exchange. Standing is about who to talk to, not about access.

> Hi [Name],
>
> Happy to clarify. We are [Client]'s [platform role] provider, and we built and maintain the sign-in connection that lets [Client]'s users reach [Vendor product] directly. [Client] is your account holder; we are their technology vendor for that integration, not a separate customer of yours.
>
> Our contact on file for this integration was [Name], but that address bounced as no longer valid, which is why I reached out: to make sure there is a working contact for integration updates going forward. If it's easier to verify this with [Client] first, that's completely understandable.
>
> Let me know what you need from me.
>
> [Signature]

## Step 5: Respect a Working Alternative

Some vendors reply that they already solved the problem their own way, for example by handling a step with their own redirect and state handling rather than the new native option you just announced. When that happens:

1. **Ask enough to understand the design,** not to approve it. You want to know what you would need to check if the platform changes again.
2. **Don't push a migration with no deadline behind it.** If nothing is being retired, moving a vendor off a working setup adds risk for no benefit to the client.
3. **Make sure the option is on record for them,** so if their approach ever becomes a problem, they already know the native path exists.
4. **Record the decision and the reason in the register.** When a future notice does carry a deadline, this row is where the conversation starts.

## Step 6: Close Every Loop

Every reply gets a short answer, even when nothing is required. A vendor who confirmed they are ready and heard nothing back has no way to know the confirmation landed.

- **Keep it brief and specific.** Thank them, restate the one thing they told you, and say what happens next, if anything.
- **If you missed a reply for a while,** acknowledge it once and move on.
- **Correct the thread if your first reply went to the wrong person.** Loop the right recipient in directly and say why, so nobody has to reconstruct who saw what.

## Step 7: Cover Planned Absences Before They Start

Replies keep arriving after you stop working on the program, and notice periods often run into holidays. Before a planned absence:

1. **Post in each shared vendor channel** with your dates, the open items you expect, and who will watch the channel.
2. **Ask vendors to post in the channel rather than message you directly,** so whoever is covering can see and answer.
3. **Name only open items you actually expect to move,** so the person covering isn't left guessing which threads matter.

## Step 8: Report the Round to Leadership

Roll the register up once the reply window closes.

| Measure | Why leadership cares |
|---|---|
| Count of integrations in each Step 2 category | The real readiness picture, not the send count |
| Contacts that bounced or were reassigned, as a share of the integrations contacted | A health metric for the register itself; a high share means the next urgent change will lose days finding people |
| Vendors already on the target pattern | Shrinks the size of the eventual migration |
| Unconfirmed integrations | The risk list, each with an owner and a next step |

Bring a proposed path for the register as well as the numbers, for example a backup contact required at onboarding and a contact check at each annual review, with an owner for each. A round of replies that ends with a better register has paid for itself even before any migration starts.

## Common Failure Modes

| What went wrong | Consequence | Prevented by |
|---|---|---|
| One blind-copied message to every vendor | Replies can't be tied to an integration | Step 1 |
| No-action notice that doesn't say so | A flood of "what do we need to do?" replies | Step 1 |
| Silence treated as ready | Surprise failures at cutover | Step 2 |
| Bounced contact replaced from a vendor's general inbox | The message reaches someone with no context, or the wrong client's contact | Step 3 |
| Standing asserted instead of offered for verification | The help desk stalls, correctly | Step 4 |
| Working alternatives pushed to migrate with no deadline | Risk added and goodwill spent for no client benefit | Step 5 |
| Replies left unanswered | Vendors stop confirming in the next round | Step 6 |
| No coverage note before an absence | Replies sit unanswered for weeks | Step 7 |
| Leadership told how many were sent | A busy-looking number with no readiness in it | Step 8 |

Related: [Partner Communication Templates](08-communication-templates.md), [Vendor Onboarding](01-vendor-onboarding.md) for setting up contact records correctly the first time, and the [Weekly Integration Status Report](../templates/weekly-integration-status-report.md) for reporting the round upward.
