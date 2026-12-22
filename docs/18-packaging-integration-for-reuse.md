# Packaging a Partner Integration into a Reusable Salesforce Package

*Turning a one-off, hand-configured vendor integration into an installable package, so the fifth client takes an afternoon instead of the two months the first one took.*

## Why Package This at All

The first time you provision a third-party integrator, the work is necessarily manual: a scoping conversation, a permission set built field by field, a round of "why can't I see this record" debugging, a few iterations once the integrator's code is actually running against real data. That process produces real knowledge, exact objects, exact fields, exact edge cases, but by default it lives nowhere except a permission set sitting in one client's org and an email thread.

The fix is to turn that permission set, those custom objects, and the dependencies between them into a Salesforce **Unlocked Package**: a versioned, installable artifact that reproduces the same access model in a new org in minutes. The integrator (or you, if you own the client-side objects) builds it once. Every client after the first is an install plus a short checklist, not a repeat of the original multi-week conversation.

This doc walks through what breaks when you try to package something that was built by hand, why each fix is the right one and not just a workaround, and the packaging mechanics themselves. The running example is a fictional grant-management platform, **ExampleGrants**, syncing applications and reviewer data into a nonprofit's CRM. None of the specifics are real; the failure modes are.

## Before You Package Anything: Prune to What's Actually Used

A permission set built by hand accumulates grants defensively. Someone asks "will I need this later," the answer is "maybe," and the field or object gets added just in case. That habit is harmless in a single hand-configured org. It becomes a hard build error the moment you try to package it.

Package builders validate that every component a permission set references actually exists in the build context. If `ExampleGrants_Platform_Access` has field-level security on a field that belongs to a different vendor's managed package, say a `Membership__c` object that ships with the host CRM's own installed package, the build fails outright: that object doesn't exist in a clean build org, and it won't exist in every future client's org either, since not every client necessarily has that other package installed at all.

The fix is not a workaround, it's the audit you should have done regardless: does the integration's actual code ever read or write this field? If ExampleGrants's export logic never queries `Membership__c`, because it already knows someone is an applicant or a reviewer from its own records, then the grant was defensive, not functional, and removing it is correct independent of the build error. A package that only declares what it actually uses is more portable, not less complete; a new client's org without that other vendor's package installed will work with it immediately instead of failing for a reason nobody can explain from the error message alone.

Two things to check with equal care, but that often turn out differently:

- **Record type visibility** on an object you don't own is almost always safe to drop. It only controls which record type a user can *select* when creating or editing a record, something an API integration never does and a read-only admin view doesn't need either.
- **Field permissions on a field your integration actually reads at runtime** are not safe to drop, even if removing them also clears a build error. If the field carries the identifier your integration uses to resolve a person (see the next section), deleting the permission makes the package build but silently breaks the integration the moment it installs somewhere that isn't already compensating for the gap some other way.

Don't apply the same fix to both. The build error looks identical either way; the correct response does not.

### Derive the Grants From an Inventory of Calls

The fastest way to settle what a permission set needs is to stop debating it field by field and ask the integrator for an inventory: every query the integration runs, with the exact fields it selects and filters on, every write with its HTTP method and endpoint, and any metadata calls such as `describe`. A good inventory takes the integrator an hour to write and replaces weeks of guessing. Derive each grant from it:

- **Reads** need object Read plus field-level Read on every field a query selects or filters on. A query that names a field the user can't see fails outright with a `No such column` error, so gaps here are loud, not silent.
- **Create-only writes** need object Read and Create, nothing more. Edit, Delete, Modify All and View All are all unnecessary if the integration never updates or deletes. Field-level Edit is still needed on every field the integration sets, because field-level Edit is what allows a value to be set on create, not just on update.
- **Record sharing** decides whether object permissions are enough. An object's internal sharing default (`sharingModel` in its metadata) governs internal users, and an integration user counts as internal, so a Public Read/Write default already lets it see and edit every record without Modify All. The external sharing default (`externalSharingModel`) only governs external users, such as people logging in through a customer site, and Private is usually right there.
- **System permissions** follow the same rule. Apex REST Services, for example, only matters if the integration calls custom Apex REST endpoints, not Salesforce's standard REST API.

One caution about the permission set that already works in the org. A hand-built set assigned to the integration user months ago is the best evidence you have of what that kind of user can hold, and it's worth retrieving and comparing (see the license section below). It is rarely the right shape to package, though. Hand-built sets tend to grant full access plus Modify All, app and record type visibility, and fields the code never touches. Use it to answer "what works for this kind of user," then take the actual grants from the inventory.

