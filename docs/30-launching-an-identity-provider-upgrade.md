# Launching an Identity Provider Upgrade Across an Integrator Fleet

*How to take a new version of your single sign-on service live when dozens of outside apps sign users in through it: who hears what on launch day, how to close old loops the release opens, how to keep unrelated issues out of the release story, and how to localize the first failure report in minutes instead of days.*

## Why Launch Day Needs a Plan of Its Own

An identity provider upgrade is rarely a breaking change on the day it ships. More often it adds something (a new, more secure flow, support for mobile apps) while the old flow keeps working. That makes it tempting to treat launch day as a non-event: ship it, post a release note, move on.

That is where the risk sits. Every relying party (each outside app that signs users in through you) reads the upgrade through its own situation. One hears "upgrade" and assumes it has to rebuild. One reads "the old flow will eventually be phased out" and assumes there is a date nobody told them. One has a sign-in problem that started weeks earlier and will now blame the release. And the first real failure report after launch arrives with no context at all.

A launch plan answers four things before anything ships:

1. Which relying parties are affected, and how, so each one hears a message that fits.
2. What the release now makes possible that you previously had to say no to.
3. Which open issues predate the release, so they are not attributed to it.
4. How you will localize the first post-launch failure, and who owns that call.

Getting this wrong costs more than a confused email. A release blamed for a failure it did not cause can get rolled back, which pulls the improvement from everyone. A vague "eventually" message can trigger rebuild work nobody needed. And a slow first response to a real failure turns one integrator's problem into a client escalation.

## Step 1: Classify Every Relying Party Before Go-Live

Start from your integration inventory (see [Security Dependency Inventory](../templates/security-dependency-inventory.md)) and put every relying party into one of these groups. A relying party can sit in more than one.

| Group | What it means | What they need to hear |
|---|---|---|
| Unaffected, on the current recommended flow | Already on the flow you want everyone on | It went live, nothing changes, nothing to do |
| Unaffected, on a flow that will eventually retire | Still working, but on the flow you plan to phase out | Nothing to do now, no date yet, build anything new on the recommended flow |
| Previously asked for something this release enables | You told them no before because the capability did not exist | Direct follow-up: the answer has changed |
| One application shared across several clients | A single app registration serves more than one of your clients | Any change applies to all of those clients at once, so it is one conversation, not one per client |
| Open issue already in flight | Has a sign-in problem that started before the release | The release note, plus a clear statement that the open issue is separate |

The shared-application group is the one most often missed. If a vendor's single registration serves several clients, a configuration change made in one client's thread silently changes it for the others. Flag those rows before launch so nobody makes that change in passing.

## Step 2: Write the Launch Message to Answer Three Questions First

Every relying party reads a launch message looking for three answers: does this affect me, do I have to do anything, and is there a date. Put all three in the first two sentences. Everything else is supporting detail.

