# Vendor Partnership Launch Kit (Template)

*Everything a new packaged-integration partnership needs in one file: the message to send on day one, the build standard, the questions to ask, the checks to run, and the record of what passed. Copy it once per vendor and client.*

**How to use it:** replace everything in `[brackets]`. Send sections 2 to 4 to the vendor at kickoff, all at once. Keep the rest internal. Never write a client secret or an installation key in this file; record only who delivered it, how, and when. The reasoning behind each step is in [Turning One Vendor Integration into a Repeatable Partnership](../docs/34-repeatable-vendor-partnership.md).

## 1. Partnership Summary

| Field | Value |
|---|---|
| **Vendor and product** | [Name, one line on what it does] |
| **Client** | [Name] |
| **Client short code used in URLs** | [The short name your team already uses for this client] |
| **Written client approval** | [Link to the saved approval, date] |
| **Vendor technical contact** | [Name] |
| **Integration lead** | [Name] |
| **Who at the client approves go-live** | [Name] |
| **Secure credential channel** | [Tool, and both handles] |
| **Target date** | [Calendar date] |
| **Dates to avoid** | [Holidays, data freezes, time off] |

## 2. Day-One Message to the Vendor

> Hi [Name],
>
> I'm glad we're doing this. To save us both a lot of back and forth, I'm sending everything our side needs up front.
>
> Attached is our build standard for Salesforce integrations, with the reason next to each rule, and a short list of numbered questions about how your product works. If you can answer those and send me a list of every query and write your integration makes, I can set up your sandbox access to match.
>
> Client secrets and installation keys go through [secure channel] only, never email. My handle there is [handle]. What's yours?
>
> Once the sandbox works, I'd like us to start one shared install guide that you own and I review. It becomes the checklist for your next client with us.
>
> [Sign-off]

## 3. Build Standard

| Rule | Why |
|---|---|
| Connect with the Client Credentials flow, running as an API-only integration user, from the first sandbox test | Tests only count when they run as the user every client will have |
| One permission set for the connection, a separate one for staff who view records | The connection gets only what it uses, and gaps show up in testing instead of in production |
| Leave the License field empty on both permission sets | Salesforce accepts a set tied to the integration license, then silently drops its access to standard objects |
| Request only the objects and fields in your call inventory. Read and Create unless you update records | A smaller request is approved faster and installs in more orgs |
| Match people on [durable identifier] first, then email. Leave the lookup empty when nobody matches | Email changes. A placeholder record hides the problem |
| Give every lookup to a person its own no-match flag, testing that same lookup | A flag that tests a different lookup stays quiet for the records it should catch |
| Create child records through the parent's External ID | You never need to store our record IDs |
| Declare our package as a dependency at the lowest version you need: [minimum version] | The install stops with a clear message instead of failing later |
| Build the release candidate with `--code-coverage`, then promote it | Production only accepts promoted versions, and a version built without the flag can't be promoted |
| Set an installation key on every version and tell us which version it belongs to | Keys are per version |
| Provide a connection test that lists objects, fields and record counts | It answers most support questions without a call |

## 4. Questions for the Vendor

1. Which objects and fields does each query read, and what does each write create or change?
2. How do you decide that a person in your product is the same person in Salesforce? What's the second choice when the first is blank?
3. What happens when an email matches more than one Contact? When it matches none?
4. Which roles in your product link to a person, and does each one have its own lookup?
5. What does each switch in your admin screen do? Which one would someone outside the team notice?
6. Who can start an export, on the client's side and on yours?
7. Do you keep test and live credentials separately for each client?
8. What does the sign-in link look like for one client, and what identifies the client in it?
9. If we run the same export twice, what happens?
10. How will you tell us about a new version, and what will the notice include?

| # | Answer | Confirmed by test? |
|---|---|---|
| 1 | [ ] | [Yes, how / Not yet] |
| 2 | [ ] | [ ] |
| ... | [ ] | [ ] |

## 5. Gate Tracker

