# PBS Owner-Gating Classification - Chunk 04 / 20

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


## I016

- proxy: `0x330ab637d68808896e1e3be2d9fc85152c6bf35d` (Transparent)
- impl: `0xa2673f5e85cabd69a2bc66ab1cf7f1a866a14652`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `SunriseAuctionHouse`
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
operational owner:   0xd55ac2574f70314579bc7009c009e84a1e7faaf3
upgrade controller:  0xd55ac2574f70314579bc7009c009e84a1e7faaf3
resolution path:     admin:0xcce2e9ab415918c97c7e64e8108fc7ef783656c5 -> owner:0xd55ac2574f70314579bc7009c009e84a1e7faaf3
resolution status:   ok_via_proxyadmin
```

---

## I017

- proxy: `0x031de51f3e8016514bd0963d0b2ab825a591db9a` (UUPS)
- impl: `0x0500e355c5342efa9dbc958d129a6949cc38794d`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `EspTokenV2`
- canonical signature: `transferOwnership(address)`
- snapshot block: 25667385

### Contracts defining function `transferOwnership` (1)

**OwnableUpgradeable** (contract, `contracts/lib/openzeppelin-contracts-upgradeable/contracts/access/OwnableUpgradeable.sol`)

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
operational owner:   0x6e7941fe8f9c751363b5c156419a0c8912dea6b2
upgrade controller:  0x6e7941fe8f9c751363b5c156419a0c8912dea6b2
resolution path:     owner:0x6e7941fe8f9c751363b5c156419a0c8912dea6b2
resolution status:   ok_uups_onlyowner
UUPS _authorizeUpgrade: ONLY_OWNER
```

---

## I018

- proxy: `0xf933f97d4d1f3a245401d0f70769ead59d34b047` (Transparent)
- impl: `0x32ef5e7e1b7c917998033b3368d5001e4a6d7525`
- domain: Mint_Burn / **target function: `setPublicMintSettings`**
- etherscan contract name: `MountainNFT`
- canonical signature: `setPublicMintSettings(uint8,uint256)`
- snapshot block: 25667385

### Contracts defining function `setPublicMintSettings` (1)

**MountainNFT** (contract, `contracts/dodofrens/myfrens/MountainNFT.sol`)  <- LEAF (candidate final override)

- inherits: `['ERC2981Upgradeable', 'WakumbaOwnedUpgradeable', 'ERC721PsiBurnableUpgradeable', 'ReentrancyGuardUpgradeable']`

```solidity
function setPublicMintSettings(uint8 perWalletQty, uint256 etherPrice) external onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ __maxPublicMintPerWallet = perWalletQty; __publicMint2ndPrice = etherPrice; }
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
operational owner:   0x6d1eebad7eff9d1dfa600f4fc42f8f74d1f5e91e
upgrade controller:  0x6d1eebad7eff9d1dfa600f4fc42f8f74d1f5e91e
resolution path:     admin:0x9daa0f7823a5935f494bc1c9f02ce139ecb8805d -> owner:0x6d1eebad7eff9d1dfa600f4fc42f8f74d1f5e91e
resolution status:   ok_via_proxyadmin
```

---

## I019

- proxy: `0x00aadc47d91fd9cac3369e6045042f9f99216b98` (Transparent)
- impl: `0x201480bdb1d4308d0db8d9cfccc1848ff65aa343`
- domain: Mint_Burn / **target function: `decreasePartnerBurnLimit`**
- etherscan contract name: `VaderMinterUpgradeableV3`
- canonical signature: `decreasePartnerBurnLimit(address,uint256)`
- snapshot block: 25667385

### Contracts defining function `decreasePartnerBurnLimit` (1)

**VaderMinterUpgradeableV3** (contract, `<single-file>`)  <- LEAF (candidate final override)

- inherits: `['VaderMinterStorage', 'IVaderMinterUpgradeable', 'ProtocolConstants', 'OwnableUpgradeable']`

```solidity
function decreasePartnerBurnLimit(address _partner, uint256 _amount) external onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ Limits storage limits = partnerLimits[_partner]; limits.burnLimit -= _amount; emit DecreasePartnerBurnLimit(_partner, limits.burnLimit); }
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
operational owner:   0xfd9ad7f8b72fc133543cb7ccc2f11c03b81726f9
upgrade controller:  0xfd9ad7f8b72fc133543cb7ccc2f11c03b81726f9
resolution path:     admin:0x50ba0e4514509435e26bb68924f3dcb9cd36e32d -> owner:0xfd9ad7f8b72fc133543cb7ccc2f11c03b81726f9
resolution status:   ok_via_proxyadmin
```

---

## I020

- proxy: `0xd4a8be1cfb20eacccc40de00643337c85703de5f` (UUPS)
- impl: `0xf0185939c7da3f4777fc905e5adbb4f719596fda`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `FeeDistributor`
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
operational owner:   0x1d17c9e0f50a78f604ad511576968056f5beda98
upgrade controller:  0x1d17c9e0f50a78f604ad511576968056f5beda98
resolution path:     owner:0x1d17c9e0f50a78f604ad511576968056f5beda98
resolution status:   ok_uups_onlyowner
UUPS _authorizeUpgrade: ONLY_OWNER
```

---
