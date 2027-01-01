# Cryptographic Agility and Security Readiness: When the Thing That Was Supposed to Be Permanent Isn't

*A certificate, a signing key, a TLS version, and a hashing algorithm are all dependencies, the same as a vendor's API. This page is about inventorying them, understanding what breaks when each one reaches end of life, and building the habit of replacing them before something else forces the question.*

## Why This Page Exists

Most of this playbook deals with a specific flow or a specific migration as it's happening: retiring the implicit flow ([doc 12](12-retiring-oauth-implicit-flow.md)), debugging a PKCE handshake that's already failing ([doc 15](15-debugging-oauth-pkce-flows.md)), moving a server-to-server integration off refresh tokens ([doc 23](23-refresh-token-to-client-credentials-cutover.md)), reading a platform's security roadmap and figuring out what it costs you ([doc 20](20-triaging-platform-security-roadmap.md)). Those pages assume you already know which dependency is changing and why. Something told you: a deprecation notice, a failed login, a platform announcement.

This page is about the layer underneath all of that. Every one of those flows rests on a smaller set of cryptographic primitives that don't announce themselves the same way: the TLS version two systems negotiate, the certificate authority a chain of trust runs through, the algorithm a token is signed with, the hashing function an API signature depends on. These are quieter dependencies. They can work correctly for years and then stop being supported, trusted, or considered strong enough, on a timeline set by a standards body, a browser vendor, or a security team you've never talked to. [NIST's crypto agility guidance](https://csrc.nist.gov/pubs/cswp/39/upd1/considerations-for-achieving-crypto-agility/final) defines the goal plainly: the capability to replace a cryptographic algorithm or implementation without tearing out the systems built on top of it.

The [third-party integrator security playbook](03-integrator-security-playbook.md) already covers how you provision and scope an integration. [Explaining OAuth flows in plain English](26-oauth-flows-plain-english.md) already covers what the sign-in itself looks like to a person. Neither one answers "what do I own, and what happens when it changes." That's this page: a fictional system to make the dependencies concrete, the concepts that matter, a library of specific failure modes, a reusable inventory (as a [separate template](../templates/security-dependency-inventory.md)), and a seven-phase framework for retiring a dependency on your own schedule instead of an outage's.

## A Fictional System, to Make This Concrete

None of the organizations, vendors, or incidents below are real. The shape of the problem is.

A mid-sized company runs six connected systems:

- **The CRM.** The system of record for customers, contracts, and account records. Everything downstream depends on it being authoritative.
- **The identity provider (IdP).** Issues the tokens every other system trusts. Customers, staff, and service accounts all authenticate here first.
- **Integration middleware.** Sits between the CRM and everything external: transforms records, batches API calls, holds the service credentials nothing else should see.
- **The finance and billing platform.** Processes invoices and payments. Reached only through the middleware, never given direct CRM credentials.
- **The customer-facing portal.** Where customers log in to update their own information. A relying party to the identity provider, not an identity provider itself.
- **An external reporting service.** A vendor that receives a nightly extract for compliance and leadership reporting. Outside the organization's own trust boundary entirely.

Picture those six as three concentric zones: the **public zone** (the portal, reached by anyone with a customer login), the **core zone** (the CRM, the IdP, and the middleware, where most trust decisions actually get made), and the **external zone** (the finance platform and the reporting vendor, each trusted for a narrow, specific purpose and nothing else). Every arrow that crosses a zone boundary is a place where a credential, a certificate, or a signature is doing the work of deciding whether to let something through.

![Fictional system architecture showing trust boundaries between the public, core, and external zones, with token issuance and verification flows between the identity provider, CRM, middleware, finance platform, and reporting vendor](assets/crypto-agility-architecture.svg)

That diagram is the map this whole page points back to. Every concept below names which arrow on it is doing the work.

## The Six-Question Framework

Each concept gets the same six questions: what it is, why it exists, where it shows up in the fictional system above, how it fails, how you prepare for that failure before it happens, and how you verify you're actually ready. If you only have time for one column per concept, make it the last one. A plan you haven't verified is a guess with good intentions.

### TLS and Certificates

**What it is.** Transport Layer Security encrypts the connection between two systems and, through the certificate each side presents, lets one confirm the other is who it claims to be. A certificate is issued by a Certificate Authority (CA) and carries an expiration date.

**Why it exists.** Without it, anything sent between the portal and the IdP, or the middleware and the finance platform, could be read or altered in transit by anyone positioned between them.

**Where it shows up.** Every arrow in the diagram above is a TLS connection. The portal-to-IdP arrow and the middleware-to-reporting-vendor arrow cross a trust-zone boundary, which makes their certificates worth watching more closely than an internal, same-zone call.

**How it fails.** A certificate expires and nobody renewed it, and every call across that connection starts failing with a trust error, not a login error. A CA gets distrusted by browsers or operating systems (it has happened to major public CAs), and its certificates stop being trusted on a date someone else picked. Sometimes that is immediate. More often it is an announced cutoff: when [Chrome distrusted Entrust in 2024](https://security.googleblog.com/2024/06/sustaining-digital-certificate-security.html), certificates issued after November 11, 2024 stopped being trusted, while older ones ran until they expired. An older TLS version (1.0 or 1.1) gets disabled on one side for security reasons, and a client that never upgraded can no longer connect at all.

**The everyday version.** A passport works fine for years and then, on the day it expires, stops working entirely, with no partial-credit period. Nobody is surprised a passport expires. The surprise is always the one nobody was tracking.

**How you prepare.** Put every certificate's expiration date in the [dependency inventory](../templates/security-dependency-inventory.md), not in one engineer's calendar. Know which CA issued each certificate and whether renewal is automated (ACME/Let's Encrypt-style) or done by hand. Plan for automation: the [CA/Browser Forum](https://cabforum.org/2025/04/11/ballot-sc081v3-introduce-schedule-of-reducing-validity-and-data-reuse-periods/) capped public TLS certificates at 200 days starting March 15, 2026, dropping to 100 days in March 2027 and 47 days in March 2029, so a renewal done by hand becomes a routine chore. Set alerts as a share of each certificate's lifetime rather than a fixed number of days, and send them to three different people, not one.

**How you verify.** Pick a certificate at random from the inventory and confirm the expiration date in the inventory matches what the live endpoint actually presents (`openssl s_client` or your platform's equivalent). An inventory that drifts from reality is worse than no inventory, because it creates false confidence.

### Authentication vs. Authorization

**What it is.** Authentication answers "who are you." Authorization answers "what are you allowed to do." A system can get the first right and the second badly wrong.

**Why it exists.** Confirming identity and deciding access are different decisions with different failure costs, and collapsing them into one step is how an integration user ends up with far more access than its actual job requires. That's the exact problem the [integrator security playbook](03-integrator-security-playbook.md) is built to prevent at intake.

**Where it shows up.** The IdP in the diagram handles authentication for every zone. Authorization is enforced separately at each system the authenticated identity then touches. The CRM decides what the middleware's service account can read or write, independent of the fact that the IdP already confirmed the service account is who it says it is.

**How it fails.** A service account authenticates successfully and is then granted broad, unreviewed access because "it's already authenticated, so it must be trusted," which answers the wrong question. Authentication succeeding says nothing about what should be authorized.

**The everyday version.** A hotel key card. The front desk authenticates you at check-in. The card then authorizes you for exactly one floor and one room, not the whole building, and it stops working at checkout, on a schedule set in advance, not whenever someone remembers to deactivate it.

**How you prepare.** Treat every new integration's access as a scoping exercise independent of its authentication method, exactly as the [integration scope document](../templates/integration-scope-document.md) already requires field by field.

**How you verify.** Pull the actual permission set or scope grant for a service account and compare it against what the integration's documented purpose requires. Anything granted "just in case" is a finding, not a convenience.

### OAuth 2.0

**What it is.** A delegation protocol: it lets a user or a service grant an application limited access without handing over a password. [RFC 9700](https://www.rfc-editor.org/rfc/rfc9700.html), the current OAuth 2.0 Security Best Current Practice, is the baseline worth knowing even if you never read it end to end. It formalized the move away from the implicit flow and made PKCE the default expectation, both already covered in this playbook.

**Why it exists.** Before delegated authorization was standard, "integrate with our system" too often meant "store our users' passwords in your database," which is a liability for everyone involved.

**Where it shows up.** Every arrow into the IdP box in the diagram is an OAuth exchange of some kind: the portal using Authorization Code with PKCE for a human customer, the middleware using Client Credentials for its own service-to-service calls to the finance platform.

**How it fails.** Covered in depth already: [doc 12](12-retiring-oauth-implicit-flow.md) on retiring the implicit flow, [doc 15](15-debugging-oauth-pkce-flows.md) on the specific errors a PKCE flow throws, [doc 23](23-refresh-token-to-client-credentials-cutover.md) on cutting a server-to-server integration over to Client Credentials. This page won't repeat those; it exists to make sure the dependency itself (which flow each integration uses, and what its tokens are signed with) is written down somewhere before the next deprecation notice arrives.

**How you prepare.** The dependency inventory records which OAuth flow each integration uses. That single field is what makes a platform's "we're deprecating X" announcement answerable in minutes instead of days of grepping through code.

**How you verify.** For each integration in the inventory, confirm the flow recorded matches the flow actually configured, not the flow that was originally intended at build time. The two drift apart more often than you'd expect.

### OpenID Connect (OIDC)

**What it is.** An identity layer built on top of OAuth 2.0. OAuth alone grants access to a resource; OIDC adds a standardized, verifiable statement of who the user is (the ID token), defined by the [OpenID Connect Core specification](https://openid.net/specs/openid-connect-core-1_0.html).

**Why it exists.** OAuth was designed for delegated access, not identity, and systems that bent it into an identity protocol anyway produced inconsistent, insecure patterns. OIDC standardizes "here is a signed statement about who this person is" as its own first-class thing.

**Where it shows up.** The customer-facing portal in the diagram is a relying party: it trusts the IdP's ID token to know which customer is logged in, separately from whatever OAuth access token it also holds for calling the CRM's API on that customer's behalf.

**How it fails.** A relying party accepts an ID token without verifying its signature against the IdP's current published keys (its JWKS endpoint), which means anyone who can forge a plausible-looking token gets treated as an authenticated user. This is a verification failure, not a transport failure. TLS can be perfect and this can still be broken.

**The everyday version.** The ID token is the passport; the OAuth access token is the boarding pass. One says who you are. The other says which flight you're allowed on. An airline that only checks the boarding pass and never the passport has a problem, even if every boarding pass it issues is legitimate.

**How you prepare.** Confirm every relying party actually validates ID token signatures against the IdP's live JWKS endpoint, not a hardcoded or cached key fetched once at setup and never refreshed.

**How you verify.** Rotate a test key at the IdP (in a sandbox) and confirm a relying party that caches keys recovers on its own rather than silently failing or silently skipping verification. This is also the exact failure scenario in the second diagram below.

### Digital Signatures

**What it is.** A cryptographic proof that a specific party created or approved a specific piece of data, and that the data hasn't changed since. Different from encryption: encryption hides content; a signature proves origin and integrity, and is commonly checked without ever decrypting anything.

**Why it exists.** Without it, a token, a webhook payload, or a signed export file is just an assertion. Anyone could have produced it, and anyone could have altered it in transit.

**Where it shows up.** Every token the IdP issues is signed. The nightly extract to the external reporting vendor is a natural candidate for a signed export, specifically because that connection crosses into a trust zone the organization doesn't control once the file leaves the middleware.

**How it fails.** The signing algorithm itself gets deprecated (the industry's move away from SHA-1 is the standard example) and a verifier that still only accepts the old algorithm starts rejecting signatures that are, in every other respect, legitimate. Separately, a verifier implemented carelessly accepts a token with `"alg": "none"` or fails to pin the expected algorithm at all, which is a verification-logic failure, not an algorithm-strength failure, and arguably the more common real-world one.

**The everyday version.** A wax seal on a letter. It proves the sender and that the letter wasn't opened en route. It says nothing about whether the sender is being honest about what's inside.

**How you prepare.** Record the signing algorithm for every token issuer and every signed export in the dependency inventory, and name an owner who would know whether a given verifier pins the expected algorithm or accepts whatever the token claims to use.

**How you verify.** Ask whoever owns each verifier directly: "if I sent you a token signed with a different, weaker algorithm than you expect, would you reject it?" If nobody can answer that with confidence, that's the finding. Document it and schedule the check.

### Cryptographic Agility

**What it is.** The property that lets you swap an algorithm, a key length, or a cryptographic library without rebuilding the systems around it. NIST's working definition: "the capabilities needed to replace and adapt cryptographic algorithms in protocols, applications, software, hardware, firmware, and infrastructures while preserving security and ongoing operations."

**Why it exists.** Every algorithm in use today has a shelf life, even the ones that feel permanent. SHA-1 felt permanent once. A system that hardcodes an algorithm by name throughout its codebase, instead of referencing it through a configurable layer, turns a routine upgrade into a rewrite.

**Where it shows up.** It's not one arrow on the diagram; it's a property of how every system in the diagram is built. The CRM, the IdP, and the middleware either were built so the signing algorithm and TLS configuration are settings, or they were built so those things are load-bearing assumptions buried in application code. You usually can't tell which, from the outside, until you need to change one.

**How it fails.** A platform or vendor announces an algorithm deprecation with a defined deadline, and the organization discovers partway through that the change isn't a configuration update. It requires a code change, a library upgrade, or in the worst case a vendor that can't make the change on the organization's timeline at all.

**The everyday version.** A building with a standard door-lock format can have any individual lock rekeyed in an afternoon without touching the door itself. A building where the lock is welded into a custom-fabricated door can't. Replacing the lock means replacing the door.

**How you prepare.** When evaluating a new integration or platform (the same intake moment [doc 16](16-partner-integration-intake.md) already governs), ask directly whether cryptographic algorithms are configurable or hardcoded. It's a fair, normal question to put to a vendor, and a vendor who can't answer it is itself a data point.

**How you verify.** Pick one dependency already in your inventory and trace, honestly, how many systems would need a code change versus a configuration change if its algorithm were deprecated tomorrow. That exercise is most of what Phase 2 (Assess) in the migration framework below actually consists of.

### Post-Quantum Cryptography (PQC)

**What it is.** A set of cryptographic algorithms designed to remain secure against an attacker with a sufficiently capable quantum computer, which could otherwise break the public-key algorithms (RSA and elliptic-curve cryptography) nearly everything above relies on today. NIST finalized its first PQC standards in August 2024: FIPS 203 (ML-KEM, for key exchange), FIPS 204 (ML-DSA, for digital signatures), and FIPS 205 (SLH-DSA, a second, structurally different signature algorithm kept as a hedge). NIST's fifth selection, [HQC](https://www.nist.gov/news-events/news/2025/03/nist-selects-hqc-fifth-algorithm-post-quantum-encryption), came in March 2025: a key-exchange backup built on different math than ML-KEM.

**Why it exists.** "Harvest now, decrypt later" is the specific threat: an adversary can record encrypted traffic today and decrypt it once a capable enough quantum computer exists, which means data with a long confidentiality requirement is already at risk even though the computer that breaks it doesn't exist yet. On the signature side, NIST standardized two algorithms built on different math, so a weakness found in one doesn't take out both.

**Where it shows up.** Nothing in the fictional system above uses PQC yet, and that's realistic: most organizations don't, today. It belongs in this page because it's the cleanest illustration of why crypto agility matters structurally, independent of any one transition: the TLS libraries, certificate formats, and token-signing code built into every box on that diagram will eventually need to support a hybrid or fully post-quantum mode, on a timeline set by standards bodies, upstream vendors, and browsers, not by this organization. NIST has already published its part, and then moved it up. The [transition guidance (NIST IR 8547)](https://nvlpubs.nist.gov/nistpubs/ir/2026/NIST.IR.8547.pdf) set deprecation of RSA and elliptic-curve algorithms after 2030 and disallowance after 2035. On December 30, 2026, NIST published an [accelerated transition schedule](https://csrc.nist.gov/News/2026/accelerating-cryptographic-algorithm-transition) whose "statuses and dates supersede the transition guidelines in SP 800-131A and NIST IR 8547," citing continued progress toward a quantum computer capable of breaking these algorithms and recently disclosed cryptanalytic advances. The [full transition tables](https://csrc.nist.gov/projects/crypto-transitions/timelines) list every algorithm and key size.

**The December 2026 schedule, date by date.** Two words do most of the work here. *Deprecated* means NIST still allows the algorithm but considers it a risk, so you can keep using it while you plan the move. *Disallowed* means it should no longer be used to create new signatures or new keys. Each date below says what changes and why it matters for a system like the fictional one above.

- **Now: P-256, Ed25519, and every other elliptic curve smaller than 384 bits are deprecated.** *What it is:* these are the curves behind two of the most common token-signing algorithms, ES256 (ECDSA on P-256) and EdDSA (usually Ed25519), and behind much of today's TLS key exchange. *Why we do it:* deprecated is the warning period. Starting the move now keeps it on your schedule, with time to find the vendor-controlled systems that can't change quickly, instead of on the deadline's.
- **After December 31, 2027: those same curves are disallowed, except for legacy use.** *What it is:* no new signatures and no new keys on P-256, Ed25519, or the other curves below 384 bits. The only remaining use is verifying signatures and recomputing keys for information that was already protected. *Why we do it:* this is the nearest hard date on the page. An identity provider still signing tokens with ES256 or EdDSA after that date is using a disallowed algorithm, and a partner that follows NIST's lists may start rejecting those tokens. The legacy-use exception exists so records signed before the cutoff can still be checked, not so new signing can continue.
- **After December 31, 2028: RSA, and elliptic curves of P-384 and larger, are deprecated.** *What it is:* RS256 and ES384 tokens, and RSA certificates, enter the same warning period. *Why we do it:* moving from P-256 to P-384 only buys time until this date, so treat it as a bridge, not a destination. Plan each move with a post-quantum or hybrid option in view so the work is done once.
- **After December 31, 2032: quantum-vulnerable public-key algorithms are planned to be generally disallowed.** *What it is:* RSA and elliptic-curve cryptography as a whole, down from the 2035 date in IR 8547. *Why we do it:* this is the date by which every box in the diagram needs post-quantum (ML-KEM, ML-DSA, or SLH-DSA) or hybrid support. NIST's tables allow an algorithm past its deadline to remain one part of a dual signature or hybrid key exchange, as long as the other part is approved, which is why hybrid modes are the practical path.
- **Now: DSA and older Diffie-Hellman groups should be fixed immediately.** *What it is:* a [joint statement from ODNI, ONCD, NSA, CISA, and NIST](https://www.nist.gov/news-events/news/usg-follow-joint-statement-post-quantum-cryptography), also dated December 30, 2026, says DSA, deprecated Diffie-Hellman groups (such as IKE groups 22, 23, and 24, used in VPN tunnels), and pairing-based cryptography "should be mitigated immediately by configuring or updating to approved cryptography." NIST's own schedule already lists finite-field Diffie-Hellman with FIPS 186-type parameters as disallowed. *Why we do it:* these are older choices that tend to survive in site-to-site VPNs and appliances nobody has reconfigured in years. They rarely show up in an integration's own code, so they only get found if the inventory covers the network layer too.

**How it fails.** Not yet, for most organizations, but the first version of it now has a date. The quantum computer itself is still forward-looking. The deadlines are not: a verifier or partner that adopts NIST's December 31, 2027 cutoff will start rejecting ES256 or EdDSA tokens that worked the day before, which is scenario 7 in the library below with a date attached. The failure to guard against is treating that cutoff, or a vendor's eventual PQC announcement, as a surprise instead of an expected event, because nobody was tracking which TLS libraries and signing algorithms in the inventory would be affected.

**The everyday version.** A home's electrical panel was built to code decades ago and works fine today. When the code changes, or an appliance needs more capacity than the panel can deliver, the house doesn't fail today. It just isn't ready for a known future requirement, and finding that out during the appliance delivery is worse than finding it out now.

**How you prepare.** Add a column to the dependency inventory noting which TLS library and version each system uses, since that's the layer where hybrid classical/post-quantum key exchange will land first in practice. Then sort the inventory's signing-algorithm field by NIST's dates. *What it is:* any token issuer or signed export on ES256 or EdDSA (Ed25519) has a December 31, 2027 deadline; anything on RSA or P-384 has a December 31, 2028 deprecation. *Why we do it:* those rows become the first entries in Phase 3 (Plan) of the migration framework below, ordered by date, so the nearest deadline gets worked first instead of the most familiar system.

**How you verify.** Ask your primary IdP and CRM platform vendors two questions directly: whether they have a published PQC readiness timeline, and whether they will offer a signing algorithm other than ES256 or EdDSA before December 31, 2027. Most won't have a full answer yet. The useful outcome isn't the answer. It's confirming you asked, and recording when you asked, so "we were tracking this" is true later, and so a vendor with no plan for the 2027 date shows up as a finding now rather than in a year.

### Secrets Management

**What it is.** How credentials (API keys, client secrets, service account passwords, signing keys) are stored, rotated, and retrieved, as opposed to being pasted into a config file or a script and left there.

**Why it exists.** A secret that's hardcoded or stored in plaintext is only as safe as everyone who has ever had read access to that file, forever, including in version control history.

**Where it shows up.** The middleware in the diagram holds the most concentrated set of secrets in the whole system: the credentials for the CRM, the finance platform, and the reporting vendor all pass through it. If one box in the fictional system is worth the most scrutiny, it's that one.

**How it fails.** A long-lived secret gets rotated by a security team doing routine hygiene, and a downstream service that had the old value cached or hardcoded somewhere outside the secrets manager breaks silently, well after the rotation itself, in a way that's hard to trace back to its actual cause.

**The everyday version.** A spare house key under the mat works until the day you change the locks and forget the one person who still has a copy. The failure doesn't show up at the lock. It shows up later, as confusion, when that copy stops working and nobody remembers it existed.

**How you prepare.** Record in the inventory not just that a secret exists, but every system that consumes it. Rotation is only safe when you know every consumer, not just the one you remember.

**How you verify.** Rotate one low-risk credential on purpose and watch for anything that breaks that wasn't on your list of known consumers. If something breaks that you didn't expect, the inventory was wrong, and now you know it before a real incident taught you the same thing.

### Trust Boundaries

**What it is.** The line where a system stops being able to vouch for what's on the other side. Crossing one means a credential, a certificate, or a signature has to do the work a shared security context was doing on either side of it.

**Why it exists.** Not every connection deserves the same level of scrutiny. Treating an internal, same-zone call with the same ceremony as a call to an external vendor wastes effort in one direction and, more dangerously, treating an external call with internal-level trust wastes it in the other.

**Where it shows up.** The three zones in the diagram (public, core, external) exist specifically to make trust boundaries visible. The middleware-to-reporting-vendor arrow crosses from core to external and deserves more scrutiny (a signed export, a narrowly scoped credential, active monitoring) than the CRM-to-middleware arrow, which never leaves the core zone.

**How it fails.** A boundary gets treated as weaker than it is because "we've worked with this vendor for years," which is a statement about relationship history, not about whether this specific connection is still appropriately scoped and monitored today.

**The everyday version.** A connecting flight. Your itinerary feels like one trip, but it's really two separate legs joined at an airport you don't control, with your own checked bag as the only thing that has to survive both the system that's yours and the one that isn't. If the second leg's airline loses the bag, "but my first flight was fine" doesn't get it back.

**How you prepare.** Make the zone a required field in the dependency inventory for every connection, not an afterthought. It's what tells you where to spend review effort first.

**How you verify.** Walk the diagram arrow by arrow and confirm each one's actual access scope matches what its zone would suggest. An external-zone connection with broad, unreviewed access is the single highest-value finding this whole exercise can produce.

## Failure Scenario Library

Eight specific ways a cryptographic dependency has actually failed organizations, written the way an incident actually arrives: as a symptom that doesn't obviously point back to its cause. Each includes the safe first response and how to confirm it's actually fixed, not just quiet. Use the [dependency inventory](../templates/security-dependency-inventory.md) to track which of these apply to which system in your own fleet. This list is a starting set, not a ceiling.

| # | Scenario | What you'd actually see | Root cause | Safe first response | Confirming the fix |
|---|---|---|---|---|---|
| 1 | **Expired certificate on an internal endpoint** | A single integration fails with a trust or handshake error while everything else looks normal | A certificate on a same-zone, internal connection expired because only public-facing certificates were on anyone's renewal calendar | Confirm the expiration with the endpoint directly (don't trust a dashboard); renew and redeploy; don't restart broadly until the new certificate is confirmed live | Re-check the live certificate's expiration date, not just that the error went away |
| 2 | **Identity provider rotates its signing key without an overlap window** | Previously valid logins across multiple relying parties suddenly fail signature verification at the same time | The IdP retired an old key the moment the new one went live, instead of publishing both in its JWKS for an overlap period | Roll the IdP's key back if the platform allows it; if not, get every relying party's JWKS cache refreshed immediately, not on its normal schedule | Confirm every relying party is validating against the current key set, not a stale cache, by checking their fetch timestamp against the rotation time |
| 3 | **A deprecated TLS version is disabled upstream** | A specific, usually older, client fails to connect at all, with a handshake failure or protocol version error | The IdP or CRM disabled TLS 1.0/1.1 for its own compliance reasons, and one client in the fleet never upgraded to negotiate 1.2 or higher | Identify the specific client by its connection attempt, not by guessing from the error message alone; this is almost never a platform-wide outage | Confirm the client can complete a TLS 1.2+ handshake end to end, not just that it no longer throws the original error |
| 4 | **A Certificate Authority is distrusted** | Certificates from one issuer stop being trusted, across every system that uses them, on a cutoff date someone else set, sometimes immediately and more often on an announced schedule | A root or intermediate CA was removed from browser or OS trust stores (it has happened to large, well-known CAs) | Reissue affected certificates from a currently trusted CA; don't wait for the original CA to resolve the distrust, since the timeline isn't yours to control | Confirm the new certificate chains to a currently trusted root from a client that isn't under your control (a fresh browser profile, not a machine that might cache old trust) |
| 5 | **Token signing algorithm change breaks a verifier** | A relying party rejects tokens that the IdP considers perfectly valid | The IdP changed or added a signing algorithm, and a verifier hardcoded to expect only the old one rejects anything else | Confirm with the IdP exactly which algorithm(s) it's now signing with; update the verifier's accepted-algorithm list deliberately, never by just accepting "whatever the token says" | Confirm the verifier still rejects an intentionally malformed or wrongly-signed test token after the fix. A fix that accidentally widened trust is worse than the original break |
| 6 | **A cached or hardcoded secret survives a rotation** | One specific downstream service starts failing authentication, well after a routine credential rotation, in a way that looks unrelated to the rotation by the time anyone notices | A consumer of the secret wasn't in the rotation's known-consumer list, so its cached or hardcoded copy was never updated | Identify every consumer of the rotated secret, not just the one that broke. There may be others still silently using the old value in ways that haven't failed yet | Confirm every known consumer is using the new secret, not just that the one visibly broken consumer was fixed |
| 7 | **A deprecated hash or signature algorithm is rejected by a partner** | An external vendor starts rejecting signed exports or webhook payloads that previously worked | The vendor tightened its own acceptance policy (the industry-wide move off SHA-1 is the standard example) and stopped accepting the older algorithm your system still signs with | Confirm the vendor's new requirement directly, in writing; update the signing configuration to the accepted algorithm rather than negotiating for a temporary exception | Confirm a newly signed export is accepted end to end, not just that the signing step completes without a local error |
| 8 | **A client update offers hybrid post-quantum key exchange that an older endpoint mishandles** | Connections to one specific, usually older, vendor endpoint start failing right after an otherwise unrelated-seeming client library or runtime update | The updated client's TLS library now offers a hybrid classical/post-quantum key exchange, which makes its opening handshake message larger. The endpoint, or a load balancer or firewall in front of it, mishandles the larger or split message instead of falling back to a classic key exchange | Confirm the failure lines up with the client update, then test that one endpoint with the hybrid option turned off. If that works, the fix belongs to whoever runs the endpoint or the device in front of it; turning hybrid off is a documented, temporary workaround, not the resolution | Confirm the endpoint completes a handshake with hybrid key exchange turned back on, not just with the workaround in place |

The common thread across all eight: the network is up, the service status pages are all green, and the integration is still down. That's the specific signature of a cryptographic dependency failure as opposed to an infrastructure one: nothing crashed, nothing is unreachable, and something still stopped working. It's also exactly why these failures are worth a dedicated review habit instead of waiting for the next one to teach the lesson again.

## The Migration Readiness Framework

Seven phases for retiring or replacing any cryptographic dependency (a TLS version, a signing algorithm, a Certificate Authority, a hashing function) on a schedule you set, before a platform's deprecation notice sets it for you.

1. **Discover.** Find every system, internal and external, that touches the dependency. This is the [dependency inventory](../templates/security-dependency-inventory.md)'s job: if a connection isn't in it, it can't be assessed, planned, or validated in any of the phases that follow.
2. **Assess.** For each system found, determine whether the change is a configuration update or a code change, and whether the system is one you control or one a vendor controls on their own timeline. This is where crypto agility (or its absence) becomes a concrete finding instead of an abstract property.
3. **Plan.** Sequence the work by risk and dependency order, not by convenience. A system other systems depend on for trust (the IdP, in the fictional system above) generally moves after its dependents are ready to receive the change, not before. It's the same ordering discipline [doc 27](27-sequencing-integrations-around-a-data-migration.md) applies to sequencing integrations onto a data migration.
4. **Validate.** Test the change in a non-production environment with a realistic, current copy of the dependency relationship, not a mock that quietly assumes the old behavior still applies.
5. **Implement.** Make the change, in the sequence Plan established, with a rollback path confirmed and ready before the first production system is touched, not improvised after something breaks.
6. **Observe.** Watch specifically for the failure signature described above (things that look fine at the infrastructure level while an integration quietly fails) for a defined window after each change, not just immediately after deployment.
7. **Retire.** Confirm the old dependency (the old certificate, the old algorithm, the old key) is actually gone, not just unused. A deprecated algorithm still accepted "just in case" isn't retired; it's a liability with no current justification, waiting for someone to use it by mistake or on purpose.

A dependency that never reaches Retire isn't actually migrated, whatever the status report says.

## Where This Leaves You

The [dependency inventory template](../templates/security-dependency-inventory.md) is the artifact this page points to most often. It's what turns "we think we know what we're exposed to" into something you can actually check. Fill it in for the systems you actually run, not the fictional ones above. Pair it with the failure scenario library when something breaks and you're trying to work backward from a symptom to a cause, and with the migration framework the next time a platform tells you an algorithm, a TLS version, or a certificate authority is going away on a date you didn't choose.