## Split the Permission Set by Who's Using It

Most integrations need two kinds of access, and conflating them into one permission set hides gaps until they surface in production:

| Permission set | Who holds it | Needs |
|---|---|---|
| **API / integration user** | The automated process making callouts | Object and field CRUD on exactly what it reads and writes. No tab visibility, no record type visibility, no UI-facing grants at all, this identity never opens the Salesforce UI. |
| **Admin / platform access** | A human administrator browsing the synced data | Tab visibility so the custom objects appear in the app, record type visibility if they'll create or edit records by hand, plus whatever fields they need to see. |

The trap: if your test user has both permission sets assigned at once, which is the easy way to test, everything appears to work regardless of which permission set actually carries which grant. The gap only shows up once a real deployment assigns the integration user *only* the API-facing permission set, the way it's meant to be scoped, and the automated process suddenly can't read a field it's always been able to read in testing.

Audit each permission set against what actually uses it, not against what a stacked test user can see. If the integration code resolves a person by an identifier field, the API permission set needs read access to that field directly, independent of whatever the admin-facing permission set separately grants.

### Leave the License Field Empty on the API-Facing Permission Set

Salesforce has a dedicated user license for exactly this kind of identity, called **Salesforce Integration**. It's API-only, it can't log into the UI, and that's what an integration user should look like, so it's a good choice for the user. The trap is in the permission set. Every permission set has an optional **License** field (`<license>` in its metadata), and it feels tidy to set it to Salesforce Integration on the API-facing permission set so it matches the user it's built for.

Don't. A permission set tied to the Salesforce Integration user license can only carry what that license allows by itself, and that doesn't include standard CRM objects like Account and Contact. The deploy doesn't fail. Salesforce accepts the file, quietly drops the standard-object grants, and keeps everything else. The integration user then can't read the Contacts it's supposed to match against, which surfaces later as a matching failure that looks like an identity problem rather than a permissions one.

For a Salesforce Integration user, standard-object access comes from a separate **permission set license** called **Salesforce API Integration**, assigned on the user record (in Setup, open the user and use the Permission Set License Assignments related list). The full setup:

- **The integration user** holds the Salesforce Integration user license plus the Salesforce API Integration permission set license.
- **The API-facing permission set** has no License value. Some guides suggest setting it to Salesforce API Integration instead, but leaving it empty is the more common recommendation, and it's the option that doesn't tie your permission set to a license every client org has to provision.
- **The admin-facing permission set** has no License value either. Setting it to the integration license would make it impossible to assign to any human user, since nobody browsing the UI can hold an API-only license.

If you've already deployed a permission set with the license set, removing the `<license>` line and deploying again won't fix it. Salesforce keeps the license on a permission set that already exists, and the next retrieve brings the line straight back. The fix is to delete the permission set in a sandbox (unassign it from every user first), redeploy it without the license, and reassign it. Any package version you built while the license was there still carries it, so build a new version after the fix and don't install the old one anywhere.

Once the license is gone, put standard-object read access and the API Enabled system permission in the permission set itself, not the profile. While the license is on, Salesforce won't let the permission set hold either one, and the tempting workaround is to grant them through the integration user's profile instead. That works in the org where you set it up and nowhere else predictably: the permission set travels with your package, while the profile is whatever each client's admin happens to assign, and the integration user may not even be on the profile your package ships. If you want proof before you commit, retrieve the permission set that already works for that same user and compare. A working set with no License value that still carries standard-object access and API Enabled for an API-only user settles the question.

#### How It Shows Up: Run a Round-Trip Diff

The tell is a permission set that reports **Changed** on every single deploy, even when nobody has edited it. That's the org telling you the file you sent and the version it kept don't match. To see exactly where they differ, commit your local files, then deploy, retrieve the same components back, and diff:

```bash
sf project deploy start --target-org SourceOrg --source-dir force-app
sf project retrieve start --target-org SourceOrg --metadata \
  PermissionSet:ExampleGrants_API_Access \
  PermissionSet:ExampleGrants_Platform_Access \
  Profile:"ExampleGrants Integration User"
git diff force-app/main/default
```

Read the diff in two directions. **Removals** are grants the org refused to keep, and each one needs an explanation. A license restriction like the one above is the most likely cause. **Additions** are usually harmless: settings the org created on its own that your local copy never had, such as tab visibility entries on a profile. Keep those so the next diff starts clean.

Don't use the retrieve command's own status column for this. In practice it can flag every file it writes as Changed, including files whose content didn't change at all. In one real run it marked all 113 retrieved files as Changed while the diff showed real differences in only a handful. The diff is the test.

