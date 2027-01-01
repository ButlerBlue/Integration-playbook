# Partner & Third-Party Integration Playbook

*Practical, field-tested guidance for managing third-party vendor and partner integrations against a CRM + SSO platform.*

## About

I'm Stephanie Dlatt, an Implementation Specialist working on Salesforce architecture: integrations, single sign-on, data migrations, and the security and permission design that decides whether a connector is trustworthy or a liability.

This playbook is a generalized version of process documentation I built over several years handling third-party vendor onboarding, security provisioning, incident response, and partner communication. It's written to be useful to anyone doing similar work against a CRM platform (Salesforce or otherwise) with an SSO layer in front of it, regardless of employer or specific tooling.

**A note on genericization:** every page here has been deliberately stripped of employer-specific product names, internal tooling, real client and vendor names, and any architecture detail specific to a particular company's systems. What's left is the reusable methodology: the decision frameworks, the escalation philosophy, the security posture, and the communication patterns. Where an example is needed, it uses generic placeholder names.

More background on how I think about this work: [Portfolio](https://stephaniedlatt.com/) | [LinkedIn](https://www.linkedin.com/in/sdlatt)

## Start here

- **Designing a new integration?** Start with [Vendor Onboarding](docs/01-vendor-onboarding.md), [Identity Keys vs. Record Keys](docs/09-identity-vs-record-keys.md), and [Partner Integration Intake](docs/16-partner-integration-intake.md).
- **Building a packaged integration with a new vendor partner?** Follow [Turning One Vendor Integration into a Repeatable Partnership](docs/34-repeatable-vendor-partnership.md) and copy the [Vendor Partnership Launch Kit](templates/vendor-partnership-launch-kit.md).
- **Reviewing vendor or AI-vendor access?** Use the [Third-Party Integrator Security Playbook](docs/03-integrator-security-playbook.md), the [AI Vendor Readiness Assessment](docs/28-ai-vendor-readiness-assessment.md), and [Cryptographic Agility and Security Readiness](docs/29-cryptographic-agility-and-security-readiness.md).
- **Planning a migration or a multi-integration launch?** Use [Pre-Load Checks for a Historical Data Load](docs/11-runbook-historical-data-load.md) and [Sequencing Several Integrations onto an Org During a Data Migration](docs/27-sequencing-integrations-around-a-data-migration.md), paired with the [Multi-Integration Launch Plan](templates/multi-integration-launch-plan.md) template.
- **Investigating a failure?** Open the runbook index below, grouped under *Operate and troubleshoot*.
- **Retiring or changing an auth pattern?** Start with [Retiring the OAuth Implicit Flow](docs/12-retiring-oauth-implicit-flow.md) or [Moving from Refresh Tokens to Client Credentials](docs/23-refresh-token-to-client-credentials-cutover.md).
- **Evaluating this as technical work, not just writing?** See the [Reliable Integration Lab](examples/reliable-integration-lab/): a runnable, fictional sync engine with its design decisions recorded as ADRs and a real (not fabricated) test run and reconciliation report.

[![An integration's life in six stages: discover and design, secure and provision, implement and validate, operate and troubleshoot, change and retire, with lead and communicate running under all five](assets/lifecycle.svg)](#by-lifecycle-stage)

Every guide below is organized by where it sits in an integration's life, from first request to retirement. The full list stays in one flat table underneath so nothing here breaks an existing link.

### By lifecycle stage

| Stage | Guides |
|---|---|
| **Discover and design** | [Vendor Onboarding](docs/01-vendor-onboarding.md) · [Custom Application Requests](docs/02-custom-application-requests.md) · [Identity Keys vs. Record Keys](docs/09-identity-vs-record-keys.md) · [Partner Integration Intake](docs/16-partner-integration-intake.md) · [Turning One Vendor Integration into a Repeatable Partnership](docs/34-repeatable-vendor-partnership.md) · [Mapping Lifecycle Statuses Across a Sync](docs/24-mapping-lifecycle-statuses-across-a-sync.md) |
| **Secure and provision** | [Third-Party Integrator Security Playbook](docs/03-integrator-security-playbook.md) · [Configuring an API-Only Integration User](docs/04-api-only-user-setup.md) · [AI Vendor Readiness Assessment](docs/28-ai-vendor-readiness-assessment.md) · [Cryptographic Agility and Security Readiness](docs/29-cryptographic-agility-and-security-readiness.md) |
| **Implement and validate** | [Pre-Load Checks for a Historical Data Load](docs/11-runbook-historical-data-load.md) · [Packaging a Partner Integration into a Reusable Salesforce Package](docs/18-packaging-integration-for-reuse.md) · [Debugging Authorization Code + PKCE Flows](docs/15-debugging-oauth-pkce-flows.md) · [Explaining OAuth Flows to a Non-Technical Audience](docs/26-oauth-flows-plain-english.md) · [Sequencing Several Integrations onto an Org During a Data Migration](docs/27-sequencing-integrations-around-a-data-migration.md), paired with the [Demo Architecture Walkthrough](templates/demo-architecture-walkthrough.md) template · [Case Study: A Governed Refund Workflow](docs/31-governed-refund-workflow.md) |
| **Operate and troubleshoot** | [Responding to an API Limit Alert](docs/07-api-limit-alert-response.md) · [Runbook: Records Missing from an Incremental Sync](docs/10-runbook-records-missing-from-sync.md) · [Runbook: Authentication Failures Isolated to One Org](docs/17-runbook-auth-failures-one-org.md) · [Runbook: Automation That Works for Some Records and Not Others](docs/32-runbook-automation-fails-for-some-records.md) · [Protecting a Packaged Integration from Client Configuration Drift](docs/25-client-configuration-drift-in-packaged-orgs.md) · [Triaging a Platform Security Roadmap Against Your Integration Fleet](docs/20-triaging-platform-security-roadmap.md) · [Incident Runbook: Org Suspended or Disabled](docs/06-incident-org-suspended.md) |
| **Change and retire** | [Retiring the OAuth Implicit Flow](docs/12-retiring-oauth-implicit-flow.md) · [Leading an Integration Fleet Through a Platform OAuth Enforcement Change](docs/13-platform-oauth-enforcement-fleet-migration.md) · [Launching an Identity Provider Upgrade Across an Integrator Fleet](docs/30-launching-an-identity-provider-upgrade.md) · [Moving a Server-to-Server Integration from Refresh Tokens to Client Credentials](docs/23-refresh-token-to-client-credentials-cutover.md) · [Governing Interim Workarounds](docs/14-interim-workaround-governance.md) · [Vendor and Integration Offboarding](docs/05-vendor-offboarding.md) · [Vendor Change Requests in a Client Org](docs/19-vendor-change-requests-in-client-orgs.md) |
| **Lead and communicate** | [Partner Communication Templates](docs/08-communication-templates.md) · [Status Discipline for Vendor Fixes](docs/21-vendor-fix-status-discipline.md) · [Routing Client Asks](docs/22-routing-client-asks.md) · [Triaging Replies to a Fleet-Wide Integration Notice](docs/33-triaging-replies-to-a-fleet-notice.md) |

## Full index

| Page | What it covers |
|---|---|
| [Vendor Onboarding](docs/01-vendor-onboarding.md) | Granting a client-selected, non-partner vendor access to developer documentation, with proper consent and recordkeeping. |
| [Custom Application Requests](docs/02-custom-application-requests.md) | How to respond when a parent organization or local branch wants to connect a custom-built or independent-developer app, including ready-to-use messaging templates. |
| [Third-Party Integrator Security Playbook](docs/03-integrator-security-playbook.md) | The full framework for provisioning, scoping, and securing third-party API access: the responsibility line, OAuth flow selection, least-privilege permissioning, and escalation philosophy. |
| [Configuring an API-Only Integration User](docs/04-api-only-user-setup.md) | Step-by-step Salesforce configuration reference for the API-only integration user license type. Pairs with the security playbook above. |
| [Vendor and Integration Offboarding](docs/05-vendor-offboarding.md) | Fully terminating a vendor's access when a client relationship ends: deactivation, token revocation, and closing every layer, not just the login. |
| [Incident Runbook: Org Suspended or Disabled](docs/06-incident-org-suspended.md) | What to do when a client's CRM production environment gets locked, most often a billing issue, and how to safely bring integrations back online afterward. |
| [Responding to an API Limit Alert](docs/07-api-limit-alert-response.md) | Confirming which limit was actually hit, then identifying and resolving runaway API consumption before it takes an entire org offline. |
| [Partner Communication Templates](docs/08-communication-templates.md) | Reusable email templates for partner onboarding, OAuth troubleshooting, permission errors, overconsumption notices, and support case redirects. |
| [Identity Keys vs. Record Keys](docs/09-identity-vs-record-keys.md) | Why an SSO integration needs two identifiers, one to authenticate and one to match records, and why email should never be either. |
| [Runbook: Records Missing from an Incremental Sync](docs/10-runbook-records-missing-from-sync.md) | Diagnosing records that never sync and never error, and fixing them safely without tripping automation or API limits. |
| [Runbook: Pre-Load Checks for a Historical Data Load](docs/11-runbook-historical-data-load.md) | Verifying a vendor's history file before it goes into the CRM: upsert keys, parent key formats, time zones, and a clean ready, held, and dropped split. |
| [Retiring the OAuth Implicit Flow](docs/12-retiring-oauth-implicit-flow.md) | Scoping, inventorying, and communicating a move from the implicit flow to authorization code with PKCE, including vendor and client message templates. |
| [Leading an Integration Fleet Through a Platform OAuth Enforcement Change](docs/13-platform-oauth-enforcement-fleet-migration.md) | Running the program when the CRM platform tightens how outside apps sign in: exposure by sign-in pattern, ownership, one-at-a-time cutover, and leadership status reporting. |
| [Governing Interim Workarounds](docs/14-interim-workaround-governance.md) | Keeping a manual workaround a bridge with an end date: root cause first, workaround types, ownership lines, and closing it out when the fix ships. |
| [Debugging Authorization Code + PKCE Flows](docs/15-debugging-oauth-pkce-flows.md) | The specific errors you hit testing an OAuth 2.0 Authorization Code flow with PKCE against a platform's native OAuth endpoint, decoded, plus how to configure an OAuth-aware API client so you stop hand-building the requests that cause them. |
| [Partner Integration Intake](docs/16-partner-integration-intake.md) | One front door per request type, readiness gates before anything is scheduled, handling requests that arrive around intake, and making intake delays visible to leadership. |
| [Runbook: Authentication Failures Isolated to One Org](docs/17-runbook-auth-failures-one-org.md) | Deciding whether intermittent `invalid_grant` errors are one org's problem or a fleet-wide change, then diagnosing the user, the app record, and the fix. |
| [Packaging a Partner Integration into a Reusable Salesforce Package](docs/18-packaging-integration-for-reuse.md) | Turning a hand-configured integration into an installable Unlocked Package: pruning unused grants, splitting the permission set by who uses it, external ID relationships, the Recycle Bin's effect on unique fields, API limits vs. storage limits, declaring a dependency on a package you don't own, promoting a version production can install, auditing what the integration user really holds, and proving a match before go-live. |
| [Vendor Change Requests in a Client Org](docs/19-vendor-change-requests-in-client-orgs.md) | Who decides when a vendor asks to change a client's configuration or refresh a sandbox mid-investigation, what a complete request contains, the narrow production exception, and treating sandbox parity as an operating standard. |
| [Triaging a Platform Security Roadmap Against Your Integration Fleet](docs/20-triaging-platform-security-roadmap.md) | Reading a platform's security announcements once and turning them into an owned list: reconciling dates, finding the one service account two sign-in patterns share, sizing with evidence you already have, choosing the fix that removes the cause, and confirming it stuck. |
| [Status Discipline for Vendor Fixes](docs/21-vendor-fix-status-discipline.md) | What counts as "fixed" when the defect is in a vendor's product, writing updates that separate confirmed from unconfirmed, correcting an earlier update the same day without blame, and testing a vendor workaround before anyone outside uses it. |
| [Routing Client Asks](docs/22-routing-client-asks.md) | Sorting a client's "can the system do this?" into delivered features, configuration, defects, and genuinely new needs, and deciding who files each one. |
| [Moving a Server-to-Server Integration from Refresh Tokens to Client Credentials](docs/23-refresh-token-to-client-credentials-cutover.md) | The cutover order of operations: enable and test the flow, keep credentials out of the URL, revoke old tokens, sort each user's authorized apps, and rotate the secret last. |
| [Mapping Lifecycle Statuses Across a Sync](docs/24-mapping-lifecycle-statuses-across-a-sync.md) | Mapping CRM status values into a downstream system so every change arrives, every arrival is understood, and corrections never strand records. |
| [Protecting a Packaged Integration from Client Configuration Drift](docs/25-client-configuration-drift-in-packaged-orgs.md) | When a client's own admin change breaks a package: reading the error, sizing damage after an irreversible step, fixing in place, sweeping the fleet, and a protected configuration register with clear ownership. |
| [Explaining OAuth Flows to a Non-Technical Audience](docs/26-oauth-flows-plain-english.md) | A plain-language diagram for the two OAuth flows a person actually sees, and why the run-as user behind Client Credentials needs the same scoping discipline as everything else. |
| [Sequencing Several Integrations onto an Org During a Data Migration](docs/27-sequencing-integrations-around-a-data-migration.md) | Bringing multiple vendor integrations and an internal sync live on one org while a data migration is still finishing: protecting record keys, sharing one API allowance on purpose, and who flips each switch. |
| [AI Vendor Readiness Assessment](docs/28-ai-vendor-readiness-assessment.md) | Five gates a standard vendor security review doesn't ask about: data and training use, identity and access scope, agentic action and output governance, vendor accountability, and organizational readiness. |
| [Cryptographic Agility and Security Readiness](docs/29-cryptographic-agility-and-security-readiness.md) | The layer underneath every OAuth flow in this playbook: TLS and certificates, authentication vs. authorization, OAuth 2.0, OIDC, digital signatures, crypto agility, post-quantum cryptography, secrets management, and trust boundaries, plus an eight-scenario failure library and a seven-phase migration framework. |
| [Launching an Identity Provider Upgrade Across an Integrator Fleet](docs/30-launching-an-identity-provider-upgrade.md) | Taking a new identity provider version live across dozens of relying parties: classifying who is affected, writing the launch message, closing old loops the release opens, keeping pre-existing issues out of the release story, and localizing the first post-launch failure by OIDC stage. |
| [Case Study: A Governed Refund Workflow with an AI Assistant in the Loop](docs/31-governed-refund-workflow.md) | A fictional refund workflow where an AI assistant proposes, a person approves, and a separate service executes: stable operation IDs, reconciliation before any retry of an uncertain write, a refund limit kept separate from a spend threshold, and eight scenarios with expected state, business result, and recovery. |
| [Runbook: Automation That Works for Some Records and Not Others](docs/32-runbook-automation-fails-for-some-records.md) | Diagnosing a process that completes for one kind of record and silently stops for another: splitting by record shape, reading who created each related record, the running user and the Salesforce guest user ceiling, capturing the real error, and correcting an earlier diagnosis cleanly. |
| [After the Send: Triaging Replies to a Fleet-Wide Integration Notice](docs/33-triaging-replies-to-a-fleet-notice.md) | Turning the replies to a platform-change notice into an accurate integration register: one category per reply, repairing bounced contacts through the client, establishing standing with a vendor help desk, and reporting readiness to leadership. |
| [Turning One Vendor Integration into a Repeatable Partnership](docs/34-repeatable-vendor-partnership.md) | Running the next vendor from a standard instead of from scratch: what to hand over on day one, eight phases with a gate and an owner for each, testing with real shapes of data, the production order, and what changes between a vendor's second client and a brand-new vendor. |

## Templates

Fill-in documents that put the playbook into practice.

| Template | Use it for |
|---|---|
| [Integration Scope Document](templates/integration-scope-document.md) | Scoping a third-party integration field by field before anything is provisioned: approvals, auth, data scope, identifiers, responsibilities, cutover. |
| [Scoped Working Session Agenda](templates/scoped-working-session-agenda.md) | Turning "can we hop on a call?" into a focused session, with the invitation, agenda, and same-day recap. |
| [Defect Escalation Brief](templates/defect-escalation-brief.md) | Reporting an integration defect so it gets prioritized on the first read: traced case, confirmed cases, exposure, and numbered questions for the product owner. |
| [Weekly Integration Status Report](templates/weekly-integration-status-report.md) | A weekly upward update built to be forwarded unedited: outcomes, decisions made, and open items measured against their dates. |
| [Vendor Change Authorization](templates/vendor-change-authorization.md) | Recording a vendor's configuration change or sandbox refresh request: who decided, the before and after values, the reversal plan, and independent confirmation. |
| [Multi-Integration Launch Plan](templates/multi-integration-launch-plan.md) | Bringing several integrations live on one client org, especially while a data migration is still finishing: gates, order, credentials, and handoffs in one place. |
| [AI Vendor Readiness Assessment](templates/ai-vendor-readiness-assessment.md) | The fill-in version of the five-gate framework: run it against one AI vendor or feature at a time, ending in a Clear, Conditional, or Blocked disposition. |
| [Security Dependency Inventory](templates/security-dependency-inventory.md) | One row per connection: trust zone, dependency type, crypto agility, rotation process, known consumers, and owner, so a platform's deprecation notice is answerable in minutes. |
| [Demo Architecture Walkthrough](templates/demo-architecture-walkthrough.md) | A one-page pre-demo check for any live walkthrough touching more than one system: where the user normally starts, where the demo actually starts, who owns each connection, and what won't be proven live. |
| [Vendor Partnership Launch Kit](templates/vendor-partnership-launch-kit.md) | One file per vendor and client: the day-one message, the build standard with reasons, ten questions for the vendor, access-check queries, end-to-end tests, a release record, and the go-live order. |

## Technical Lab

A runnable demonstration, not just prose guidance, of the patterns this playbook argues for.

| | |
|---|---|
| [Reliable Integration Lab](examples/reliable-integration-lab/) | A fictional CRM-to-billing sync in Python and SQLite: stable-identity matching, idempotent cursor-based sync with an overlap window, bounded retry vs. immediate quarantine on permanent failure, and full-table reconciliation for drift incremental sync can't see. Includes a 20-test pytest suite (real output recorded, not asserted), three ADRs, a data-flow and sequence diagram, and a real sample reconciliation report. |

## Claude Skills

Reusable [Claude skills](skills/README.md) built on the same methodology, ready to install and adapt.

| Skill | What it does |
|---|---|
| [explain-the-why](skills/explain-the-why/SKILL.md) | Drafts replies that explain a technical fix so the colleague can handle it themselves next time. |
| [wikijs-page-draft](skills/wikijs-page-draft/SKILL.md) | Drafts publish-ready Wiki.js pages for internal wikis or external developer docs. |
| [integrator-access-review](skills/integrator-access-review/SKILL.md) | Reviews a vendor access request against least-privilege gate checks and drafts the reply. |
| [data-load-preflight](skills/data-load-preflight/SKILL.md) | Checks a vendor's data export before it's loaded and drafts one consolidated question list for the vendor. |

## License

This work is licensed under a [Creative Commons Attribution 4.0 International License](https://creativecommons.org/licenses/by/4.0/). Use it, adapt it, build on it, just credit where it came from.
