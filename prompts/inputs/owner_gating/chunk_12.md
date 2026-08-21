# PBS Owner-Gating Classification - Chunk 12 / 20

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


## I056

- proxy: `0xdfb820b95eee42a858f50befbf834d2d24621153` (Transparent)
- impl: `0xe60dbd797238a8073042f703e81f0b8bfc8d0314`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `BMIStaking`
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
{ require(_owner == _msgSender(), "Ownable: caller is not the owner"); _; }
```

→ `_msgSender()`:
```solidity
{ return msg.sender; }
```

### RPC query results

```
operational owner:   0xc97773e1df2cc54e51a005dff7cbbb6480ae2767
upgrade controller:  0xfc620acc73c34259e9abe3aa7ca331d78107dc77
resolution path:     admin:0xfc620acc73c34259e9abe3aa7ca331d78107dc77
resolution status:   ok_admin_no_owner
```

---

## I057

- proxy: `0x74efd06e318012cb89266f1af03a0520f694a674` (Transparent)
- impl: `0x9db8c107a4c2689ca2a63c88a7a4ebdf86398f59`
- domain: Mint_Burn / **target function: `mint`**
- etherscan contract name: `ElectroneumWrappedETN`
- canonical signature: `mint(address,uint256)`
- snapshot block: 25667385

### Contracts defining function `mint` (1)

**BaseERC20Upgradeable** (contract, `contracts/BaseERC20Upgradeable.sol`)

- inherits: `['Initializable', 'ERC20Upgradeable', 'ERC20PermitUpgradeable', 'OwnableUpgradeable', 'PausableUpgradeable']`

```solidity
function mint(address to, uint256 amount) public onlyOwner whenNotPaused 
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
operational owner:   0xf124d6a70c47d7334903769a39acc85f6cc47075
upgrade controller:  0x324d6050552b3c569796b1d16325d2f759014cb9
resolution path:     admin:0x502dcfaf8d33a7fe3bca9d660299ec7778b97c2b -> owner:0x324d6050552b3c569796b1d16325d2f759014cb9
resolution status:   ok_via_proxyadmin
```

---

## I058

- proxy: `0xc87d2d5a2117a495e0f04ef9304da603a86b7ad5` (Transparent)
- impl: `0x73e39db05dc39bc1f94a0340dfd89563ed6c7b37`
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

## I059

- proxy: `0x5735e502d3568ddfadfc7a2fe4313b00f63d4f98` (Transparent)
- impl: `0xcb90454ad23d49ab43c24cb99a2b85c659b8e5a9`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `RoyaltiesRegistry`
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
operational owner:   0x60a59d7003345843be285c15c7c78b62b61e0d7c
upgrade controller:  0x8e94188034136dce2be62c10eaa5471eaf23e86b
resolution path:     admin:0xcaf42ff1ca79bb4929f76cebd50ab0724c4ee0cd -> owner:0x8e94188034136dce2be62c10eaa5471eaf23e86b
resolution status:   ok_via_proxyadmin
```

---

## I060

- proxy: `0xc9a0b20d522aeeac5d8d6ba13146a073a97b326a` (Beacon)
- impl: `0x423c8b7d2eb692d1a234d697e529ca670c7105f1`
- domain: Mint_Burn / **target function: `addMinter`**
- etherscan contract name: `DeNFT`
- canonical signature: `addMinter(address)`
- snapshot block: 25667385

### Contracts defining function `addMinter` (2)

**DeNFT** (contract, `contracts/NFT/DeNFT.sol`)  <- LEAF (candidate final override)

- inherits: `['ERC721WithPermitUpgradable', 'OwnableUpgradeable', 'IDeNFT']`

```solidity
function addMinter(address _minter) external override onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ _addMinter(_minter); }
```

**Definition of modifier `onlyOwner`:**
```solidity
{ _checkOwner(); _; }
```

→ `_checkOwner()`:
```solidity
{ require(owner() == _msgSender(), "Ownable: caller is not the owner"); }
```

**IDeNFT** (interface, `contracts/NFT/interfaces/IDeNFT.sol`)

- inherits: `['IERC721Upgradeable', 'IERC4494']`

```solidity
function addMinter(address _minter) external;
```

(declaration only - not an implementation)

### RPC query results

```
operational owner:   0xbd98952165a0384dfdbe4922567364600ce9f05e
upgrade controller:  nan
resolution path:     beacon:0x51c6847a6c2988d6e5aa0aa2db98aa4f42009a15
resolution status:   beacon_no_owner
```

---
