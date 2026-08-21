# PBS Owner-Gating Classification - Chunk 17 / 20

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


## I081

- proxy: `0x6828b40960a7ef5ac8efc0e9a139ceeb91dc9ebf` (Transparent)
- impl: `0x6bdb94790bc8c1eef0b18db29966e624cf372615`
- domain: Mint_Burn / **target function: `mintAdmin`**
- etherscan contract name: `Raccoons`
- canonical signature: `mintAdmin(address,uint256)`
- snapshot block: 25667385

### Contracts defining function `mintAdmin` (1)

**Raccoons** (contract, `contracts/Raccoons.sol`)  <- LEAF (candidate final override)

- inherits: `['OwnableUpgradeable', 'ERC721Upgradeable', 'ERC721DeckUpgradeable', 'MulticallUpgradeable', 'WithPayment', 'Whitelisted']`

```solidity
function mintAdmin(address to, uint256 count) external onlyRemaining(count) onlyOwner() 
```

Applied modifiers: `['onlyRemaining', 'onlyOwner']`

body:
```solidity
{ for (uint256 i = 0; i < count; ++i) { _mint(to); } }
```

**Definition of modifier `onlyRemaining`:**
```solidity
{ require (remaining() >= count, 'Not enough tokens remaining'); _; }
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
operational owner:   0x6108c1efc9b14948d4822943c0e3ddd41195ba92
upgrade controller:  0x0d5e30ccf58e7399458eea4a24a95148bb6da41b
resolution path:     admin:0x4d3697643a8ddacdded1eaa229d04d15d5fe90e8 -> owner:0x0d5e30ccf58e7399458eea4a24a95148bb6da41b
resolution status:   ok_via_proxyadmin
```

---

## I082

- proxy: `0xd9744bd49248d78b424ac1052145017e5e821c10` (Transparent)
- impl: `0x3cc4b318a852c1c0a5a45abcd260fab136ab2784`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `DCBLiqLocker`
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
operational owner:   0x6cedbcf28759056190d11344daa8874449fcab2b
upgrade controller:  0x78b4fa341952b38396755af9c2031c5a588d6806
resolution path:     admin:0x94bc6ef6fd7062698f91ee5aa2c92f0d1bf4aca4 -> owner:0x78b4fa341952b38396755af9c2031c5a588d6806
resolution status:   ok_via_proxyadmin
```

---

## I083

- proxy: `0xf1376bcef0f78459c0ed0ba5ddce976f1ddf51f4` (Transparent)
- impl: `0x8a94866df557bb7fce88eff9917237286098e590`
- domain: Mint_Burn / **target function: `setMintable`**
- etherscan contract name: `RockXETH`
- canonical signature: `setMintable(address,bool)`
- snapshot block: 25667385

### Contracts defining function `setMintable` (1)

**RockXETH** (contract, `rockx_eth.sol`)  <- LEAF (candidate final override)

- inherits: `['Initializable', 'ERC20Upgradeable', 'ERC20BurnableUpgradeable', 'ERC20SnapshotUpgradeable', 'OwnableUpgradeable', 'PausableUpgradeable']`

```solidity
function setMintable(address account, bool allow) public onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ require(mintableGroup[account] != allow, "already set"); mintableGroup[account] = allow; if (allow) { emit Mintable(account); } else { emit Unmintable(account); } }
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
operational owner:   0xaee017052df6ac002647229d58b786e380b9721a
upgrade controller:  0x3050620423f4db43e1904815e898c466526387b8
resolution path:     admin:0xa5f2b6ab5b38b88ba221741b3a189999b4c889c6 -> owner:0x3050620423f4db43e1904815e898c466526387b8
resolution status:   ok_via_proxyadmin
```

---

## I084

- proxy: `0x868277d475e0e475e38ec5cda2d9c83b5e1d9fc8` (Transparent)
- impl: `0xdd23a50cf7503655283089b78c9369519de1c443`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `DToken`
- canonical signature: `transferOwnership(address)`
- snapshot block: 25667385

### Contracts defining function `transferOwnership` (1)

**DSAuth** (contract, `<single-file>`)

- inherits: `['DSAuthEvents']`

```solidity
function transferOwnership(address newOwner_) public onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ require(newOwner_ != owner, "TransferOwnership: the same owner."); newOwner = newOwner_; }
```

**Definition of modifier `onlyOwner`:**
```solidity
{ require(isOwner(msg.sender), "ds-auth-non-owner"); _; }
```

### RPC query results

```
operational owner:   0x218c473dc036e77f9ec18b857cc872362964304f
upgrade controller:  nan
resolution path:     nan
resolution status:   no_admin_slot
```

---

## I085

- proxy: `0x8db1d28ee0d822367af8d220c0dc7cb6fe9dc442` (Transparent)
- impl: `0x9ed27d7f260ee52668b209a15159045011c8d007`
- domain: Fee_Parameter / **target function: `setFeeExcluded`**
- etherscan contract name: `ETHPAD`
- canonical signature: `setFeeExcluded(address,bool)`
- snapshot block: 25667385

### Contracts defining function `setFeeExcluded` (1)

**ETHPAD** (contract, `<single-file>`)  <- LEAF (candidate final override)

- inherits: `['IERC20', 'OwnableUpgradeSafe', 'LGEWhitelisted']`

```solidity
function setFeeExcluded(address a, bool excluded) public onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ _feeExcluded[a] = excluded; }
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
operational owner:   0xd209d4c50c68d6df9a6eca34deb6ac712697a8dc
upgrade controller:  0xb5ec42f1b60367d4cd608cf1bc105774c1b6b35d
resolution path:     admin:0xb5ec42f1b60367d4cd608cf1bc105774c1b6b35d
resolution status:   ok_eoa_admin
```

---
