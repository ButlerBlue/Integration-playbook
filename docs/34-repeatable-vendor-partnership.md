# Turning One Vendor Integration into a Repeatable Partnership

*How to run the second vendor, and the tenth, from a standard you already have: what to send on day one, the gates between phases, who owns each step, and the questions that are cheap early and expensive late.*

## Why This Needs Its Own Runbook

The first full partnership build with a vendor is slow for a good reason. Both sides are finding out what the other one needs, one question at a time, usually by email. The vendor learns how your orgs handle permissions and identity. You learn how their product behaves. Most of the calendar goes to waiting for the next answer, not to building.

Nearly all of those answers are the same for the next vendor. If they stay in an inbox, the next build starts from zero. If they become a standard you hand over at the start, the next build starts where the first one ended.

Three other pages cover the parts. [Partner Integration Intake](16-partner-integration-intake.md) decides whether a request is ready. [Packaging a Partner Integration](18-packaging-integration-for-reuse.md) covers the Salesforce mechanics and the reasons behind them. This page is the order of operations that connects them, and the [Vendor Partnership Launch Kit](../templates/vendor-partnership-launch-kit.md) is the fill-in version to copy for each vendor.

## What to Move to Day One

Each row is something that tends to surface late in a first build, when it means rework. Raised on day one, it's a sentence in a document.

| Found late, it costs | Send or ask on day one |
|---|---|
| A permission set rebuilt after the package is already versioned | The access standard: one permission set for the connection, a separate one for staff, no License value on either |
| Weeks of testing on the wrong kind of user | The sign-in standard: Client Credentials, running as an API-only user, from the first sandbox test |
| Debating access field by field | A request for the vendor's call inventory: every query, every write, and the fields each one touches |
| A package that can't be promoted | The release standard: build the candidate with `--code-coverage`, one installation key per version, delivered over the secure channel |
| A production install that stops on a missing dependency | The minimum version of your own package, read from the vendor's project file and checked against each client's org |
| People who arrive with no link to their CRM record | The matching rule: durable identifier first, email second, and what happens when an email matches nobody or more than one person |
| A sign-in link that has to be changed after launch | The short code that identifies each client in the vendor's URLs. Reuse the short name your team already has for that client |
| Guidance written about a vendor setting that turns out to do something else | A walkthrough of the vendor's own admin screen: what each switch does, who can see it, and which one people outside the team would notice |
| An install guide drafted, corrected and redrafted | A shared document the vendor owns and you review, started when the sandbox works rather than the week of launch |

Send it as one package, not as answers when asked. A capable vendor will build to a standard on the first try if they can read it before they start.

## The Path at a Glance

| Phase | Gate to leave it | Owner of the gate |
|---|---|---|
| 1. Agree | Written client approval, named contacts on both sides, a real target date | Integration lead |
| 2. Hand over the standard | Vendor confirms they've read it and returns the call inventory | Vendor |
| 3. Build in a sandbox | The vendor's connection test passes as the API-only user | Vendor |
| 4. Package and release | A released version, installed in the sandbox from its install link | Vendor builds, integration lead installs |
| 5. Prove it with real shapes of data | Every check in the kit passes, including a person who matches and one who doesn't | Integration lead |
| 6. Set up production | Installed, access audited, connection test passed, one small export checked | Integration lead |
| 7. Go live | The client approves, then the link opens | Client approves, configuration owner publishes |
| 8. Turn it into the standard | Guide, register and lessons updated within a week | Integration lead |

A gate with no name and date next to it hasn't been passed.

## Phase 1: Agree

1. **Get the client's written approval before anything is provisioned.** It names the vendor, the purpose and the data. This is the record you'll be asked for later, so save it where the client's other approvals live.
2. **Name one technical contact on each side,** and one person at the client who can say yes to the launch.
3. **Set up the secure credential channel now.** Client secrets and installation keys never travel by email, chat or ticket, and it's much easier to hold that line when the alternative already exists.
4. **Decide who else needs to know.** Client-facing colleagues should hear about a launch from you before the client asks them about it. One short note at kickoff and one before go-live is usually enough.

