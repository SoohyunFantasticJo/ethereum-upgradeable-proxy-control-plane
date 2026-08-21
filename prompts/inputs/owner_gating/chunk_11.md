# PBS Owner-Gating Classification - Chunk 11 / 20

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


## I051

- proxy: `0x2fb6256b066f4631580fbd25dde42f49dbae674c` (Transparent)
- impl: `0x0000cac5cd8e6c712ee5e2e128ade3587268a0a2`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `RecometERC721`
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
operational owner:   0x0353890d700e32236fb0773863876a4ae9622b09
upgrade controller:  0x2fe6fecc12affdba250d569e49e6efbaee49778a
resolution path:     admin:0x2fe6fecc12affdba250d569e49e6efbaee49778a
resolution status:   ok_eoa_admin
```

---

## I052

- proxy: `0xa4966da44b03b43a71826025f39d880de1f9cbeb` (Transparent)
- impl: `0x228818e932952144d8c6c674ce8bbc3dd8681ca8`
- domain: Mint_Burn / **target function: `setMaxPerMint`**
- etherscan contract name: `ArtTokenUpgradeable`
- canonical signature: `setMaxPerMint(uint16)`
- snapshot block: 25667385

### Contracts defining function `setMaxPerMint` (1)

**ArtTokenUpgradeable** (contract, `/contracts/ERC721A/ArtTokenUpgradeable.sol`)  <- LEAF (candidate final override)

- inherits: `['ERC721AUpgradeable', 'OwnableUpgradeable', 'PaymentSplitterUpgradeable', 'PausableUpgradeable', 'ReentrancyGuardUpgradeable', 'DenyListUpgradeable']`

```solidity
function setMaxPerMint(uint16 _quantity) public onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ maxPerMint = _quantity; }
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
operational owner:   0xda1323c93c500723ae2260242c74ecca50572f69
upgrade controller:  0x7d30de147bd2c501311e6db4fb42bd1575a4f54e
resolution path:     admin:0x2f1f75e29908bdc4008efde1ba4e25912468f99f -> owner:0x7d30de147bd2c501311e6db4fb42bd1575a4f54e
resolution status:   ok_via_proxyadmin
```

---

## I053

- proxy: `0x88ce11f387d140bf639a16f55bc38e7323ab1d9c` (Transparent)
- impl: `0x8eb7937526a7727210f0b8c385b692bba3afbaf3`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `StakingV03`
- canonical signature: `transferOwnership(address)`
- snapshot block: 25667385

### Contracts defining function `transferOwnership` (2)

**OwnableUpgradeable** (contract, `OwnableUpgradeable.sol`)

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

**Ownable** (contract, `Ownable.sol`)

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
operational owner:   0xb7451777312f39a11c50d031f5829dd77c8073a7
upgrade controller:  0xb78599af44ee7f39735d8f0267a15641e7ab7cc0
resolution path:     admin:0xdadd57b4d8dc4f51133b50bcda326e24428ecbc1 -> owner:0xb78599af44ee7f39735d8f0267a15641e7ab7cc0
resolution status:   ok_via_proxyadmin
```

---

## I054

- proxy: `0xa73fb4f3a3f3889e41387973afc542fa06785981` (Transparent)
- impl: `0x428e901a2b293a3cb8b6f5ff9a4ae6ab8bd4c3a5`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `PendleERC4626WithAdapterSY`
- canonical signature: `transferOwnership(address,bool,bool)`
- snapshot block: 25667385

### Contracts defining function `transferOwnership` (1)

**BoringOwnableUpgradeable__deprecated** (contract, `contracts/sy/contracts/core/libraries/BoringOwnableUpgradeable__deprecated.sol`)

- inherits: `['BoringOwnableUpgradeableData', 'Initializable']`

```solidity
function transferOwnership(address newOwner, bool direct, bool renounce) public onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ if (direct) { // Checks require(newOwner != address(0) || renounce, "Ownable: zero address"); // Effects emit OwnershipTransferred(owner, newOwner); owner = newOwner; pendingOwner = address(0); } else { // Effects pendingOwner = newOwner; } }
```

**Definition of modifier `onlyOwner`:**
```solidity
{ require(msg.sender == owner, "Ownable: caller is not the owner"); _; }
```

### RPC query results

```
operational owner:   0x2ad631f72fb16d91c4953a7f4260a97c2fe2f31e
upgrade controller:  0x8119ec16f0573b7dac7c0cb94eb504fb32456ee1
resolution path:     admin:0xa28c08f165116587d4f3e708743b4dee155c5e64 -> owner:0x8119ec16f0573b7dac7c0cb94eb504fb32456ee1
resolution status:   ok_via_proxyadmin
```

---

## I055

- proxy: `0xcfd13ad3d50e657d1e788e1992f31ca5c7efddf5` (Transparent)
- impl: `0x580b338fa29d5deeb44257696117762f5d39f058`
- domain: Mint_Burn / **target function: `updateMinters`**
- etherscan contract name: `Access`
- canonical signature: `updateMinters(address,bool)`
- snapshot block: 25667385

### Contracts defining function `updateMinters` (1)

**Access** (contract, `contracts/access/Access.sol`)  <- LEAF (candidate final override)

- inherits: `['Initializable', 'OwnableUpgradeable', 'IAccess']`

```solidity
function updateMinters( address _manager, bool _isManager ) external onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ require(_manager != address(0), "Access: Zero address is not allowed"); minters[_manager] = _isManager; }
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
operational owner:   0xaf21843ffe9c9f7b53171c6cbbf03e7eb28b2691
upgrade controller:  0x777b66b76156f0004837df006af8aee9206c3777
resolution path:     admin:0x5fe80a7c6b25302a85327f2760d16d6907edd815 -> owner:0x777b66b76156f0004837df006af8aee9206c3777
resolution status:   ok_via_proxyadmin
```

---
