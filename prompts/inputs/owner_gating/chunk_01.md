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


## I001

- proxy: `0x89a8fe072c1193a1c4cfbe4f3787f5681babf9ae` (UUPS)
- impl: `0x5ab4a3008e33d8b349ff7fd219f75c01d34ce0dc`
- domain: Mint_Burn / **target function: `onnaMushaMint`**
- etherscan contract name: `SamuRise`
- canonical signature: `onnaMushaMint()`
- snapshot block: 25667385

### Contracts defining function `onnaMushaMint` (1)

**SamuRise** (contract, `contracts/Samurise.sol`)  <- LEAF (candidate final override)

- inherits: `['ERC721NES', 'OwnableUpgradeable', 'UUPSUpgradeable']`

```solidity
function onnaMushaMint() external onlyOwner underMaxSupply(ONNA_MUSHA_MINT_COUNT) 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ _mint(msg.sender, ONNA_MUSHA_MINT_COUNT, "", false); }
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
operational owner:   0xe1ed506d54d67be5169c37bccda027c3dd6624f4
upgrade controller:  0xe1ed506d54d67be5169c37bccda027c3dd6624f4
resolution path:     owner:0xe1ed506d54d67be5169c37bccda027c3dd6624f4
resolution status:   ok_uups_onlyowner
UUPS _authorizeUpgrade: ONLY_OWNER
```

---

## I002

- proxy: `0xf991405e647ec2ad874e6fdf645ddfa8ad9ad227` (UUPS)
- impl: `0x77a0e26028b5faa276be774f915cbf942dbba325`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `GarageToken`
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
operational owner:   0x4472a4b8f2194788dbfc717811392e0aa6b30bf5
upgrade controller:  0x4472a4b8f2194788dbfc717811392e0aa6b30bf5
resolution path:     owner:0x4472a4b8f2194788dbfc717811392e0aa6b30bf5
resolution status:   ok_uups_onlyowner
UUPS _authorizeUpgrade: ONLY_OWNER
```

---

## I003

- proxy: `0x1c26f13ebb280e728db29ba0b49f2c8112abc69a` (Transparent)
- impl: `0x36e5ff2d09fb76732e3c32b2cda6f7b803cc6ca8`
- domain: Fee_Parameter / **target function: `setRate`**
- etherscan contract name: `MotionCrowdsale`
- canonical signature: `setRate(uint256)`
- snapshot block: 25667385

### Contracts defining function `setRate` (1)

**MotionCrowdsale** (contract, `contracts/MotionCrowdsale.sol`)  <- LEAF (candidate final override)

- inherits: `['Initializable', 'ReentrancyGuardUpgradeable', 'PausableUpgradeable', 'OwnableUpgradeable']`

```solidity
function setRate(uint256 rateToSet) external virtual onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ _rate = rateToSet; }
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
operational owner:   0x175a6550a85c1854720176ef0cdfcd0b5692f059
upgrade controller:  0x175a6550a85c1854720176ef0cdfcd0b5692f059
resolution path:     admin:0x7de953115cc7dc0238c086e56b129320bf38edb5 -> owner:0x175a6550a85c1854720176ef0cdfcd0b5692f059
resolution status:   ok_via_proxyadmin
```

---

## I004

- proxy: `0xec176cd0a6d6dd372aef3700b12a86b49e267bf1` (UUPS)
- impl: `0x48b54231b0fd99484014a78c1170ff7486d86415`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `VestingModule`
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
{ require(owner() == _msgSender(), "Ownable: caller is not the owner"); _; }
```

→ `_msgSender()`:
```solidity
{ return msg.sender; }
```

### RPC query results

```
operational owner:   0x10969b80cc138228e58e234a2c6e4c90c9c45184
upgrade controller:  0x10969b80cc138228e58e234a2c6e4c90c9c45184
resolution path:     owner:0x10969b80cc138228e58e234a2c6e4c90c9c45184
resolution status:   ok_uups_onlyowner
UUPS _authorizeUpgrade: ONLY_OWNER
```

---

## I005

- proxy: `0x87f229720ee2b7e004bca44f1a494f270b260485` (UUPS)
- impl: `0xe99935b1dab33ba19c94898d3ca7573b15ef527f`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `QuantusVault`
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
operational owner:   0x15ee3141e69483cd8fe366f6092ab123fd04fa12
upgrade controller:  0x15ee3141e69483cd8fe366f6092ab123fd04fa12
resolution path:     owner:0x15ee3141e69483cd8fe366f6092ab123fd04fa12
resolution status:   ok_uups_onlyowner
UUPS _authorizeUpgrade: ONLY_OWNER
```

---
