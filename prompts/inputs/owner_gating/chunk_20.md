# PBS Owner-Gating Classification - Chunk 20 / 20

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


## I096

- proxy: `0x4dddbe38f61d71c308cd7bbb6cc1dacaaad288f2` (Transparent)
- impl: `0x3970ed6c82d7f8193c6a92ad8174113960905e32`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `PALMTerms`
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

**IArrakisV2** (interface, `contracts/interfaces/IArrakisV2.sol`)  <- LEAF (candidate final override)

- inherits: `[]`

```solidity
function transferOwnership(address newOwner) external;
```

(declaration only - not an implementation)

### RPC query results

```
operational owner:   0x5108ef86cf493905bcd35a3736e4b46decd7de58
upgrade controller:  0xb9229ea965fc84f21b63791efc643b2c7ffb77be
resolution path:     admin:0xe92501273362e1c8f8f317970f390c62260b7472 -> owner:0xb9229ea965fc84f21b63791efc643b2c7ffb77be
resolution status:   ok_via_proxyadmin
```

---

## I097

- proxy: `0xbf3f63d8ac133b16d7d50c015036b33219dd8d23` (Transparent)
- impl: `0x5af203018e9043f2aaa5622c3f5014b0aa82904c`
- domain: Mint_Burn / **target function: `mint`**
- etherscan contract name: `KpkToken`
- canonical signature: `mint(address,uint256)`
- snapshot block: 25667385

### Contracts defining function `mint` (1)

**KpkToken** (contract, `src/contracts/KpkToken.sol`)  <- LEAF (candidate final override)

- inherits: `['Initializable', 'ERC20Upgradeable', 'ERC20BurnableUpgradeable', 'PausableUpgradeable', 'OwnableUpgradeable', 'ERC20PermitUpgradeable']`

```solidity
function mint(address to, uint256 amount) public onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ _mint(to, amount); }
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
operational owner:   0x58e6c7ab55aa9012eacca16d1ed4c15795669e1c
upgrade controller:  0xee27fad903feca9e78c5075803c8833e885b2b7a
resolution path:     admin:0x5912d39421109e4bf3dc8108b403b74773bc5379 -> owner:0xee27fad903feca9e78c5075803c8833e885b2b7a
resolution status:   ok_via_proxyadmin
```

---

## I098

- proxy: `0x28b5a0e9c621a5badaa536219b3a228c8168cf5d` (Transparent)
- impl: `0x555e272506c06e7e559d57418563742afe363ec8`
- domain: Fee_Parameter / **target function: `setFeeRecipient`**
- etherscan contract name: `TokenMessengerV2`
- canonical signature: `setFeeRecipient(address)`
- snapshot block: 25667385

### Contracts defining function `setFeeRecipient` (1)

**BaseTokenMessenger** (contract, `src/v2/BaseTokenMessenger.sol`)

- inherits: `['Rescuable', 'Denylistable', 'Initializable']`

```solidity
function setFeeRecipient(address _feeRecipient) external onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ _setFeeRecipient(_feeRecipient); }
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
operational owner:   0x2329baf15f86023e5b0f5592e230d02a51116cd5
upgrade controller:  0xa820a620f638114f3eb45df87382383322ddbc49
resolution path:     admin:0xa820a620f638114f3eb45df87382383322ddbc49
resolution status:   ok_eoa_admin
```

---

## I099

- proxy: `0x9365c17b918ef2c2d66b7f92bcd617f726397727` (Transparent)
- impl: `0xffd8c94ad0882cddc128c7150109bd64952c67db`
- domain: Mint_Burn / **target function: `setIsPublicMintActive`**
- etherscan contract name: `DMMC`
- canonical signature: `setIsPublicMintActive(bool)`
- snapshot block: 25667385

### Contracts defining function `setIsPublicMintActive` (1)

**DMMC** (contract, `contracts/DMMCv2.sol`)  <- LEAF (candidate final override)

- inherits: `['Initializable', 'ERC721AUpgradeable', 'OwnableUpgradeable']`

```solidity
function setIsPublicMintActive(bool _isPublicMintActive) public onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ isPublicMintActive = _isPublicMintActive; }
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
operational owner:   0xa885468fb21c77930b3e973e47c09a49b57e9489
upgrade controller:  0x9e521de629ae5899367ffc8dc7c85ffd4cef5ad6
resolution path:     admin:0xc497fe618e5792107aa05a7cef757e96b65ecf00 -> owner:0x9e521de629ae5899367ffc8dc7c85ffd4cef5ad6
resolution status:   ok_via_proxyadmin
```

---

## I100

- proxy: `0x80314d77e86d70a67126da86ec823f5fc018c010` (Transparent)
- impl: `0x58b8c376cbd6d57df0a5d495079f57b90fc82865`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `SmartCommitmentForwarder`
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

**Ownable** (contract, `@openzeppelin/contracts/access/Ownable.sol`)  <- LEAF (candidate final override)

- inherits: `['Context']`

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
operational owner:   0x9e3bfee4c6b4d28b5113e4786a1d9812eb3d2db6
upgrade controller:  0xe6774daaedf6e95b222cd3de09456ec0a46672c4
resolution path:     admin:0x4d41aa4bde441a5a4477f307fc1da20ee2615f66 -> owner:0xe6774daaedf6e95b222cd3de09456ec0a46672c4
resolution status:   ok_via_proxyadmin
```

---