For relying parties on a flow you intend to retire eventually, say so honestly and without a date you do not have. The industry direction is well documented: the OAuth 2.0 Security Best Current Practice ([RFC 9700](https://www.rfc-editor.org/info/rfc9700/)) says clients should not use the implicit grant and should use the authorization code response type instead. You can point to that direction without inventing a deadline.

> Subject: [Identity Provider] [version] is live
>
> Hi [Name],
>
> [Identity Provider] [version] went live today. Your integration across [list of clients] is unaffected, and there is nothing you need to do right now.
>
> One thing worth knowing for your own planning: the [current flow] sign-in will eventually be phased out, in line with where the rest of the industry has already moved. We do not have a timeline yet, and your current integration keeps working exactly as it does today. When we do set a date, you will get plenty of advance notice, not a surprise cutoff.
>
> The forward-looking replacement is the authorization code flow with PKCE, which we now support. If you are planning new development, or want to get ahead of the eventual move, build it against PKCE.
>
> Full technical detail is in our developer documentation: [link]. Please check there first. If anything is still unclear after that, reply here and we will help.
>
> [Signature]

Three choices in that message do the heavy lifting:

- **"Nothing you need to do right now"** comes before any mention of retirement, so nobody starts rebuilding on reflex.
- **"No timeline yet" plus "advance notice, not a surprise cutoff"** answers the date question honestly. A guessed date hardens into a commitment the moment it is in writing.
- **Documentation first, reply second** sets the support boundary on launch day instead of after the tenth one-off question.

Send this before or with the client-facing announcement, never after. If clients hear first, client-facing staff get technical questions they cannot answer yet.

## Step 3: Close the Loops the Release Opens

Most teams keep a record of what they said no to. Few go back when the answer changes. A release is the moment to do it.

If a vendor asked months ago whether you supported sign-in from a native mobile app and you had to decline, and the release now supports it, tell them directly. Authorization code with PKCE is the documented pattern for native apps: [RFC 8252](https://www.rfc-editor.org/rfc/rfc8252.txt) requires public native app clients to implement PKCE with the authorization code grant, and to use an external user agent such as the system browser rather than an embedded web view.

> Subject: [Identity Provider] [version]: [capability] is now supported
>
> Hi [Name],
>
> Quick note following up on something you asked about [when]. [Identity Provider] went live this week on a new version. Nothing changes for your existing integration, and there is nothing required on your end.
>
> The reason I am writing is your question about [their original ask]. At the time, we could not support it, and I had to tell you no. That is no longer true. [One sentence on what the release now supports.]
>
> [If their application is shared across clients:] One note, since your application is shared across [clients] rather than set up per client. Any change here would apply to all of them at once, so if this is something you want to build, let's talk it through together rather than have it come up separately in each client's channel.
>
> No rush on this. I just wanted you to hear it directly, since you were the one who asked.
>
> [Signature]

This message carries no ask, and that is the point. It builds the relationship, it shows the vendor their earlier question was heard, and it costs one email.

## Step 4: Keep Pre-Existing Issues Out of the Release Story

The week of a release, every sign-in complaint will be attributed to it. Some will be right. Many will not. Sort them before you respond.

1. **Establish when the problem started.** Ask for the first occurrence, not the most recent one. If it began before the release, say so plainly in your reply: "This predates the upgrade and is not related to it."
2. **Look for a working comparison.** The same vendor serving another client successfully during the same period, or the same client signing in through a different route without trouble, points away from the identity provider.
3. **Ask for direct evidence.** A screen recording or the exact URL that failed often shows the failure is specific to one route on the relying party's side, not a general sign-in failure.
4. **Keep it in its own thread or section.** If you raise a pre-existing issue in the same message as the launch note, open with the launch note, then say "Separately," so the reader does not connect the two.

Why it matters: if a pre-existing problem gets pinned on the release, the pressure goes toward rolling the release back. That removes the improvement for every relying party and leaves the real cause untouched.

## Step 5: Localize the First Post-Launch Failure

When a real failure report arrives after launch, the first question is not "what broke" but "where in the flow does it stop." An OpenID Connect sign-in has distinct stages, and your own logs usually tell you which ones completed.

| Stage | Who owns it | What your logs can show |
|---|---|---|
| 1. Authorization request reaches you | Identity provider | Request received, client recognized, redirect URI accepted |
| 2. User authenticates, code is issued | Identity provider | Code issued to the client |
| 3. Code is exchanged for tokens | Both, at your token endpoint | Token request succeeded or failed, and why |
| 4. Relying party validates the ID token | Relying party | Nothing. This happens in their app |
| 5. Relying party creates its own session | Relying party | Nothing. This happens in their app |

If your logs show stages 1 to 3 completing for the affected client and users still do not end up signed in, the failure is in stage 4 or 5, inside the relying party's app. That does not mean the release is irrelevant. It means the question you ask them has to be specific.

Stage 4 is where an upgrade most often bites. Under the [OpenID Connect Core](https://openid.net/specs/openid-connect-core-1_0.html) ID token validation rules, the client validates the token's signature (for a token received directly from the token endpoint, the spec allows TLS server validation in place of checking the signature), checks that `iss` exactly matches the issuer, checks that `aud` contains its own client ID, checks `exp`, and checks `nonce` if it sent one. Any of those can fail after an upgrade if something about the issuer, keys, or token contents changed. The signing keys are the usual suspect. [OpenID Connect Discovery](https://openid.net/specs/openid-connect-discovery-1_0.html) makes `jwks_uri` a required field in the provider's discovery document, so a well-built relying party reads your current keys from there. One that saved your public key into its configuration at setup will not see a key that changed. Confirm with your identity provider's own documentation whether the upgrade changed signing keys or their `kid` values, and if it did, whether old keys remain published for an overlap period.

So the two questions to send are:

1. **How does your app retrieve our signing keys?** From the `jwks_uri` in our discovery document, directly from our key set URL, or from a key saved statically in your configuration? If static, which `kid` are you using?
2. **What exact error does your app log when a user returns to your callback URL?** The precise message and a timestamp in UTC, so we can line it up against our logs.

Bring a measure, not an anecdote. "Some users can't sign in" invites a guess. A completion rate for the affected client over a defined window, compared with the same client before launch and with other clients after launch, tells everyone how big the problem is and whether it is isolated. The same isolation logic applies here as in [Runbook: Authentication Failures Isolated to One Org](17-runbook-auth-failures-one-org.md): one relying party failing while others on the same flow succeed points to that relying party's configuration, not a platform-wide change.

Offer a call in the same message. A failure that is stopping real users from signing in is worth fifteen minutes of shared screen.

## Step 6: Use the Moment to Confirm the Matching Key

You are already writing to every relying party. Add one question for any whose record-matching approach you have not confirmed: when you match a signed-in user to a record, do you use the identity provider's subject identifier (the `sub` claim) or the user's email?

The answer matters. OpenID Connect Core defines `sub` as a locally unique and never reassigned identifier within the issuer, and states that a relying party must not rely on the `email` claim being unique. Users change email addresses, and when they do, an email-based match breaks without an error. See [Identity Keys vs. Record Keys](09-identity-vs-record-keys.md) for the full reasoning.

## Who Owns What

| Decision or action | Owner | Consulted | Informed |
|---|---|---|---|
| Relying party classification | Integration or implementation lead | Identity provider engineering | Client-facing staff |
| Launch message to relying parties | Integration or implementation lead | Product owner for the identity provider | Client-facing staff |
| Client-facing announcement | Client-facing staff, from a shared template | Integration lead | Leadership |
| Loop-closing follow-ups | Whoever gave the original answer | Integration lead | Client owner for that vendor |
| Post-launch failure triage | Integration lead | Identity provider engineering, the relying party | Client-facing staff for the affected client |
| Rollback decision | Product owner for the identity provider | Integration lead, engineering | Leadership, all relying parties if it happens |
| Retirement date for the old flow | Product owner, with leadership | Integration lead | All relying parties, with advance notice |

The rollback and retirement rows are deliberately not the integration lead's to set. The integration lead brings the evidence. The product owner decides.

## Reporting Upward

Leadership needs one paragraph on launch day and one at the end of the first week. Lead with impact, then the one open item and its owner:

> [Identity Provider] [version] went live on [date]. All [number] relying parties were notified; none required action. [Number] vendors who previously asked for [capability] were told it is now available. One relying party is seeing incomplete sign-ins for [client]; our side of the flow completes, and we are waiting on the vendor's error detail to confirm the cause in their app. Owner: [name]. No retirement date has been set for the old flow.

## Common Failure Modes

- **Leading with the retirement.** Relying parties start rebuilding work they did not need to do yet, and some escalate to their clients.
- **Putting a guessed date in writing.** It becomes the date, whether or not anyone approved it.
- **Answering the same documentation question one vendor at a time.** Point to the documentation in the launch message and on the first repeat question.
- **Changing a shared application in one client's thread.** Every other client on that registration changes with it.
- **Letting the release absorb every complaint.** Pre-existing issues get misattributed, and the pressure goes toward a rollback that fixes nothing.
- **Asking "is it working now?" instead of "where does it stop?"** Without the stage and the exact error, both sides guess.
- **Treating the launch as finished at go-live.** The first week is the launch. Plan who watches it.

## Pairs With

- [Retiring the OAuth Implicit Flow](12-retiring-oauth-implicit-flow.md), for when a retirement date is actually set.
- [Debugging Authorization Code + PKCE Flows](15-debugging-oauth-pkce-flows.md), for relying parties building on the new flow.
- [Cryptographic Agility and Security Readiness](29-cryptographic-agility-and-security-readiness.md), for signing key rotation and relying party key caching.
- [Scoped Working Session Agenda](../templates/scoped-working-session-agenda.md), when a failure needs a call.