### Confirm Which User the Connection Actually Runs As

A permission set only proves something when it's tested on the user the integration really runs as, holding the license your clients will really use. That's easy to get wrong without noticing, because the authentication flow quietly picks the user for you.

An integration built on the Authorization Code flow (a browser sign-in that hands back a refresh token) can only run as a user who can reach Salesforce's sign-in and consent screen. An API-only integration user can't. So during the build, the connection drifts onto whatever test user was able to sign in, usually one on a full license, and every permission test from then on validates the wrong license. The API-only user you provisioned sits unused, and nobody notices until the package is close to shipping. Given how differently the two licenses treat the same permission set (see the license section above), passing tests on the wrong one proves very little.

Two signals that this has happened:

- **The integrator stores a refresh token per org**, or is planning a "get a new token" or "reconnect" button in their admin screen. An unattended server-to-server sync shouldn't ever need a person to sign in again.
- **The user on the connection isn't the API-only user you set up.** Ask the integrator which username their stored credentials belong to, or check Login History for whose API logins are actually arriving.

The fix is to change the flow before you finish testing, not after. Move the integration to the Client Credentials flow with the API-only integration user as the app's run-as user (setup details in [Debugging Authorization Code + PKCE](15-debugging-oauth-pkce-flows.md#when-the-connecting-user-cant-reach-a-login-screen-client-credentials-flow)). The integrator then stores only the org's My Domain address, the client ID and the secret, there's no refresh token to expire or rotate, and every test from then on runs as the user your clients will actually provision. Enabling Client Credentials on the app adds a flow rather than replacing one, so the existing connection can keep running while the integrator switches; confirm that in a sandbox before relying on it.

### Audit Everything the User Holds, Not Just Your Permission Set

Salesforce access is additive. What the integration user can see is its permission sets plus its **profile**, and the profile is the part nobody packaged. Over the years, other packages and other admins add field access to the profiles in a client's org, so a user whose permission set grants a handful of Contact fields can turn out to read many more that have nothing to do with your integration. Nothing breaks, so nothing reports it.

Ask Salesforce for every field grant the user holds and where each one comes from. The profile's own grants are stored as a hidden permission set, which is why one query returns both:

```sql
SELECT Parent.Label, Parent.Profile.Name, Field, PermissionsEdit
FROM FieldPermissions
WHERE SobjectType = 'Contact'
AND PermissionsRead = true
AND ParentId IN (
  SELECT PermissionSetId
  FROM PermissionSetAssignment
  WHERE Assignee.Username = 'integration.user@example.com'
)
```

A row with a value in `Parent.Profile.Name` came from the profile. Remove those on the profile, since no change to the package will touch them. Run it in production even if the sandbox was clean, because profiles drift separately in each org. If the extra fields belong to other vendors' products, that's the client's information: clean it up without discussing it with the integrator you're working with.

## Matching People Across Systems, and What Happens When You Can't

This playbook already has a full treatment of identity matching in [Identity Keys vs. Record Keys](09-identity-vs-record-keys.md): use a durable, platform-issued identifier as the primary match key, fall back to email only for the remainder, and never fall back to name. That guidance holds unchanged when the matching happens inside a packaged integration rather than custom code you wrote yourself.

One addition worth calling out on its own, because it's easy to miss until a client asks about it directly: **don't invent a placeholder record for unmatched people.** It's tempting, every applicant needs *something* in the lookup field, and a single "Unmatched" record feels like a clean way to satisfy a required relationship. It isn't. If ten different unmatched applicants all point at the same placeholder, any report or rollup built on that record now silently represents ten unrelated people as one. Leave the lookup null instead, store the external system's own identifier and email as plain reference fields alongside it, and expose a boolean or formula field flagging "no match found" so a client can find and reconcile the exceptions themselves. A null relationship is honest about what the integration doesn't know. A placeholder record hides it behind something that looks like data.

A second matching failure is just as quiet, and it depends on each client's org rather than your code. Matching queries run with the integration user's record visibility. If a client's sharing settings keep Contacts private, the queries don't error, they simply return no rows, and every person lands in the "no match found" bucket with nothing to tell you why. There are two ways to make this predictable:

- **Grant View All Records on Contact** in the API-facing permission set. Matching then works regardless of each org's sharing settings, and field-level security still limits the integration to the handful of Contact fields it actually reads.
- **Make Contact visibility an onboarding step.** Confirm the integration user can see every Contact in each org before the first export. This keeps a broad grant out of your package, which some security reviewers prefer.