## Phase 2: Hand Over the Standard

Send the build standard from the kit in one message, along with the questions that only the vendor can answer. Number the questions. Numbered questions come back answered in order, and a missing number is visible to both of you.

Explain the reason next to each rule. "Leave the License field empty" reads like a preference until you add that Salesforce accepts the file and silently drops access to standard objects. A vendor who knows why will apply the rule to cases you didn't think to list.

## Phase 3: Build in a Sandbox

1. **Create the connector user, the external app and the permission sets the way production will have them.** Shortcuts taken here, such as an admin user or a hand-built permission set, have to be found and undone later.
2. **Ask the vendor to build a connection test into their product** if they don't have one. The useful version does more than say Success: it lists each object it can reach, the fields it can see, and how many records it finds. Compare the record count with the number an administrator gets for the same object. A much smaller number means the connection works but can't see everyone, which no error message will tell you.
3. **Read the whole list of fields, not just the ones you expected.** Anything extra is access the user holds from somewhere else, usually its profile. [How to trace it](18-packaging-integration-for-reuse.md#audit-everything-the-user-holds-not-just-your-permission-set).

## Phase 4: Package and Release

The mechanics are in [Releasing a Version Production Can Install](18-packaging-integration-for-reuse.md#releasing-a-version-production-can-install). Three habits keep this phase short:

- **Install the released version in the sandbox from its link,** even if the same changes were already deployed there. A deploy proves the change works. Only an install proves the package does.
- **Keep one release record** with the version number, version ID, what changed, and where it's installed. Version numbers get mistyped in email, and the vendor's project file is the copy to trust.
- **Read logs to the last line before replying.** A failed promote or a component marked Unchanged often has a harmless explanation in the log itself.

## Phase 5: Prove It with Real Shapes of Data

A passing export proves that records were created. It doesn't prove they're right. Test each of these, and write down which record you used:

| Test | What it proves |
|---|---|
| A person who signed in through single sign-on and has a CRM record | The durable identifier matches |
| A person with no identifier whose email is on one CRM record | The fallback match works |
| A person who matches nobody | The lookup stays empty and the flag turns on |
| An email that appears on two CRM records | The vendor's rule for duplicates is what they said it is |
| Every role that links to a person, not only the main one | Each role's lookup and flag work independently |
| The same export run twice | Nothing is duplicated |

If every test account uses a made-up address, none of them can match, and the matching has never been tested no matter how many records arrived. That gap is easy to miss because everything else looks healthy. Record it as untested, and plan to close it with one real person in production before launch.

## Phase 6: Set Up Production

Production repeats the sandbox. The order matters because each step makes the next one safe to do.

1. **Confirm the dependency.** Check the client's installed version of your package against the minimum in the vendor's project file.
2. **Install the released version as an administrator, choosing Install for Admins Only.** The API-only user can't install anything. Installing for all users opens the new objects to every cloned profile, and in a mature client org some of those belong to other vendors' connections.
3. **Prove who can see the new objects** with a query, rather than assuming the install option did it.
4. **Assign the packaged permission set and remove whatever the user had before.** Keep the old one, unassigned, until the first export has been checked. It's your way back.
5. **Deliver production credentials over the secure channel,** labeled as production.
6. **Have the vendor run the connection test,** then compare counts and fields again. Production has its own sharing rules and its own history, so the sandbox result doesn't carry over.
7. **Agree who may run the first live export,** and ask everyone else to wait. An enthusiastic client administrator with an export button can get there before the checks do.
8. **Run one small export with a real person, and check the records by hand.**

Leave staff access and the public link alone until all eight are done.

## Phase 7: Go Live

1. Give the staff the client named their permission set, so they can see records from the first day.
2. Get the client's yes in writing.
3. Publish the link, visible to staff first if your portal allows it, then to everyone.

**Publishing the link is the launch.** Everything before it can be fixed quietly. Once people can use it, real submissions start arriving.

Know the difference between a link someone published and a link that shows up because one person has used it before. Many single sign-on dashboards list every application a person has signed in to before, so a tester may see the vendor's name there while nothing has been published to anyone else. Check the portal's configuration before you conclude that something launched early.

Avoid launching in the last working days before a holiday or your own time off. If the dates can't move, stop at the end of phase 6 and leave a written handoff: what's done, what's left, who decides, and what nobody should touch.

## Phase 8: Turn It into the Standard

Do this within a week, while the reasons are still fresh.

- **The vendor's install guide becomes the onboarding checklist** for their next client. Correct anything that happened differently from how it was written.
- **Add the vendor to your integration register:** app, connector user, package version, contacts, and which clients are live.
- **Publish an internal page for the people who'll be asked about it.** Put who it's for and how to start at the top. For each step say what they're doing and why, and define the vendor's terms in words your team already uses.
- **Move each new lesson into the build standard,** not into a separate lessons-learned file that nobody opens at the start of the next project.

## The Second Client and the Second Vendor

These get faster for different reasons, so plan them differently.

| | Same vendor, next client | New vendor |
|---|---|---|
| **Reused** | The package, the guide, the connection test, the working relationship | The build standard, the kit, the gates, the check queries |
| **Still new every time** | Client approval, credentials, connector user, dependency version, sharing rules, one real export | The call inventory, the vendor's admin controls, how they match people, their release habits |
| **Start at** | Phase 1, then straight to phase 6 after a sandbox install | Phase 1 |

For the same vendor's next client, the work is a checklist and most of it is yours. For a new vendor, the standard removes the questions about your side, which leaves the time for the questions about theirs.

## Working Habits That Save the Most Time

- **Answer every open point, not only the latest email.** When messages pile up, reply once, in order, and say which ones you've closed.
- **Check your sent mail before you write "as I mentioned."** A drafted answer that never went out looks exactly like an answered question from your side.
- **Ask how a vendor's setting behaves before you write guidance about it.** A switch labeled Live may only choose which credentials are used.
- **Keep what you've confirmed apart from what you've been told.** "They fixed it" and "I checked the field in the sandbox" are different statements, and the launch depends on the second one.
- **Correct your own mistakes in the open.** A vendor who sees you do it will report theirs sooner, which is worth more than looking right.
- **Keep other vendors out of it.** An access review will show you what else a client has installed. That's the client's information, not something to share with the vendor you're helping.
- **Say thank you, and be specific.** A partnership is people who'll be working together again on the next client.

## Common Failure Modes

| What went wrong | Consequence | Prevented by |
|---|---|---|
| Standards explained one question at a time | Each answer arrives after the vendor has already built something else | Phase 2 |
| Connection test only reports Success | Limited visibility looks the same as full visibility until people go unmatched | Phase 3 |
| Fix deployed to the sandbox but never installed as a package | First real install of the new version happens in production | Phase 4 |
| Every test person was made up | Matching reported as working when it was never exercised | Phase 5 |
| One role's flag was copied from another role | The flag stays quiet for the exact records it exists to catch | Phase 5 |
| Package installed for all users | Other vendors' connections can read the new objects | Phase 6 |
| Someone runs a full export before the first one is checked | A small correction becomes a cleanup | Phase 6 |
| Link published before staff could see the records | The first submissions arrive with nobody able to read them | Phase 7 |
| Lessons kept in email | The next vendor asks the same questions, and you write the same answers | Phase 8 |

Related: [Vendor Onboarding](01-vendor-onboarding.md), [Third-Party Integrator Security Playbook](03-integrator-security-playbook.md), [Identity Keys vs. Record Keys](09-identity-vs-record-keys.md), [Status Discipline for Vendor Fixes](21-vendor-fix-status-discipline.md), and [Vendor and Integration Offboarding](05-vendor-offboarding.md) for the day it ends.
