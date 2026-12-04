# Multi-Integration Launch Plan (Template)

*A fill-in plan for bringing several integrations live on one client org, especially while a data migration is still finishing. It records the gates, the order, the credentials, and the handoffs in one place so anyone can see where the launch stands without a meeting.*

**How to use it:** start it when the second integration joins the launch, not on launch week. Keep it in the shared project space with the client lead and the vendors' technical contacts. Fill each gate with who confirmed it and when, because a gate with no name next to it has not been crossed. The reasoning behind each section is in [Sequencing Several Integrations onto an Org During a Data Migration](../docs/27-sequencing-integrations-around-a-data-migration.md).

## Launch Summary

| Field | Value |
|---|---|
| **Client** | [Client name] |
| **Target production date** | [Date] |
| **Integration lead** | [Name] |
| **Migration owner** | [Name, or "No migration in flight"] |
| **Client lead** | [Name] |
| **Configuration owner for client-facing setup** | [Name] |
| **Sandbox used for end-to-end testing** | [Sandbox name] |

## Gate 1: Record IDs Are Stable

The objects every integration keys on, and confirmation that no record on them will be deleted and recreated from here on.

| Object | Keyed on by | Remaining migration work | IDs stable? | Confirmed by | Date |
|---|---|---|---|---|---|
| [e.g., Account] | [Integrations] | [e.g., Field corrections only] | [Yes / No] | [Migration owner] | [Date] |
| [e.g., Contact] | [ ] | [ ] | [ ] | [ ] | [ ] |
| [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |

## Gate 2: API Headroom

| Item | Value |
|---|---|
| Headroom currently protected for | [e.g., Migration validation and cleanup] |
| Question asked of the migration owner | [e.g., "Does the migration still need heavy, high-volume API access?"] |
| Answer, who, and when | [ ] |
| Headroom released on | [Date, or "Not yet"] |
| Where usage is checked | [e.g., System Overview in Setup, or the REST `limits` resource] |

## Go-Live Order

One integration at a time. Do not start the next row until the previous row's usage check is done.

| Order | Integration | Depends on | Expected first-run volume | Production user tested | Credentials delivered (secure channel) | Vendor go-ahead | Usage checked next day |
|---|---|---|---|---|---|---|---|
| 1 | [e.g., Internal sync] | [ ] | [Low / Medium / High] | [ ] | [ ] | [ ] | [ ] |
| 2 | [Vendor A] | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |
| 3 | [Vendor B] | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |

## Credential Inventory

One row per credential, not per vendor. Never record the credential itself here.

| Integration | Integration user | What it powers | Permission set | Managed by a tool that reconciles it? | Owner |
|---|---|---|---|---|---|
| [ ] | [Username] | [e.g., Data sync / Runtime / Scheduled job] | [Name] | [Yes / No / Confirm] | [ ] |
| [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |

## End-to-End Test

| Test edit | Record type | Expected downstream result | Arrived? | Tested by | Date | Notes |
|---|---|---|---|---|---|---|
| [e.g., Change email address] | [Primary record] | [ ] | [ ] | [ ] | [ ] | [ ] |
| [e.g., Change a field on a related record] | [Related record] | [ ] | [ ] | [ ] | [ ] | [Which timestamp the sync filters on] |

## Client-Facing Handoff

| Integration | Trigger to proceed | Documented steps (link) | Handed to | Date | Live? |
|---|---|---|---|---|---|
| [ ] | [Vendor go-ahead in (link to thread)] | [Link] | [Configuration owner] | [ ] | [ ] |
| [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |

## Status Line for Leadership

Copy into the weekly status report during launch weeks.

| Integration | Waiting on | Owner of that gate | Measured against |
|---|---|---|---|
| [ ] | [ ] | [ ] | [Target production date] |