The first is self-contained. The second puts the check on the people doing onboarding, so it only works if it's written down where they'll see it.

Contacts with no Account are a smaller version of the same problem. Salesforce keeps them private whatever the sharing default says: only the owner, administrators, and users with View All Records on Contact or View All Data can see them, and sharing rules don't apply. If you chose the onboarding-step route above, count them before the first export and decide what to do about any that should match.

### Give Every Lookup Its Own No-Match Flag

A no-match flag is only useful if it tests the lookup it's named for. When a package links to people in more than one role, such as an applicant on one object and a reviewer on another, the second flag is often built by copying the first, and the copy keeps testing the applicant. It saves without an error and looks right in a list view. It just stays off for the records it was built to catch.

```text
Applicant flag:  ISBLANK(Applicant_Lookup__c)
Reviewer flag:   ISBLANK(Reviewer_Lookup__c)
```

Check it with counts instead of by eye. For each role, the number of records with an empty lookup should equal the number with the flag on:

```sql
SELECT COUNT() FROM MyApp_Review__c WHERE Reviewer_Lookup__c = null
SELECT COUNT() FROM MyApp_Review__c WHERE Reviewer_No_Match__c = true
```

### Prove a Match, Not Just an Export

Sandbox test accounts usually have made-up email addresses, and made-up people can't match anyone. An integration can create hundreds of records without error while its matching has never once been exercised. Before go-live, get a real match for each path: one person found by the durable identifier, one found by email, and one for each role that links to a person. Also ask the integrator what happens when an email is on two Contacts, because a lookup that quietly takes the first result will link someone to the wrong record. If the sandbox can't supply a real match, say it's untested and make it the first thing you check in production.

## Referencing a Parent Record by External ID, Not Internal ID

If your integration creates child records that need to point at a parent, say an application that belongs to a specific grant cycle, you have two ways to set that lookup over the API:

1. Resolve the parent's Salesforce record ID yourself first, then write it directly into the lookup field.
2. Let Salesforce resolve it for you, by nesting the parent's **External ID** field inside the relationship name.

The second option is almost always the better one, because it means your integration never has to know or store a Salesforce record ID for the parent at all. It stays addressable purely by the identifier your own system already uses.

The mechanism depends on a distinction that trips people up the first time: a custom lookup field's **API name** always ends in `__c`, permanently, there is no way to rename it to end in anything else. Alongside that stored field, Salesforce automatically derives a separate **relationship name** ending in `__r`, which exists only for use in code, SOQL traversal and this nested-create syntax, never as something you configure in Setup. The two are two views of the same field, not two different fields.

Given a lookup field `ExampleGrants_Cycle__c.Program_Lookup__c` pointing at `ExampleGrants_Program__c`, and assuming `ExampleGrants_Program__c` has an External ID field `External_Program_Id__c`, a record creation call looks like this:

```json
{
  "attributes": { "type": "ExampleGrants_Cycle__c" },
  "External_Cycle_Id__c": "9001",
  "Program_Lookup__r": {
    "External_Program_Id__c": "4821"
  }
}
```

That tells Salesforce: find the `ExampleGrants_Program__c` record where `External_Program_Id__c` equals `4821`, and point `Program_Lookup__c` at it, in the same call that creates the Cycle. No separate query, no stored Salesforce ID anywhere in the integrator's own database.

A same-named field on the child object does **not** create this relationship. If `ExampleGrants_Cycle__c` happens to also have its own field called `External_Program_Id__c` for some unrelated reason, writing a matching value into it does nothing but store a number; only the actual lookup field, referenced by its relationship name, establishes the relationship. Two fields that happen to share a name across two objects are coincidence, not connection, a mistake worth watching for specifically because the error message it produces, a generic "required field missing," doesn't hint at the actual cause.

## The Recycle Bin Will Outlast Your Delete Button

External ID fields are frequently marked **Unique**, which is exactly what makes the pattern above safe: no two parent records can silently collide on the same external identifier. It has a side effect worth knowing before it costs you an afternoon of confusion.

A standard delete in Salesforce is a soft delete. The record moves to the Recycle Bin and is fully recoverable for up to fifteen days (or until the bin is emptied). While it sits there, **unique field constraints still apply against it**. If your test cycle deletes a Program and a Cycle to reset state, then recreates them reusing the same external identifier values, the create collides with your own "deleted" records sitting in the bin, not with anything visibly present in a list view.

