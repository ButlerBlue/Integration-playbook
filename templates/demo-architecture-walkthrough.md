# Demo Architecture Walkthrough (Template)

*A one-page check to run before any live demo that touches more than one system. It forces the question that causes the most confusion in the room: where does the user normally start, and where will the demo start instead? Those are rarely the same answer, and the gap is invisible until someone asks "where do I click first?" out loud, mid-demo, in front of the person you were trying to reassure.*

**How to use it:** Fill this in before you open anything on screen, not during the demo. Five minutes with this template catches a mismatch that no amount of slide polish will.

## The Template

```text
[System A] <--- Connection 1 ---> [System B] <--- Connection 2 ---> [System C]

Connection 1: owned by [team/role]. Tested live in this demo? [Y/N]
Connection 2: owned by [team/role]. Tested live in this demo? [Y/N]
```

| Before the demo | Fill it in |
|---|---|
| Where does the user normally start? | |
| Where will we start today? | |
| What will we see if it works? | |
| What won't this prove? | |
| Who owns the next test? | |

**Say this before anyone clicks:** "You normally start in [system]. Today we start [earlier/later], in [system]. Here's what you'll see, what it proves, and who owns the part we're not showing."

## Example (filled in)

*Fictional scenario: a company still updates customer records in its legacy database while it moves to a new platform. The CRM passes billing details to the finance app and receives payment status back.*

```text
[Legacy database] <--- A ---> [CRM] <--- B ---> [Finance app]

A  Customer team owns it. Not tested in this demo.
B  Implementation team owns it. Shown live in staging.
```

| Before the demo | Fill it in |
|---|---|
| Where does the user normally start? | The legacy database. |
| Where will we start today? | In the CRM, using a fictional customer's test invoice. |
| What will we see if it works? | The invoice appears in Finance. When it's marked paid there, the matching invoice in the CRM shows as paid. |
| What won't this prove? | That the invoice can start in the legacy database or that the payment update reaches it. |
| Who owns the next test? | The customer team verifies its connection in staging. Then both teams trace one test invoice through all three systems and back. |

**Say this before anyone clicks:** "You normally start in the legacy database. Today we start one step later, in the CRM. Here's what you'll see, what it proves, and who owns the part we're not showing."

## Writing Rules

1. **Draw it before the demo, not during.** A diagram sketched live, in response to a confused question, reads as improvisation even when the explanation is correct. The same diagram shown before anyone clicks reads as preparation.
2. **Name who owns each connection, not just what it does.** "The customer team owns it" tells the room who to ask when something looks wrong. "It syncs nightly" doesn't.
3. **Say what the demo won't prove, out loud, before it starts.** Silence on this point gets filled in by the audience, usually with more confidence in the untested path than it deserves.
4. **Mark the untested connection on the diagram itself**, not only in your own notes. A dotted line the client can see is a boundary. A boundary you're keeping in your head is a surprise waiting to happen.
5. **Confirm the starting screen is the same one the client is picturing.** The single most common cause of a demo going sideways isn't a bug. It's two people watching the same thing and expecting different things to happen next.

## Why This Format Works

- **It separates "what we're showing" from "what's actually true," which a live system doesn't do on its own.** A demo environment can make an untested connection look exactly as solid as a tested one. The table forces the distinction onto paper before the system gets a chance to blur it.
- **It gives the client a role, not just a seat.** "Who owns the next test" turns a passive audience member into the person who verifies the one piece you couldn't show them, which is a better outcome for everyone than leaving that piece unaddressed.
- **It's reusable across a demo of any size**, from a two-system handoff to a longer chain, because the questions don't change with the number of boxes.

See also: [Explaining OAuth Flows to a Non-Technical Audience](../docs/26-oauth-flows-plain-english.md) for the companion skill of translating a technical flow for a nontechnical audience, and [Partner Integration Intake](../docs/16-partner-integration-intake.md) for confirming ownership before a project starts, not just before a demo.
