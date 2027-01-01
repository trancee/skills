# Friction signatures

The gate is the same failure at least 3 times in at least 2 sessions. A detector gives only a lead; read the source.

| Signature | Detector | Confirm that | False positive |
|---|---|---|---|
| `user_frustration` | corrective phrase/all-caps human | agent behavior corrected | quote/external frustration |
| `user_interrupt` | assistant `stopReason:aborted` | unhelpful/unsafe path stopped | network/intentional stop |
| `repeated_tool_error` | 3rd, 5th or 8th error of one tool before a success | approach or missing prerequisite did not change | unrelated invocations |
| `plan_reversal` | reversal within 2 human turns after a plan | approved plan diverged | requirement changed |
| `hook_block` | error says hook/deny/block/approval | policy should be anticipated/handled | correct policy |
| `repeated_edit` | 3rd, 5th or 8th edit of one path in a session | the root cause was missed | legitimate staged migration |
| `claimed_done_no_verify` | done phrase after a human turn, without a verifier | changed behavior required proof | writing/research/unknown verifier/quote |

Clusters are ranked by `(signature, target)`. The score orders the review and says nothing about confidence.

## Write the rule

Use it only for a recurring decision that the agent controls:

`WHEN <condition>: MUST <replacement>; NEVER <failure> [because <risk>]`

Put it where the decision is made, and delete text that contradicts it. Reject a rule that fits only one session, contains incidental names or paths, is generic advice, repeats a stronger rule, hides a symptom, or invents a user preference.

After a fix, count events later than the exact `fixedAt`. One means inspect. Two independent ones mean review, never an automatic edit.