The symptom looks like a disappearing record: a list view correctly shows zero live rows, because the row really is gone from the live data, while a create against the same external ID either fails outright or, worse, silently resurrects and updates the old recycled record instead of making a fresh one. Either way, the fix is the same: **permanently delete, not just delete**, as part of any test cycle that reuses external identifier values. A normal delete clears the uniqueness block in fifteen days; emptying the Recycle Bin for those specific records clears it immediately.

## Two Ceilings, Not One: API Limits and Storage Limits

Salesforce orgs govern two completely independent resources, and conflating them during testing leads to the wrong fix:

| Limit | Governs | Error code | Driven by |
|---|---|---|---|
| Daily API requests | How many API calls you make in a rolling 24-hour window | `REQUEST_LIMIT_EXCEEDED` | Call count, not what each call does |
| Data storage | How many records and files the org holds in total | `STORAGE_LIMIT_EXCEEDED` | Record volume, independent of how many calls created it |

If a large-volume test run throws `STORAGE_LIMIT_EXCEEDED`, that is not evidence you're anywhere near the request limit, it's a completely separate governor, and sandboxes in particular often carry a small, fixed storage allocation that a production org of the same client will never share. Don't chase a full-volume dataset in a sandbox to "prove" the integration scales; prove the chunking logic works at a few thousand records, and treat the real ceiling as a production-only question once you know the target org's actual allocation.

Testing the request-limit side doesn't require large data volume either, and that's worth being deliberate about, since the two are easy to conflate precisely because a test that creates a lot of records *also* makes a lot of calls. Two better options, in order of preference:

1. **Mock the error response in your own test suite.** If your integration's error handling checks for a status code containing something like `LIMIT` and `EXCEEDED`, verify that logic against a fabricated `REQUEST_LIMIT_EXCEEDED` response. No Salesforce interaction required, no storage risk, and it tests the thing you actually care about: does your handling code catch it correctly.
2. **Poll the platform's limits endpoint during a real run** (`/services/data/vXX.X/limits` in Salesforce) to watch your actual call count against the ceiling in real time, without needing to force a failure at all. This is the only approach that validates real numbers against a real org, and it costs nothing destructive to try.

Driving the call count up with cheap, non-data-creating requests (simple queries, repeated calls to the limits endpoint itself) is a legitimate way to exercise the real failure path if you need to see it happen, but it's rarely necessary once you've confirmed the handling logic with a mock.

## Building the Package

With the permission sets cleaned up, the mechanics are a standard Salesforce DX flow:

```bash
# Authenticate to the org that has the working configuration, and to a Dev Hub
sf org login web --instance-url https://test.salesforce.com --alias SourceOrg
sf org login web --alias DevHub

# Scaffold a project
sf project generate --name MyIntegrationPackage

# Pull the configuration out of the source org
sf project retrieve start --target-org SourceOrg --metadata \
  CustomObject:ExampleGrants_Program__c \
  CustomObject:ExampleGrants_Cycle__c \
  CustomObject:ExampleGrants_Application__c \
  PermissionSet:ExampleGrants_Platform_Access \
  PermissionSet:ExampleGrants_API_Access \
  Profile:"ExampleGrants Integration User"

# Create the package, then a version
sf package create --name "MyIntegration" --package-type Unlocked --path force-app --target-dev-hub DevHub
sf package version create --package "MyIntegration" --target-dev-hub DevHub --wait 10
```

One retrieval gap is easy to miss and produces a confusing error. If any permission set references `tabSettings` for a custom object, and it almost certainly does if a human is meant to browse that object's records, those tab definitions are a **separate metadata type**, `CustomTab`, stored in its own `tabs` folder. Retrieving `CustomObject` and `PermissionSet` does not pull them along automatically. The package version create step then fails with something like:

```
no CustomTab named ExampleGrants_Application__c found
```

That error does not mean the tab needs to be created, it almost certainly already exists in the source org, which is exactly what let a human browse that object there in the first place. It means the local project is missing the component the permission set is referencing. The fix is to retrieve it explicitly:

```bash
sf project retrieve start --target-org SourceOrg --metadata \
  CustomTab:ExampleGrants_Program__c \
  CustomTab:ExampleGrants_Cycle__c \
  CustomTab:ExampleGrants_Application__c
```

Confirm what actually exists before assuming anything is missing: Setup, Quick Find "Tabs", the Custom Tabs section lists every tab in the org. If an object genuinely has no tab there, that's the one case where you'd need to create one before it can be retrieved or packaged, rather than simply widening the retrieve command.

## Depending on a Package You Don't Own

