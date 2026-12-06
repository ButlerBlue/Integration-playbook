# Security Dependency Inventory (Template)

*A fill-in template for tracking every cryptographic and identity dependency your integrations actually rest on: certificates, signing algorithms, Certificate Authorities, TLS versions, and secrets. Pairs with [Cryptographic Agility and Security Readiness](../docs/29-cryptographic-agility-and-security-readiness.md) for the reasoning behind each field and the [failure scenario library](../docs/29-cryptographic-agility-and-security-readiness.md#failure-scenario-library) for what happens when one of these changes without warning.*

**How to use it:** one row per connection, not per system — the arrow between two systems is the thing that actually fails, not either system in isolation. Copy this file, replace everything in `[brackets]`, and keep it current: an inventory nobody updates after go-live is a snapshot of the past, not a tool. Re-run the "How you verify" step for a given row whenever its owner changes, and at minimum once a year.

## 1. Inventory

The fictional example rows below follow the system described in doc 29. Replace them with your own connections; add rows freely.

| # | Connection (from → to) | Trust zone | Dependency type | Current value | Issuer / source | OAuth flow (if applicable) | Internal or vendor-controlled | Crypto-agile? | Rotation / renewal process | Alerting in place | Known consumers | Owner | Last verified | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | [Customer portal → Identity provider] | [Public → Core] | [TLS certificate] | [Expires 2027-03-14] | [Public CA name] | [Authorization Code + PKCE] | [Vendor-controlled (IdP-hosted)] | [Unknown — ask vendor] | [Automated, vendor-managed] | [90/30/7-day alerts to platform team] | [n/a] | [Name, role] | [Date] | [Example only — replace] |
| 2 | [Middleware → Finance platform] | [Core → External] | [Signing algorithm (token)] | [RS256] | [Finance platform's own IdP] | [Client Credentials] | [Vendor-controlled] | [Configurable per vendor docs] | [n/a — vendor sets algorithm] | [None currently — gap] | [n/a] | [Name, role] | [Date] | [Example only — replace] |
| 3 | [Middleware → External reporting vendor] | [Core → External] | [Signed export / hash algorithm] | [SHA-256] | [Internal signing service] | [n/a — nightly batch export, not a live auth flow] | [Internal] | [Configurable] | [Manual — owner rotates key annually] | [Export failure alert only, not a pre-expiry check] | [Reporting vendor's validation pipeline] | [Name, role] | [Date] | [Example only — replace] |
| 4 | [CRM → Integration middleware] | [Core → Core] | [Secret (API key)] | [n/a — value not recorded here] | [Internal secrets manager] | [n/a] | [Internal] | [Yes — centrally managed] | [Automated 90-day rotation] | [Rotation failure alert] | [Middleware sync job, nightly batch job] | [Name, role] | [Date] | [Example only — replace] |
| 5 | [All relying parties → Identity provider] | [spans all zones] | [JWKS / signing key] | [Current key ID: n/a] | [Identity provider] | [n/a — underlies every flow above] | [Internal] | [Yes, if relying parties fetch live] | [Manual — no published overlap window yet] | [None — gap] | [Portal, CRM, middleware] | [Name, role] | [Date] | [Example only — highest-priority gap to close first] |

## 2. Field Definitions

Use this section only if a field above needs more explanation than the header gives it.

| Field | What goes here |
|---|---|
| **Trust zone** | Which side of a boundary each end sits in: public, core, or external, per the three-zone model in doc 29. A connection that crosses zones gets more scrutiny than one that doesn't. |
| **Dependency type** | TLS certificate, signing algorithm, Certificate Authority, cipher suite, secret/credential, hash algorithm, or other — name the specific thing that would need to change, not the system it belongs to. |
| **Crypto-agile?** | Can this value change through configuration, or would changing it require a code change or a library upgrade? "Unknown" is an honest answer the first time through — it becomes a task to find out, not a blank to leave. |
| **Known consumers** | Every system that relies on this value, especially for secrets. A rotation is only safe when every consumer is listed; this is the field the [cached secret failure scenario](../docs/29-cryptographic-agility-and-security-readiness.md#failure-scenario-library) exists to prevent. |
| **Last verified** | The date someone actually checked this row against the live system, not the date the row was first written. A row that's never been re-verified is a guess with a table format. |

## 3. Gaps Found

List anything the inventory surfaced that isn't fixed yet. This section is often more useful on first pass than the inventory itself.

- [ ] [Gap, e.g., "Identity provider has no published key-rotation overlap window"]
- [ ] [Gap, e.g., "No alerting on the finance-platform signing algorithm"]
- [ ] [Gap]

## 4. Review Cadence

| | |
|---|---|
| **Full inventory review** | [Frequency, e.g., annually, or triggered by a platform security announcement per doc 20] |
| **High-priority rows (crosses an external trust zone, or "crypto-agile: unknown")** | [Reviewed more often — state the cadence] |
| **Owner of the inventory itself** | [Name, role — someone has to own keeping this current, separate from owning any individual row] |

## 5. Sign-off

| Role | Name | Date |
|---|---|---|
| Inventory owner | | |
| Security / platform lead | | |
