# PBS Owner-Gating Classification - Chunk 14 / 20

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


## I066

- proxy: `0x2b5b36597be376221a098361ceedaaf426c3fd01` (Transparent)
- impl: `0x532d3ca61a4cd0c7993f658a47c1e30481bfbe87`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `WETHPaymentReceiverEzETH`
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
operational owner:   0xd1e6626310fd54eceb5b9a51da2ec329d6d4b68a
upgrade controller:  0x81f6e9914136da1a1d3b1efd14f7e0761c3d4cc7
resolution path:     admin:0x783e71e3019ae02b127764100a270ac7bc940050 -> owner:0x81f6e9914136da1a1d3b1efd14f7e0761c3d4cc7
resolution status:   ok_via_proxyadmin
```

---

## I067

- proxy: `0xe6616436ff001fe827e37c7fad100f531d0935f0` (Transparent)
- impl: `0x2504c51c87265d2c9ed6b0646e809b3729e1e023`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `RarePizzas`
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
{ require(newOwner != address(0), "Ownable: new owner is the zero address"); _setOwner(newOwner); }
```

**Definition of modifier `onlyOwner`:**
```solidity
{ require(owner() == _msgSender(), "Ownable: caller is not the owner"); _; }
```

→ `_msgSender()`:
```solidity
{ return msg.sender; }
```

### RPC query results

```
operational owner:   0xe36d4abdb6fb6b3b3bca4f347c12eb8a71dce700
upgrade controller:  0xba5e28a2d1c8cf67ac9e0dfc850dc8b7b21a4de2
resolution path:     admin:0x8287af9acf070c00c204aeb336bf5221e808bc20 -> owner:0xba5e28a2d1c8cf67ac9e0dfc850dc8b7b21a4de2
resolution status:   ok_via_proxyadmin
```

---

## I068

- proxy: `0xed8c41774e71f9bf0c2c223d3a3554f496656d16` (Transparent)
- impl: `0x1959268ad5b0cd2f6c2d7be022e27a89815f5b8f`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `ConversionPoolV2`
- canonical signature: `transferOwnership(address)`
- snapshot block: 25667385

### Contracts defining function `transferOwnership` (4)

**Operator** (contract, `contracts/utils/Operator.sol`)

- inherits: `['Context']`

```solidity
function transferOwnership(address _owner) public onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ owner = _owner; }
```

**Definition of modifier `onlyOwner`:**
```solidity
{ require(checkOwner(), "Operator: owner access denied"); _; }
```

**Ownable** (contract, `@openzeppelin/contracts/access/Ownable.sol`)

- inherits: `['Context']`

```solidity
function transferOwnership(address newOwner) public virtual onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ require(newOwner != address(0), "Ownable: new owner is the zero address"); emit OwnershipTransferred(_owner, newOwner); _owner = newOwner; }
```

**Definition of modifier `onlyOwner`:**
```solidity
{ require(checkOwner(), "Operator: owner access denied"); _; }
```

**Ownable** (contract, `contracts/utils/Ownable.sol`)

- inherits: `['Context']`

```solidity
function transferOwnership(address newOwner) public virtual onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ require( newOwner != address(0), "Ownable: new owner is the zero address" ); emit OwnershipTransferred(_owner, newOwner); _owner = newOwner; }
```

**Definition of modifier `onlyOwner`:**
```solidity
{ require(checkOwner(), "Operator: owner access denied"); _; }
```

**OperationACL** (contract, `contracts/operations/OperationACL.sol`)

- inherits: `['Context']`

```solidity
function transferOwnership(address _owner) public onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ owner = _owner; }
```

**Definition of modifier `onlyOwner`:**
```solidity
{ require(checkOwner(), "Operator: owner access denied"); _; }
```

### RPC query results

```
operational owner:   0x6054be659c8dc589fceed6a5ce1ef4a7a32303e3
upgrade controller:  nan
resolution path:     nan
resolution status:   no_admin_slot
```

---

## I069

- proxy: `0xf52834404a51f5af1cdbeedaa95b60c8b2187ba0` (Transparent)
- impl: `0xc3d127c37957492955c11e15ccf1d2f20010230f`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `IdleCDOInstadappLiteVariant`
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
{ require(newOwner != address(0), "Ownable: new owner is the zero address"); emit OwnershipTransferred(_owner, newOwner); _owner = newOwner; }
```

**Definition of modifier `onlyOwner`:**
```solidity
{ require(owner() == _msgSender(), "Ownable: caller is not the owner"); _; }
```

→ `_msgSender()`:
```solidity
{ return msg.sender; }
```

### RPC query results

```
operational owner:   0xfb3bd022d5dacf95ee28a6b07825d4ff9c5b3814
upgrade controller:  0xda86e15d0cda3a05db930b248d7a2f775e575a44
resolution path:     admin:0x9438904abc7d8944a6e2a89671fef51c629af351 -> owner:0xda86e15d0cda3a05db930b248d7a2f775e575a44
resolution status:   ok_via_proxyadmin
```

---

## I070

- proxy: `0xcaf7d2ae2c8de1512b2bd392eebb0b95192b2262` (Transparent)
- impl: `0x7545202873b706317ca8ccc7479fb4b21098b205`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `CampaignFactory`
- canonical signature: `transferOwnership(address)`
- snapshot block: 25667385

### Contracts defining function `transferOwnership` (1)

**Ownable** (contract, `@openzeppelin/access/Ownable.sol`)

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
operational owner:   0x3d305b896cc8f031118e0b535e3cd2078ef5a6d9
upgrade controller:  0x5cc14f681b76be1337df6f3ec5e196d63f9e5d99
resolution path:     admin:0xeee316eb33d511d53ec7ada4181004844dd1f51f -> owner:0x5cc14f681b76be1337df6f3ec5e196d63f9e5d99
resolution status:   ok_via_proxyadmin
```

---