A real integration frequently needs a field or object that belongs to the host platform's own managed package rather than anything the integrator built, most commonly an identifier field used for the SSO-based matching described earlier. Deleting that reference is the wrong move here, unlike the unused-grant case earlier in this doc: the field is load-bearing, and stripping it to clear a build error would make the package install cleanly while silently breaking the matching logic the moment it runs somewhere that doesn't already have broader access configured some other way.

The correct fix is declaring the other package as an explicit **dependency**, so the build environment has it available and the reference resolves instead of failing. This requires the exact **Subscriber Package Version ID** (an `04t...` value) of the package you depend on; there's no way to declare this kind of cross-publisher dependency by namespace and a version label alone, the platform needs the specific ID.

You don't need the package's owner to hand you that ID. If you already have API access to any org that has the dependency installed, which you will, since that's the org your integration already targets, you can query it yourself. Two things trip this up on the first try. `InstalledSubscriberPackage` lives only in the Tooling API, not the standard API the CLI queries by default, so the query needs the tooling flag or it comes back as an unsupported sObject. And `SubscriberPackage.NamespacePrefix` is selectable but not filterable, a property of the field itself, not a syntax issue, so it can appear in the field list but not in a `WHERE` clause. The simplest path around both is to pull back every installed package and read the right one off the list, there are usually only a handful in any org:

```bash
sf data query --use-tooling-api --target-org SourceOrg --query \
  "SELECT SubscriberPackageVersionId, SubscriberPackage.Name, SubscriberPackage.NamespacePrefix \
   FROM InstalledSubscriberPackage"
```

Find the row where `NamespacePrefix` matches the package you depend on, and take its `SubscriberPackageVersionId`.

With that ID, add it to `sfdx-project.json` as a named alias, then reference the alias from your package directory's dependency list:

```json
{
  "packageDirectories": [
    {
      "path": "force-app",
      "default": true,
      "package": "MyIntegration",
      "versionName": "ver 0.1",
      "versionNumber": "0.1.0.NEXT",
      "dependencies": [
        { "package": "HostPlatformPackage" }
      ]
    }
  ],
  "packageAliases": {
    "MyIntegration": "0Ho000000000000AAA",
    "HostPlatformPackage": "04t000000000000AAA"
  }
}
```

Pin this to whatever minimum version actually carries the field you depend on, not to the exact build installed in the one org you tested against. Salesforce's own install-time check enforces "the target org must be at this version or newer," so a reasonable floor covers every client that's current or ahead, and a client genuinely behind that floor gets a clear, correct failure telling them to update the other package first, rather than a confusing error from your integration's own code.

Declaring the dependency has a consequence worth stating plainly to everyone involved: the package now installs only into orgs that already have the host package. That's correct if every client runs on the host platform. If the integrator also serves Salesforce orgs without it, split the work into two packages. A base package carries the integrator's own objects and permissions and installs anywhere. A small extension package depends on both the base and the host package and adds only the host-specific pieces, such as read access to the host's identity field. Unlocked packages can depend on each other, so each client installs exactly the layers that apply to them.

The same split shows up at the field level on the host's own objects. Fields that carry the host package's namespace prefix (say `hostcrm__`), like `hostcrm__Member__c.hostcrm__Status__c`, ship with that package and can be referenced once the dependency is declared. Fields with no prefix on the same object, like `hostcrm__Member__c.Years_Active__c`, were created in one client's org and won't exist anywhere else, so a package that references them fails to build. If an integration genuinely needs one, keep it in a small org-local permission set assigned alongside the package's own, never in the package.

## Releasing a Version Production Can Install

`sf package version create` makes a **beta** version. Betas install in scratch orgs and sandboxes only, so a version that passed every sandbox test still can't go into a client's production org until it's promoted to **released**. A promote can't be undone, so everything below is cheaper to settle before it than after.

1. **Build the release candidate with code coverage calculated.** Promotion requires a version that passed the code coverage check, and that check only runs when `--code-coverage` is on the create command. A version built without it can't be promoted however well it tested, and the only fix is another build. This applies to a package with no Apex at all: there's nothing to measure, but the flag still has to be there. Iterate on faster builds without it, then build once with it when you have a candidate.

   ```bash
   sf package version create --package "MyIntegration" --installation-key "<key>" \
     --code-coverage --target-dev-hub DevHub --wait 20
   ```

   To check before promoting, `sf package version report --package 04t... --target-dev-hub DevHub` prints a **Code Coverage Met** line. That's the one that decides the promote. With no Apex in the package, the **Code Coverage** percentage above it may read `N/A`, which is expected.

