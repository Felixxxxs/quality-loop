# Adapter `ux-flow`

A sequence of screens or steps a user walks through with inputs, states, errors and exits: onboarding, checkout, sign-up, an in-app paywall flow, a support flow. Variants: `onboarding`, `checkout`, `signup`, `in-app-paywall`, `support`.

## recognition

Numbered steps or a diagram; each step with what the user sees, enters and where it leads; error and empty states; a defined end state. A single page without steps is `html`; a procedure for staff is a `process`.

## probe_scope

The first two steps with their microcopy (titles, labels, buttons, error messages) plus a step map (step, goal, exit) for the whole flow.

## dimensions

| Id | Dimension | Checks (PASS when …) | Pass looks like | Fail looks like |
|---|---|---|---|---|
| U1 | **Task success** (`constraint`) | U1.1 every step has a goal, a state and at least one exit · U1.2 the shortest path to done is stated and reachable · U1.3 no dead end: every state has a next action or a way back | | a verification step with no "resend" and no back |
| U2 | **Steps to the goal** | U2.1 the number of steps is within the brief's band · U2.2 each step asks only what it needs now; the rest is deferred or defaulted · U2.3 progress is visible where the flow has more than three steps | | asking for the company size before showing any value |
| U3 | **Error states and recovery** | U3.1 every input has an error state that says what to do next · U3.2 the way back keeps what was entered · U3.3 an interrupted flow can be resumed | "Diese E-Mail-Adresse ist schon registriert. Anmelden oder Passwort zurücksetzen?" | "Fehler 400" |
| U4 | **Microcopy** | U4.1 buttons name the outcome, not the mechanism · U4.2 labels use the user's words from the knowledge base, no internal jargon · U4.3 terms are consistent across steps | "Pilot starten" | "Submit" / "Absenden" |
| U5 | **Consistency and trust** | U5.1 the same patterns and terms on every step · U5.2 price, commitment and what happens next are shown before the step that commits · U5.3 every permission or data request says why | | the price appears only on the confirmation screen |
| U6 | **Claims and conditions** (`constraint`) | U6.1 every price, condition and legal line is in the ground truth | | |

## hard_checks

Seed (`catalog/seeds/ux-flow.toml`): `regex_count` steps (`^#{1,3}\s*(Step|Schritt)\b`) within band · `required` per step markers (goal, state, exit) when the flow is written in the template · `placeholders` · `claims` · `banned` · `html` rules when a prototype is handed in.

## persona_protocol

Relation `uses`: the persona walks the flow with the task on its card, on its device. Per step: what I see, what I do, friction 1 to 3 with the reason, the step at which I would abandon and why; time and step count; done-when against the card. Then intent (would I complete this today), would_act, value_clear, blocker, objections with the step as location, keep-list. Done-when templates: "account created and first value seen", "plan chosen and payment started", "abandoned at step n because …".

## components

Steps are the default decomposition; component question "would you continue from here, and what would you do". A prototype in HTML uses the `html` decomposition per screen.

## execution

`static`; optional HTML prototype rendered with `render.mjs` (then the `html` rendering rules apply).

## generator_angles

`shortest-path`, `guided` (a wizard with progress), `progressive` (ask later, default now), `value-first` (show the result before the ask), `expert` (one dense screen for returning users). Vocabulary: one decision per screen; defaults; inline validation; outcome-named buttons; a back path that keeps data; price and commitment before the commit; permissions with reasons; empty and error states written first.

## rendering

Optional through an HTML prototype.

## library_seed

Dimensions above; archetype `user` (lead), `budget` (for checkout and paywall flows), `technical` (for sign-up with integrations).

## tier2_defaults

`Legal` (consent, price display, terms), `Product owner` (what exists versus roadmap), `Design` (pattern library compliance).
