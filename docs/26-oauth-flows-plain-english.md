# Explaining OAuth Flows to a Non-Technical Audience

*A plain-language diagram for the two OAuth flows a human user actually encounters, and the one line worth adding whenever the conversation turns to how an automated integration signs in instead.*

## Why This Page Exists

The flow-selection table in the [Security Playbook](03-integrator-security-playbook.md) is built for the person configuring an integration: Client Credentials, JWT Bearer, Authorization Code. It is accurate, and it is also the wrong thing to hand a client admin, a project manager, or a support rep who just asked "what actually happens when I click Allow?" This page is the one to forward, project, or paste into that conversation instead.

## The Diagram

![Two diagrams. The first shows the Authorization Code flow: open the app, log in and approve, Salesforce issues a token, the app gets to work. The second shows the Refresh Token flow: the token times out, the app quietly asks for a new one, the user stays signed in.](assets/oauth-human-flows.svg)

Two flows, not nine. The full OAuth catalogue, Client Credentials, JWT Bearer, SAML Bearer, Username-Password, Device, Token Exchange, and more, exists to answer "how should this system connect." Only two of those flows involve a moment a person actually sees, and this diagram is only about that moment.

## What Each Flow Means Once You Drop the Jargon

**Authorization Code Flow, the first time:** the user opens the app, logs in with their own Salesforce credentials, and approves what the app is asking for. Salesforce never gives the app the password, it hands back a token instead, a credential the app can use on the user's behalf without ever having seen the login itself.

**Refresh Token Flow, every time after:** tokens expire on purpose, usually within a few hours, so a stolen one goes stale fast. Instead of asking the user to log in again, the app uses a separate, longer-lived refresh token to quietly request a new one. The user never sees it happen.

## What This Page Deliberately Leaves Out

There used to be a third flow a person could see, User-Agent (Implicit), which handed a token straight back in the browser's address bar. It is being retired fleet-wide for exactly that reason, see [Retiring the OAuth Implicit Flow](12-retiring-oauth-implicit-flow.md), so it is left off a diagram meant to describe how sign-in works going forward.

Everything else in the catalogue, Client Credentials included, runs with no person in the loop at all. There is no login screen to simplify, so those flows do not belong on this page; they belong in the [Security Playbook's flow-selection table](03-integrator-security-playbook.md#oauth-flow-selection-general-guidance) and the [API-Only Integration User setup](04-api-only-user-setup.md) instead.

## The One Line Worth Adding When the Conversation Turns to Server-to-Server

Client Credentials earns its spot in that other table because it is the simplest flow to stand up: no redirect, no refresh token, just a client ID and secret exchanged for an access token. That simplicity is exactly what makes it easy to under-scope. There is no per-request consent screen standing between the integration and the data, so every call it makes runs as one user, the run-as user set on the external app, for as long as the integration exists.

The security question was never "did we pick the right flow." It is "what can that one user see and touch." Scope that user the same deliberate way you would scope any other integrator, see [Profile](04-api-only-user-setup.md#profile) and [Permission Set](04-api-only-user-setup.md#permission-set) in the API-Only Integration User doc, before calling the setup finished.

## Using This Page

Forward it directly, or drop the diagram into a status update or onboarding email, when the question is coming from someone who needs the concept, not the vocabulary. Keep the full flow-selection table in the Security Playbook for whoever is actually configuring the integration.