2. **Confirm which installation key is on the version you're releasing.** `--installation-key` is set per version at build time, so two builds of the same package can carry different keys, and whoever installs in production will type the key they were handed. A log shared with a plausible-looking stand-in, such as `"YourSecretKey"`, leaves the reader unable to tell a placeholder from a real and weak key. Redact with something unmistakable like `<REDACTED>` and say that you did. If the key on the build is wrong, change it before you promote:

   ```bash
   sf package version update --package 04t... --installation-key "<key>" --target-dev-hub DevHub
   ```

   The key itself travels over your secure credential-exchange channel, never in the email that carries the log.

3. **"Promote operation denied" comes from the CLI, not from Salesforce.** Because a release is permanent, `sf package version promote` asks `Release package (y/n)?` and defaults to No, which is what the capital N in `(y/N)` means. Press Enter, or answer anything but `y`, and the CLI stops with `Error (Promote-denyError): Promote operation denied` before anything reaches the Dev Hub. Nothing is wrong with the version. Run it again and answer `y`, or skip the prompt, which is what any script or pipeline should do:

   ```bash
   sf package version promote --package 04t... --target-dev-hub DevHub --no-prompt
   ```

   Success reads `Successfully promoted the package version, ID: 04t..., to released.` Running with `--json` also skips the prompt.

4. **Rehearse the released version in a sandbox before production.** The version you promote is a new build, not the beta you tested or the source you deployed while iterating. Install it in the sandbox first. Its `04t` ID doesn't change when it's promoted, so the install link from the build log still works; that link points at `login.salesforce.com`, the production login, so swap in `test.salesforce.com` for a sandbox. If the sandbox already holds the same components from earlier deploys, read what the install reports about them, since a production org that had any of the integration set up by hand will face the same situation.

5. **Don't let a source deploy stand in for an install.** While fixing something, it's natural to push the change straight to the sandbox with `sf project deploy start`. That proves the fix. It doesn't test the package, because the org still lists the previous version as installed, and the parts only an install exercises (the key, the dependency check, the upgrade over an existing version) haven't run. Check what's really there, then install the released version on top:

   ```bash
   sf package installed list --target-org MySandbox
   ```

6. **Read "Unchanged" in a deploy log as "already the same," not "failed."** The deploy compares each component with what the org holds at that moment. If an earlier deploy the same day already applied the fix, the next log marks it Unchanged. Confirm by checking the component itself in Setup.

7. **Take the version number from the project file, not from the message about it.** `versionNumber` and `packageAliases` in `sfdx-project.json` are what the build used. Emails and guides are typed by hand and drift by a digit. The same goes for the dependency's minimum version: compare the guide's stated requirement with the pinned `04t` ID, so nobody asks a client to upgrade something they don't need to.

## Taking a Client Org Live

Production is a separate org with its own app, its own credentials and its own integration user, and nothing configured in the sandbox carries over. The cheapest go-live is one where all of that was set up long before anyone flips the switch.

1. **Configure production's authentication when you finish the sandbox's, not on go-live day.** Same flow, same run-as pattern, with production's own API-only integration user as the run-as user. Go-live then becomes a credential swap instead of a configuration change made under time pressure.
2. **Treat every environment's credentials as separate.** Each org has its own My Domain address, client ID, secret and run-as user, and sandbox values never work in production. Have the integrator store test and live values separately, and deliver production's over your secure credential-exchange channel like any other secret.
3. **Go live in a fixed order.**
   1. Install the released version that was rehearsed in the sandbox, the exact `04t` ID, choosing Install for Admins Only so access comes only from the permission set you assign next.
   2. Confirm production's integration user has its permission set license and the API-facing permission set assigned.
   3. Have the integrator enter the live credentials and request a token.
   4. Run one read query and one small real export, check the records, and only then turn the integration on for the client.
   5. Publish the link or button people will use last. Everything before it can be corrected quietly.
4. **Don't carry sandbox scaffolding into production.** If the sandbox kept an older hand-built permission set around while testing, or anyone used an admin to get unblocked, none of that gets recreated in production. Production starts on the packaged permission set alone, so it matches what you tested in isolation.
5. **Rotate secrets per environment.** A sandbox secret that was exposed during testing gets rotated in the sandbox. Production's secret is new and stays out of email, screenshots and tickets from day one.

### Who Installs, and Who Can See It Afterward

The integration user can't install the package. It's API-only and has no way into Setup, so a System Administrator does the install and the integrator gets a report of what happened. Plan for that in the guide, or the integrator will write install steps for a user who can't follow them.

