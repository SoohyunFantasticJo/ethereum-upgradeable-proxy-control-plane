# PBS Owner-Gating Classification - Chunk 05 / 20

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
- If a function has multiple modifiers, inspect all of them.
  If any modifier resolves to an owner comparison, assign CONFIRMED_OWNER_GATED.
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
| INCONCLUSIVE | the verdict cannot be determined |

Compare the two addresses in the supplied RPC results.

## Output format

For each record, respond in exactly the following format.
**Copy the contract and modifier names exactly from the supplied data.**
The copied fields are used for integrity checks; a record is invalid if they are incorrect.

```
I003 | CONFIRMED_OWNER_GATED | SAME_ADDRESS | h | contract=OssifiableProxy | modifier=onlyOwner | onlyOwner delegates to _checkOwner, which compares owner()
```

Field order:
`impl_id | gating_class | address_verdict | confidence(h/m/l) | contract=X | modifier=Y | reason`

Use `modifier=none` when no modifier is present. Join multiple modifiers with commas.
Output exactly 5 lines in this format and no additional explanation.

---


## I021

- proxy: `0x6337c3e9c04a0fc81e8cf689029efad88d67fe2d` (UUPS)
- impl: `0x428997143a05a5b36b960f7d010b504e139fb21d`
- domain: Mint_Burn / **target function: `updateMinter`**
- etherscan contract name: `PLURIToken`
- canonical signature: `updateMinter(address)`
- snapshot block: 25667385

### Contracts defining function `updateMinter` (1)

**PLURIToken** (contract, `pluri (1).sol`)  <- LEAF (candidate final override)

- inherits: `['Initializable', 'ERC20Upgradeable', 'OwnableUpgradeable', 'UUPSUpgradeable']`

```solidity
function updateMinter(address minter) external onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ activeMinter = minter; emit MinterUpdated(minter); }
```

**Definition of modifier `onlyOwner`:**
```solidity
{ _checkOwner(); _; }
```

→ `_checkOwner()`:
```solidity
{ if (owner() != _msgSender()) { revert OwnableUnauthorizedAccount(_msgSender()); } }
```

### RPC query results

```
operational owner:   0xa33318e23cfd352668b3e903d01a7783db76b116
upgrade controller:  0xa33318e23cfd352668b3e903d01a7783db76b116
resolution path:     owner:0xa33318e23cfd352668b3e903d01a7783db76b116
resolution status:   ok_uups_onlyowner
UUPS _authorizeUpgrade: ONLY_OWNER
```

---

## I022

- proxy: `0x37f3855ef805739189cc2dd9f1435a6cd8af87ce` (UUPS)
- impl: `0x195e970a68e14ebe8d27cdf92286443cd8122eb2`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `Balance`
- canonical signature: `transferOwnership(address)`
- snapshot block: 25667385

### Contracts defining function `transferOwnership` (1)

**OwnableUpgradeable** (contract, `lib/openzeppelin-contracts-upgradeable/contracts/access/OwnableUpgradeable.sol`)

- inherits: `['Initializable', 'ContextUpgradeable']`

```solidity
function transferOwnership(address newOwner) public virtual onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ require(newOwner != address(0), "Ownable: new owner is the zero address"); _transferOwnership(newOwner); }
```

**Definition of modifier `onlyOwner`:**
```solidity
{ _checkOwner(); _; }
```

→ `_checkOwner()`:
```solidity
{ require(owner() == _msgSender(), "Ownable: caller is not the owner"); }
```

### RPC query results

```
operational owner:   0xea00a483b4cfc4b31977bd02eadaef0964a3c85c
upgrade controller:  0xea00a483b4cfc4b31977bd02eadaef0964a3c85c
resolution path:     owner:0xea00a483b4cfc4b31977bd02eadaef0964a3c85c
resolution status:   ok_uups_onlyowner
UUPS _authorizeUpgrade: ONLY_OWNER
```

---

## I023

