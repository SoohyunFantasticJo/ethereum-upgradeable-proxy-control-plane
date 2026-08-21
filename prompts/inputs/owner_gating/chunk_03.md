# PBS Owner-Gating Classification - Chunk 03 / 20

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


## I011

- proxy: `0x32b2a50a93ce946fb447ea5cff37e3571e2ab8e0` (UUPS)
- impl: `0x9cadd64555e5eb74437bb54ec652b7cd85739e12`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `WrappedTokenScaled`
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
operational owner:   0x0e4e519691021d930072ff13c503a50626e31a8e
upgrade controller:  nan
resolution path:     nan
resolution status:   uups_not_owner_authorized:role_or_custom
UUPS _authorizeUpgrade: ROLE_OR_CUSTOM
```

---

## I012

- proxy: `0x294258fa3e2905f38c7a605fd37ff18985a89d4a` (Transparent)
- impl: `0x322d01a9c7d89df29d1d9adcdc7f56fe92ba4115`
- domain: Fee_Parameter / **target function: `setParameterAllowedValueBatch`**
- etherscan contract name: `AgentVaultManagerOFT`
- canonical signature: `setParameterAllowedValueBatch(address[],bytes4[],uint256[],bytes32[],bool[])`
- snapshot block: 25667385

### Contracts defining function `setParameterAllowedValueBatch` (1)

**AgentVaultManagerBase** (contract, `src/agentVaultManager/AgentVaultManagerBase.sol`)

- inherits: `['TimelockControllerUpgradeable', 'Ownable2StepUpgradeable']`

```solidity
function setParameterAllowedValueBatch( address[] calldata _targets, bytes4[] calldata _selectors, uint256[] calldata _paramIndexes, bytes32[] calldata _values, bool[] calldata _allowed ) external onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ if ( _targets.length != _selectors.length || _selectors.length != _paramIndexes.length || _paramIndexes.length != _values.length || _values.length != _allowed.length ) { revert ArrayLengthMismatch(); } for (uint256 i = 0; i < _targets.length; i++) { _setParameterAllowedValue( _targets[i], _selecto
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
operational owner:   0x9089ef7b48f3cdaec62ce83e05db15cce1dbee7d
upgrade controller:  0x9089ef7b48f3cdaec62ce83e05db15cce1dbee7d
resolution path:     admin:0x0d8606c97a71fd79b8f9daabcd9f842dca494377 -> owner:0x9089ef7b48f3cdaec62ce83e05db15cce1dbee7d
resolution status:   ok_via_proxyadmin
```

---

## I013

- proxy: `0x8f051ca72a3440d83b18e71c3e59676203ab8f91` (Transparent)
- impl: `0xd5390300c5db71f80d46f0fa9983fc72d4d1e3da`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `KATOFTUpgradeable`
- canonical signature: `transferOwnership(address)`
- snapshot block: 25667385

### Contracts defining function `transferOwnership` (2)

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

**Ownable** (contract, `@openzeppelin/contracts/access/Ownable.sol`)

- inherits: `['Context']`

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
operational owner:   0xd0673f989bc3ba9314d0aaf28bfc84e99b7898cc
upgrade controller:  0xd0673f989bc3ba9314d0aaf28bfc84e99b7898cc
resolution path:     admin:0xeb8f9227f5e6012fd4e0d52461a6cd0226a0275f -> owner:0xd0673f989bc3ba9314d0aaf28bfc84e99b7898cc
resolution status:   ok_via_proxyadmin
```

---

## I014

- proxy: `0x95a4492f028aa1fd432ea71146b433e7b4446611` (Transparent)
- impl: `0xc3b6c116b7a37373dfe37fb77b8cfbfc89fc8358`
- domain: Ownership_Role / **target function: `setAdminAddress`**
- etherscan contract name: `GovernanceTokenV2`
- canonical signature: `setAdminAddress(address)`
- snapshot block: 25667385

### Contracts defining function `setAdminAddress` (1)

**GovernanceTokenV2** (contract, `contracts/rewards/GovernanceTokenV2.sol`)  <- LEAF (candidate final override)

- inherits: `['Initializable', 'OwnableUpgradeSafe', 'ERC20UpgradeSafe', 'ITimeLocked']`

```solidity
function setAdminAddress(address adminAddress) public onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ require(adminAddress != address(0), "INVALID_ADMIN"); proxyAdmin = adminAddress; emit AdminChanged(adminAddress); }
```

**Definition of modifier `onlyOwner`:**
```solidity
{ require(_owner == _msgSender(), "Ownable: caller is not the owner"); _; }
```

→ `_msgSender()`:
```solidity
{ return msg.sender; }
```

### RPC query results

```
operational owner:   0xc5d9c6a52f0d9e43598f6e9c675938438276beef
upgrade controller:  0xc5d9c6a52f0d9e43598f6e9c675938438276beef
resolution path:     admin:0x3dea1f053ab24b0c5b0c663b1c07b6b702e973d9 -> owner:0xc5d9c6a52f0d9e43598f6e9c675938438276beef
resolution status:   ok_via_proxyadmin
```

---

## I015

- proxy: `0xcc069839654d10ebe29229a9f44bbb0a8056b28d` (Transparent)
- impl: `0x75d32e80c32012da98019cb76954fc37fda29576`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `PolygonBlockUpdater`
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
operational owner:   0xa926f089e07a9fd7a1a9438b1bb801963807a6d7
upgrade controller:  0xa926f089e07a9fd7a1a9438b1bb801963807a6d7
resolution path:     admin:0xe16d201ca134345601631d327a971a3741646b0d -> owner:0xa926f089e07a9fd7a1a9438b1bb801963807a6d7
resolution status:   ok_via_proxyadmin
```

---
