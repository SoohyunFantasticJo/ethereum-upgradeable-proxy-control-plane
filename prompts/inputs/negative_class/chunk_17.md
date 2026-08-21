# PBS False-Negative Audit - Chunk 17 / 20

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
| SELF_SERVICE | the caller acts only on the caller's own assets or position |
| PUBLIC_UNGATED | no caller access-control check is present |
| INTERNAL | internal / private |
| NOT_IN_SOURCE | the target function cannot be found in the source |
| INCONCLUSIVE | the verdict cannot be determined |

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

---


## F081

- proxy: `0x828c71bc1d7a34f32ffa624240633b6b7272c3d6`
- impl: `0x431ceb4ec80752304e7f19e72eb599074cf5a202`
- domain: Pause / **target function: `pause`**

### Definitions of function `pause` (3 contracts)

**IInboxBase** (interface, `src/bridge/IInboxBase.sol`)  ← LEAF

```solidity
function pause() external;
```

(declaration only)

**IRollupAdmin** (interface, `src/rollup/IRollupAdmin.sol`)

```solidity
function pause() external;
```

(declaration only)

**RollupAdminLogic** (contract, `src/rollup/RollupAdminLogic.sol`)  ← LEAF

```solidity
function pause() external override 
```

modifier: `[]`

body:
```solidity
{ _pause(); emit OwnerFunctionCalled(3); }
```


---

## F082

- proxy: `0xf52834404a51f5af1cdbeedaa95b60c8b2187ba0`
- impl: `0xc3d127c37957492955c11e15ccf1d2f20010230f`
- domain: Pause / **target function: `unpause`**

### Definitions of function `unpause` (1 contracts)

**IdleCDO** (contract, `contracts/IdleCDO.sol`)

```solidity
function unpause() external 
```

modifier: `[]`

body:
```solidity
{ _checkOnlyOwnerOrGuardian(); _unpause(); }
```


---

## F083

- proxy: `0x8ae82c0fecf6bd5ff05c24c5a5121fdbe1604ff2`
- impl: `0x045c05589ff983ef5db8d8ab1589ad42ebd215d1`
- domain: Pause / **target function: `setPaused`**

### Definitions of function `setPaused` (1 contracts)

**ERC20SwapEscrowV2UUPS** (contract, `xUUUUUUUUUUUUUUUUPSERC20Escrow.sol`)  ← LEAF

```solidity
function setPaused(bool _paused) external onlyAdminOrOwner 
```

modifier: `['onlyAdminOrOwner']`

body:
```solidity
{ paused = _paused; emit PauseStatusChanged(_paused); }
```

**modifier `onlyAdminOrOwner`:**
```solidity
{ _checkRolesOrOwner(ADMIN_ROLE); _; }
```

→ `_checkRolesOrOwner()`:
```solidity
{ /// @solidity memory-safe-assembly assembly { // Compute the role slot. mstore(0x0c, _ROLE_SLOT_SEED) mstore(0x00, caller()) // Load the stored value, and if the `and` intersection // of the value a
```


---

## F084

- proxy: `0xf0b5b6126ec7ec4b12e52ce184a47d59bba752b0`
- impl: `0xb668497be5b320791099b740b5f6a75bce3ee306`
- domain: Pause / **target function: `unpause`**

### Definitions of function `unpause` (1 contracts)

**BasePool** (contract, `src/staking/BasePool.sol`)

```solidity
function unpause() external onlyDao 
```

modifier: `['onlyDao']`

body:
```solidity
{ _unpause(); }
```

**modifier `onlyDao`:**
```solidity
{ _onlyDao(); _; }
```

→ `_onlyDao()`:
```solidity
{ if (msg.sender != dao) revert Errors.PermissionDenied(); }
```


---

## F085

- proxy: `0x68592c5c98c4f4a8a4bc6da2121e65da3d1c0917`
- impl: `0x4b2bb29d769b0d2150ea65c6286ee421b338c28e`
- domain: Pause / **target function: `unpause`**

### Definitions of function `unpause` (1 contracts)

**Pausable** (contract, `src/v1/Pausable.sol`)

```solidity
function unpause() external onlyPauser 
```

modifier: `['onlyPauser']`

body:
```solidity
{ paused = false; emit Unpause(); }
```

**modifier `onlyPauser`:**
```solidity
{ require(msg.sender == pauser, "Pausable: caller is not the pauser"); _; }
```


---