- proxy: `0x8d0802559775c70fb505f22988a4fd4a4f6d3b62` (Transparent)
- impl: `0x1f8a8d723c2b4038866286aec8c52b44214ffc8f`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `EigenLayer`
- canonical signature: `transferOwnership(address)`
- snapshot block: 25667385

### Contracts defining function `transferOwnership` (1)

**OwnableUpgradeable** (contract, `@openzeppelin/contracts-upgradeable/access/OwnableUpgradeable.sol`)

- inherits: `['Initializable', 'ContextUpgradeable']`

```solidity
function transferOwnership(address newOwner) public virtual onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ require(newOwner != address(0), "Ownable: new owner is the zero address"); _transferOwnership(newOwner); }
```

**Definition of modifier `onlyOwner`:**
```solidity
{ _checkOwner(); _; }
```

→ `_checkOwner()`:
```solidity
{ require(owner() == _msgSender(), "Ownable: caller is not the owner"); }
```

### RPC query results

```
operational owner:   0xfc905d4b37c9d97b1d172906208e5b09f02277c2
upgrade controller:  0xfc905d4b37c9d97b1d172906208e5b09f02277c2
resolution path:     admin:0x4412c43172c57ff5711916c3b491a290a81b0ced -> owner:0xfc905d4b37c9d97b1d172906208e5b09f02277c2
resolution status:   ok_via_proxyadmin
```

---

## I024

- proxy: `0x2f40a0dbd2160db9c582c608b710247fafe58c4c` (Transparent)
- impl: `0x0ce62a94dbc2335b227496b61e853880c5dbcd67`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `stakingManagerV1`
- canonical signature: `transferOwnership(address)`
- snapshot block: 25667385

### Contracts defining function `transferOwnership` (1)

**OwnableUpgradeable** (contract, `@openzeppelin/contracts-upgradeable/access/OwnableUpgradeable.sol`)

- inherits: `['Initializable', 'ContextUpgradeable']`

```solidity
function transferOwnership(address newOwner) public virtual onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ require(newOwner != address(0), "Ownable: new owner is the zero address"); _transferOwnership(newOwner); }
```

**Definition of modifier `onlyOwner`:**
```solidity
{ _checkOwner(); _; }
```

→ `_checkOwner()`:
```solidity
{ require(owner() == _msgSender(), "Ownable: caller is not the owner"); }
```

### RPC query results

```
operational owner:   0x296d9eb6fd879f94b94188ab7682402b20417b20
upgrade controller:  0x296d9eb6fd879f94b94188ab7682402b20417b20
resolution path:     admin:0x7abdf41e0834b544daf51768f75cc2adda71904d -> owner:0x296d9eb6fd879f94b94188ab7682402b20417b20
resolution status:   ok_via_proxyadmin
```

---

## I025

- proxy: `0x87cf56f5888705bcbed82462a26e602306852e8b` (UUPS)
- impl: `0x73c76a8a6b1d49377d85d4adf213b28b069cf16e`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `BubbleStaking`
- canonical signature: `transferOwnership(address)`
- snapshot block: 25667385

### Contracts defining function `transferOwnership` (1)

**OwnableUpgradeable** (contract, `@openzeppelin/contracts-upgradeable/access/OwnableUpgradeable.sol`)

- inherits: `['Initializable', 'ContextUpgradeable']`

```solidity
function transferOwnership(address newOwner) public virtual onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ if (newOwner == address(0)) { revert OwnableInvalidOwner(address(0)); } _transferOwnership(newOwner); }
```

**Definition of modifier `onlyOwner`:**
```solidity
{ _checkOwner(); _; }
```

→ `_checkOwner()`:
```solidity
{ if (owner() != _msgSender()) { revert OwnableUnauthorizedAccount(_msgSender()); } }
```

### RPC query results

```
operational owner:   0x9742702192a5292d3001dad58a58f426c954ea2a
upgrade controller:  0x9742702192a5292d3001dad58a58f426c954ea2a
resolution path:     owner:0x9742702192a5292d3001dad58a58f426c954ea2a
resolution status:   ok_uups_onlyowner
UUPS _authorizeUpgrade: ONLY_OWNER
```

---
