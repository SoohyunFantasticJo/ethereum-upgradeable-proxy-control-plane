# PBS Owner-Gating Classification - Chunk 02 / 20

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


## I006

- proxy: `0x7e6e3efc9a69b06646a7227ddce396173129c98c` (Transparent)
- impl: `0x8ccd28b05cfc3d9082aaed8724753949b3531da3`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `Core`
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
operational owner:   0x98c62fa23d7dfa04d12ec05e51d268eeefd47eed
upgrade controller:  0x98c62fa23d7dfa04d12ec05e51d268eeefd47eed
resolution path:     admin:0x954f62be3d3d74c3cc974610ca253e8eba6ae8ae -> owner:0x98c62fa23d7dfa04d12ec05e51d268eeefd47eed
resolution status:   ok_via_proxyadmin
```

---

## I007

- proxy: `0xada8bd41d5a5969a9797446425ae086cb9c506d9` (UUPS)
- impl: `0xf273008dd34e21039dcc23b7d1a4235d57ff9aa0`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `PrizeVault`
- canonical signature: `transferOwnership(address)`
- snapshot block: 25667385

### Contracts defining function `transferOwnership` (2)

**Ownable2StepUpgradeable** (contract, `@openzeppelin/contracts-upgradeable/access/Ownable2StepUpgradeable.sol`)

- inherits: `['Initializable', 'OwnableUpgradeable']`

```solidity
function transferOwnership(address newOwner) public virtual override onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ _pendingOwner = newOwner; emit OwnershipTransferStarted(owner(), newOwner); }
```

**Definition of modifier `onlyOwner`:**
```solidity
{ _checkOwner(); _; }
```

→ `_checkOwner()`:
```solidity
{ require(owner() == _msgSender(), "Ownable: caller is not the owner"); }
```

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
operational owner:   0xa45d808eafde8b8e6b6b078fd246e28ad13030e8
upgrade controller:  0xa45d808eafde8b8e6b6b078fd246e28ad13030e8
resolution path:     owner:0xa45d808eafde8b8e6b6b078fd246e28ad13030e8
resolution status:   ok_uups_onlyowner
UUPS _authorizeUpgrade: ONLY_OWNER
```

---

## I008

- proxy: `0xff7c59e2b5e2b08731b7cd6d61f0155957875dc7` (UUPS)
- impl: `0x61b35af29c4430d9813690e339e9b61907badbc1`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `DXNPotUUPS_V2`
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
operational owner:   0x26101b3ba6d52895ab38fd9423c0805f2de917e9
upgrade controller:  0x26101b3ba6d52895ab38fd9423c0805f2de917e9
resolution path:     owner:0x26101b3ba6d52895ab38fd9423c0805f2de917e9
resolution status:   ok_uups_onlyowner
UUPS _authorizeUpgrade: ONLY_OWNER
```

---

## I009

- proxy: `0xfbccac20483da7c53bc95ec3e1ac4d26b5860b7a` (UUPS)
- impl: `0x47eae746d7582dad692b806fdca59da6fc6a7194`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `NttManager`
- canonical signature: `transferOwnership(address)`
- snapshot block: 25667385

### Contracts defining function `transferOwnership` (2)

**ManagerBase** (contract, `src/NttManager/ManagerBase.sol`)

- inherits: `['IManagerBase', 'TransceiverRegistry', 'PausableOwnable', 'ReentrancyGuardUpgradeable', 'Implementation']`

```solidity
function transferOwnership(address newOwner) public override onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ super.transferOwnership(newOwner); // loop through all the registered transceivers and set the new owner of each transceiver to the newOwner address[] storage _registeredTransceivers = _getRegisteredTransceiversStorage(); _checkRegisteredTransceiversInvariants(); for (uint256 i = 0; i < _registere
```

**Definition of modifier `onlyOwner`:**
```solidity
{ _checkOwner(); _; }
```

→ `_checkOwner()`:
```solidity
{ if (owner() != _msgSender()) { revert OwnableUnauthorizedAccount(_msgSender()); } }
```

**OwnableUpgradeable** (contract, `src/libraries/external/OwnableUpgradeable.sol`)

- inherits: `['Initializable', 'ContextUpgradeable', 'IOwnableUpgradeable']`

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
operational owner:   0xe0c92040af6615536cd2e870b0355fb601b865fb
upgrade controller:  nan
resolution path:     nan
resolution status:   uups_not_owner_authorized:not_found
UUPS _authorizeUpgrade: NOT_FOUND
```

---

## I010

- proxy: `0x0220b1ea1b56ece8e2b62c8965659f0a621e9ebd` (Transparent)
- impl: `0x0e50f686ce9cc8ec59dbe42f0e957716e2cec079`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `HypXERC20Lockbox`
- canonical signature: `transferOwnership(address)`
- snapshot block: 25667385

### Contracts defining function `transferOwnership` (1)

**OwnableUpgradeable** (contract, `../node_modules/@openzeppelin/contracts-upgradeable/access/OwnableUpgradeable.sol`)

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
operational owner:   0xd1e6626310fd54eceb5b9a51da2ec329d6d4b68a
upgrade controller:  0xd1e6626310fd54eceb5b9a51da2ec329d6d4b68a
resolution path:     admin:0x4f4671ce69c9af15e33eb7cf6d1358d1b39af3bf -> owner:0xd1e6626310fd54eceb5b9a51da2ec329d6d4b68a
resolution status:   ok_via_proxyadmin
```

---