| Gate | Passed? | Who confirmed | Date | Evidence |
|---|---|---|---|---|
| Client approval saved | [ ] | [ ] | [ ] | [Link] |
| Build standard sent, call inventory returned | [ ] | [ ] | [ ] | [ ] |
| Sandbox connection test passed as the API-only user | [ ] | [ ] | [ ] | [ ] |
| Released version installed in the sandbox from its link | [ ] | [ ] | [ ] | [Version ID] |
| All rows in section 8 passed in the sandbox, or marked untested | [ ] | [ ] | [ ] | [ ] |
| Production installed, access checks clean | [ ] | [ ] | [ ] | [ ] |
| Production connection test passed, counts compared | [ ] | [ ] | [ ] | [ ] |
| One small production export checked by hand | [ ] | [ ] | [ ] | [ ] |
| Client approved go-live in writing | [ ] | [ ] | [ ] | [ ] |
| Link published | [ ] | [ ] | [ ] | [ ] |

## 6. Release Record

| Version | Version ID | Promoted | What changed | Sandbox installed | Production installed | Key delivered (channel, date) |
|---|---|---|---|---|---|---|
| [1.2.0.1] | [04t...] | [Date] | [ ] | [Date] | [Date] | [ ] |

Copy the version from the vendor's project file or `sf package version report`, not from an email.

## 7. Access Checks

Run each one in the sandbox, then again in production. Replace the object and user names with your own.

**Who can read the vendor's objects?** Expect the packaged permission sets, System Administrator, and anything with View All Data. Any other profile needs an explanation.

```sql
SELECT Parent.Label, Parent.Profile.Name, SobjectType, PermissionsCreate, PermissionsEdit
FROM ObjectPermissions
WHERE SobjectType = '[Vendor_Object__c]'
AND PermissionsRead = true
```

**What can the connection read on Contact, and where does each grant come from?** Expect only the fields in the call inventory. A value in the profile column means the grant isn't from the package.

```sql
SELECT Parent.Label, Parent.Profile.Name, Field, PermissionsEdit
FROM FieldPermissions
WHERE SobjectType = 'Contact'
AND PermissionsRead = true
AND ParentId IN (
  SELECT PermissionSetId
  FROM PermissionSetAssignment
  WHERE Assignee.Username = '[connector user]'
)
```

**Is the version you think is installed really installed?**

```bash
sf package installed list --target-org [alias]
```

| Check | Sandbox result | Production result | Follow-up |
|---|---|---|---|
| Object access | [ ] | [ ] | [ ] |
| Contact field access | [ ] | [ ] | [ ] |
| Installed version | [ ] | [ ] | [ ] |
| Contacts the connection counts | [ ] | [ ] | [ ] |
| Contacts an administrator counts | [ ] | [ ] | [Should match] |

## 8. End-to-End Tests

| Test | Record used | Expected | Sandbox | Production |
|---|---|---|---|---|
| Person with the durable identifier | [ ] | Linked, flag off | [Pass / Fail / Untested] | [ ] |
| Person with no identifier, email on one Contact | [ ] | Linked, flag off | [ ] | [ ] |
| Person who matches nobody | [ ] | Lookup empty, flag on | [ ] | [ ] |
| Email on two Contacts | [ ] | [The vendor's stated rule] | [ ] | [ ] |
| Second role that links to a person | [ ] | Its own lookup and flag are right | [ ] | [ ] |
| Same export run twice | [ ] | No duplicates | [ ] | [ ] |

Write **Untested** rather than leaving a blank. An honest gap can be planned for.

## 9. Go-Live Order

- [ ] Dependency version confirmed in production
- [ ] Released version installed by an administrator, Install for Admins Only
- [ ] Access checks clean
- [ ] Packaged permission set assigned, the previous one removed but kept
- [ ] Production credentials delivered over the secure channel, labeled as production
- [ ] Connection test passed, counts compared
- [ ] Everyone who can export knows who runs the first one
- [ ] One small export with a real person, records checked by hand
- [ ] Staff permission set assigned to the people the client named
- [ ] Client's written yes
- [ ] Link published
- [ ] Previous permission set deleted, extra profile access removed

## 10. Close-Out

| Item | Done? | Link |
|---|---|---|
| Install guide corrected to match what happened | [ ] | [ ] |
| Integration register updated | [ ] | [ ] |
| Internal page published, with what and why for each step | [ ] | [ ] |
| New lessons added to section 3 or 4 of the master copy of this kit | [ ] | [ ] |
| Vendor thanked, next client discussed | [ ] | [ ] |