At the install screen, choose **Install for Admins Only**. Installing for all users opens the new objects to every cloned profile in the org, and in an established org some of those profiles belong to other vendors' integrations. From the command line, `sf package install` already defaults to admins only. Then prove it:

```sql
SELECT Parent.Label, Parent.Profile.Name, SobjectType, PermissionsEdit
FROM ObjectPermissions
WHERE SobjectType = 'MyApp_Application__c'
AND PermissionsRead = true
```

An unlocked package never installs a profile of its own. Any profile settings in the project are applied to profiles that already exist in the client's org, which is one more reason to put all access in the two permission sets.

From the query, expect your two permission sets, System Administrator, and anything that holds View All Data. That last group matters: another vendor's integration that runs as an administrator can read your objects no matter how you install. The package can't prevent it, so tell the client if you find one.

### The First Production Export

1. **Swap permission sets in one sitting.** Assign the packaged set, remove whatever the user had before, and keep the old one unassigned until the first export has been checked. Delete it after that, not before.
2. **Have the integrator run their connection test and compare counts.** If the integration sees far fewer Contacts than an administrator does, it's connected but not able to see everyone.
3. **Ask anyone else who can start an export to wait.** Client administrators often have the button too.
4. **Use one real person and check the result by hand:** the record arrived, it's linked to the right Contact, and the flags say what they should.

## What This Buys You

None of the fixes above are expensive individually. What they add up to is the difference between an integration that one engineer can reason about in one org, and one that installs, predictably, into the next client's org without a repeat of the original conversation. The permission-set split means a client's security review has a clean, minimal artifact to look at instead of a grant list built up over months of "just in case." The external ID pattern means onboarding a new client never involves hand-mapping internal record IDs. The dependency declaration means the package tells you, at build time, exactly what the target org needs before it, instead of failing at runtime in a way that looks like your own bug.

The first client is always the expensive one. The point of packaging it is to make sure the second one isn't.

## Pre-Ship Checklist

- Every field and object permission in the package is something the integration's code actually reads or writes; anything defensive or "just in case" has been removed
- Grants were derived from the integrator's inventory of queries and writes; a create-only integration has object Read and Create, plus field-level Edit only on the fields it sets
- The API-facing permission set and the admin-facing permission set are separate, and each has been tested in isolation, not as a stacked test user
- Testing ran as the API-only integration user your clients will provision, connected through Client Credentials, not as a test user that could sign in through a browser
- Neither permission set has a License value (one that was ever deployed with a license was deleted and recreated, not edited); standard-object read and API Enabled live in the permission set, not the profile; the integration user holds the Salesforce API Integration permission set license; and a deploy, retrieve, and diff of both permission sets comes back with nothing removed
- No unmatched external record is ever linked to a shared placeholder; the lookup is left null with a visible flag field instead
- The integration user can see every record it matches against in each client org, either through View All Records in the permission set or through a verified onboarding step
- Parent-child relationships are created through the relationship name and the parent's External ID, not a stored Salesforce record ID
- Test cycles that reuse External ID values permanently purge the Recycle Bin, not just delete
- `STORAGE_LIMIT_EXCEEDED` and `REQUEST_LIMIT_EXCEEDED` are never treated as the same problem
- `CustomTab` metadata is retrieved explicitly for every object a human needs to browse
- Any dependency on another package's field is declared in `sfdx-project.json` against a Subscriber Package Version ID, pinned to a sensible minimum, never deleted to make a build pass
- Everyone involved knows the package now installs only where that dependency exists, and the package references no field that lacks the host's namespace prefix
- The production version was built with `--code-coverage` and shows Code Coverage Met, carries the installation key the installer was given, was promoted to released, and was installed in a sandbox before production
- `sf package installed list` shows that released version in the sandbox; a source deploy of the same change doesn't count
- Every field the integration user can read is accounted for, including the ones that come from its profile
- Each lookup to a person has its own no-match flag, and for each role the count of empty lookups equals the count of flags
- Matching has been proven with at least one real person per path and per role, or is written down as untested
- An object-permission query after the production install shows only the packaged permission sets, administrators, and View All Data
- Production's app already has Client Credentials and its run-as user configured, its credentials were delivered securely and stored separately from the sandbox's, and go-live follows the fixed order: install the tested version, assign the API permission set, test the connection, then one small real export, and the public link last

Pairs with [Identity Keys vs. Record Keys](09-identity-vs-record-keys.md) and the [Third-Party Integrator Security Playbook](03-integrator-security-playbook.md). For the full sequence with a vendor, from first message to launch, see [Turning One Vendor Integration into a Repeatable Partnership](34-repeatable-vendor-partnership.md).
