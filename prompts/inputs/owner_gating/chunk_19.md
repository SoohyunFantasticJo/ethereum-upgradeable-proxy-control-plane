# PBS Owner-Gating Classification - Chunk 19 / 20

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


## I091

- proxy: `0x047aa75eceb91f619220c44257156906e00db230` (Transparent)
- impl: `0xc791f7a9cf805494ccb189b2399ccab7af294cb9`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `MEP`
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
operational owner:   0xcce5352d93d14b345cf6abe9288c0f9ddfbc66bf
upgrade controller:  0xcaa4108134468c29b9272b95b1659bd67db19e74
resolution path:     admin:0xddfda8b85e57093710227fd5d9ab768e5115d21c -> owner:0xcaa4108134468c29b9272b95b1659bd67db19e74
resolution status:   ok_via_proxyadmin
```

---

## I092

- proxy: `0x16631e53c20fd2670027c6d53efe2642929b285c` (Transparent)
- impl: `0xaec4a55077cd69e93c27567e40da6755983bb34c`
- domain: Fee_Parameter / **target function: `setFeeTarget`**
- etherscan contract name: `PToken`
- canonical signature: `setFeeTarget(address)`
- snapshot block: 25667385

### Contracts defining function `setFeeTarget` (1)

**ERC777GSNUpgreadable** (contract, `<single-file>`)

- inherits: `['Initializable', 'OwnableUpgradeable', 'GSNRecipientUpgradeable', 'ERC777Upgradeable']`

```solidity
function setFeeTarget(address _gsnFeeTarget) public onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ require(_gsnFeeTarget != address(0), "fee target is the zero address"); gsnFeeTarget = _gsnFeeTarget; }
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
operational owner:   0x789e39e46117dfaf50a1b53a98c7ab64750f9ba3
upgrade controller:  0x2ee18c77f7db6977746c30dd7441cc7c10afc5c7
resolution path:     admin:0x92a6402087c86c221f4adec2bc11e275e36fd78a -> owner:0x2ee18c77f7db6977746c30dd7441cc7c10afc5c7
resolution status:   ok_via_proxyadmin
```

---

## I093

- proxy: `0x55573fa1aa85ee3d4e85156c38a02d4deca95ced` (Transparent)
- impl: `0x9aa2ecbdaa3d2c678ddd84751e0ad428a6383266`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `SoftVault`
- canonical signature: `transferOwnership(address)`
- snapshot block: 25667385

### Contracts defining function `transferOwnership` (2)

**Ownable2StepUpgradeable** (contract, `lib/blueberry-core/node_modules/@openzeppelin/contracts-upgradeable/access/Ownable2StepUpgradeable.sol`)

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

**OwnableUpgradeable** (contract, `lib/blueberry-core/node_modules/@openzeppelin/contracts-upgradeable/access/OwnableUpgradeable.sol`)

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
operational owner:   0x72d19f7c71a2bd5e61871b1d3df7a45ae5ec9582
upgrade controller:  0x100fe48127438776484fa988598600b174c8b1bf
resolution path:     admin:0x654bcc231f0d1c1a75160bc8d2344ebe1048cb88 -> owner:0x100fe48127438776484fa988598600b174c8b1bf
resolution status:   ok_via_proxyadmin
```

---

## I094

- proxy: `0xae447c1f7d2d504ad6dce2dd28f35aa0f1bff9cf` (Transparent)
- impl: `0x629308c617f75e985efb93c9c3685ab16c7d8b57`
- domain: Fee_Parameter / **target function: `setFeePercentage`**
- etherscan contract name: `RockPaperScissorsV3`
- canonical signature: `setFeePercentage(uint256)`
- snapshot block: 25667385

### Contracts defining function `setFeePercentage` (1)

**RockPaperScissorsV3** (contract, `contracts/RockPaperScissorsV3.sol`)  <- LEAF (candidate final override)

- inherits: `['OwnableUpgradeable']`

```solidity
function setFeePercentage(uint256 fee_) public onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ if (fee_ > ONE_HUNDRED_PERCENT || fee_ == 0) revert InvalidFeeValue(); fee = fee_; emit FeePercentageSet(fee_); }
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
operational owner:   0x089b5fb6bc1f04c3512be0fd83ea2449561ad1fc
upgrade controller:  0x587e80086fe3b815840d43d880087daf9f00c4b2
resolution path:     admin:0x38bfb48e1828536efa97e4a65682808eee14fe64 -> owner:0x587e80086fe3b815840d43d880087daf9f00c4b2
resolution status:   ok_via_proxyadmin
```

---

## I095

- proxy: `0x6ab0777fd0e609ce58f939a7f70fe41f5aa6300a` (Transparent)
- impl: `0xd392c27b84b1ca776528f2704bc67b82a62132d2`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `SystemConfig`
- canonical signature: `transferOwnership(address)`
- snapshot block: 25667385

### Contracts defining function `transferOwnership` (5)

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

**IProxyAdmin** (interface, `interfaces/universal/IProxyAdmin.sol`)  <- LEAF (candidate final override)

- inherits: `[]`

```solidity
function transferOwnership(address newOwner) external;
```

(declaration only - not an implementation)

**IDisputeGameFactory** (interface, `interfaces/dispute/IDisputeGameFactory.sol`)  <- LEAF (candidate final override)

- inherits: `['IProxyAdminOwnedBase', 'IReinitializableBase']`

```solidity
function transferOwnership(address newOwner) external;
```

(declaration only - not an implementation)

**ISystemConfig** (interface, `interfaces/L1/ISystemConfig.sol`)  <- LEAF (candidate final override)

- inherits: `['IProxyAdminOwnedBase']`

```solidity
function transferOwnership(address newOwner) external;
```

(declaration only - not an implementation)

**IOwnable** (interface, `interfaces/universal/IOwnable.sol`)

- inherits: `[]`

```solidity
function transferOwnership(address newOwner) external;
```

(declaration only - not an implementation)

### RPC query results

```
operational owner:   0xb2aa0c2c4fd6bfcbf699d4c787cd6cc0dc461a9d
upgrade controller:  0xa4fb12d15eb85dc9284a7df0adbc8b696edbbf1d
resolution path:     admin:0xd7405be7f3e63b094af6c7c23d5ee33fd82f872d -> owner:0xa4fb12d15eb85dc9284a7df0adbc8b696edbbf1d
resolution status:   ok_via_proxyadmin
```

---
