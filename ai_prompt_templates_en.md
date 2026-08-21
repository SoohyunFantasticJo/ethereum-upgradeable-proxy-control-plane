# Prompt-Assisted Audit Templates

Model label displayed by the service: Opus 5
Artifact language: English translation of the original prompt materials
Chunk size: 5 records

The English text below is a translation prepared for international review. The original model runs were not repeated after translation. Structured labels, identifiers, copied fields, counts, and verdicts are unchanged; exact lexical or generative rerun equivalence is not claimed.

---

# ABI Difference Classification - Chunk 01 / 20

Classify each of the following 5 records individually.

## Classification criteria

| Class | Condition |
|---|---|
| NO_CHANGE | removed = 0 and added = 0 |
| ADDITION_ONLY | removed = 0 and added >= 1 |
| FUNCTION_REMOVED | at least one function name disappears entirely and added = 0 |
| SIGNATURE_CHANGED | the function name remains but parameters change, no function name disappears, and added = 0 |
| MIXED_ADD_REMOVE | removals and additions are both present |
| INCONCLUSIVE | classification is not possible, for example because an ABI is unavailable |

**Precedence rule:** If both removals and additions are present, always assign MIXED_ADD_REMOVE.
Even when a function name disappears, do not assign FUNCTION_REMOVED if any addition is present.

## Output format

For each record, respond in exactly the following format.
**Copy n_removed and n_added exactly from the supplied data.**
They are used for integrity checks; a record is invalid if either value is copied incorrectly.

```
T0001 | MIXED_ADD_REMOVE | h | n_removed=11 | n_added=20 | 11 removals and 20 additions coexist
```

Field order: `transition_id | class | confidence(h/m/l) | n_removed=N | n_added=N | reason`

Output exactly 5 lines in this format and no additional explanation.

---

# PBS Owner-Gating Classification - Chunk 01 / 20

Classify each of the following 5 records individually.

## Decision 1: gating class

| Class | Condition |
|---|---|
| CONFIRMED_OWNER_GATED | the modifier or delegated check ultimately resolves to owner() or an _owner/owner state-variable comparison |
| OTHER_ROLE_GATED | role-based authorization such as onlyRole or hasRole |
| CUSTOM_GATE | a condition that is neither owner-based nor role-based, such as an admin-slot comparison or balance check |
| PUBLIC_OR_SELF_SERVICE | no gate is present, or the function is internal/private or self-service |
| WRONG_FUNCTION | the target function is absent from the source |
| WRONG_OVERRIDE | a base implementation rather than the final override was selected |
| INCONCLUSIVE | the modifier definition or other required evidence cannot be found |

**Important**
- If a function has multiple modifiers, inspect all of them. If any modifier resolves to an owner comparison, assign CONFIRMED_OWNER_GATED.
- Do not classify from a name such as `_checkOwner` alone; follow the delegated body.
- A direct state-variable comparison such as `require(msg.sender == owner)` is owner gating.
- An interface declaration without an implementation body is not an implementation.

## Decision 2: address agreement

| Class | Condition |
|---|---|
| SAME_ADDRESS | operational owner == upgrade controller |
| DIFFERENT_ADDRESS | the two addresses differ |
| UPGRADE_CONTROLLER_UNRESOLVED | the upgrade controller is unresolved |
| OPERATIONAL_OWNER_UNRESOLVED | the operational owner is unresolved |
| NOT_OWNER_AUTHORIZED_UUPS | the record is UUPS but `_authorizeUpgrade` is not onlyOwner-authorized |
| INCONCLUSIVE | the address verdict cannot be determined |

Compare the two addresses in the supplied RPC results.

## Output format

For each record, respond in exactly the following format.
**Copy the contract and modifier names exactly from the supplied data.**
They are used for integrity checks; a record is invalid if either field is copied incorrectly.

```
I003 | CONFIRMED_OWNER_GATED | SAME_ADDRESS | h | contract=OssifiableProxy | modifier=onlyOwner | onlyOwner delegates to _checkOwner, which compares owner()
```

Field order:
`impl_id | gating_class | address_verdict | confidence(h/m/l) | contract=X | modifier=Y | reason`

Use `modifier=none` when no modifier is present. Join multiple modifiers with commas.
Output exactly 5 lines in this format and no additional explanation.

---

# PBS False-Negative Audit - Chunk 01 / 20

Classify each of the following 5 records individually.

These functions were classified by the automated pipeline as **not owner-gated**.
The objective is to identify records that were actually owner-gated but missed by the pipeline.
The automated classification is withheld.

## Classification criteria

| Class | Condition |
|---|---|
| OWNER_GATED | the modifier or function body ultimately resolves to owner(), _owner, or an owner state-variable comparison |
| ROLE_GATED | role-based authorization such as onlyRole or hasRole |
| MSGSENDER_SPECIFIC | msg.sender is compared with a specific non-owner address or mapping |
| SELF_SERVICE | the caller acts only on the caller's own assets or position, for example burning the caller's own tokens |
| PUBLIC_UNGATED | no caller access-control check is present |
| INTERNAL | the function is internal or private |
| NOT_IN_SOURCE | the target function cannot be found in the source |
| INCONCLUSIVE | the available evidence is insufficient |

**Important**
- `require(msg.sender == owner)` is OWNER_GATED.
- `require(msg.sender == someOtherAddress)` is MSGSENDER_SPECIFIC.
- `_burn(msg.sender, amount)` is SELF_SERVICE when it affects only the caller's assets.
- Inspect all modifiers when several are attached.
- Follow helper definitions such as `_checkOwner()`.

## Output format

```
F001 | OWNER_GATED | h | contract=MyToken | evidence=require(msg.sender == owner) | direct comparison with the owner state variable
```

Fields: `fp_id | class | confidence(h/m/l) | contract=X | evidence=key code | reason`

Copy the `contract=` name exactly from the supplied data.
Output exactly 5 lines in this format and no additional explanation.
