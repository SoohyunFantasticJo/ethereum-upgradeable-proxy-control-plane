# PBS Owner-Gating Classification - Chunk 06 / 20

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


## I026

- proxy: `0x423d607bd4e213e9b64a54b324ab7f632feec647` (UUPS)
- impl: `0x4f06a7ed7a5d3de9da4c5c6e23506975cb36dc90`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `SmartHive`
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
operational owner:   0x7bff45b11b0b652deb69256c2abf87771704dca3
upgrade controller:  0x7bff45b11b0b652deb69256c2abf87771704dca3
resolution path:     owner:0x7bff45b11b0b652deb69256c2abf87771704dca3
resolution status:   ok_uups_onlyowner
UUPS _authorizeUpgrade: ONLY_OWNER
```

---

## I027

- proxy: `0xfba0e9a35b6eecf30cab7047f0dddb106cfc7a55` (Transparent)
- impl: `0x0dcb7c5f4020785ab4538a13b66b4990d0615e82`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `BeaconTimelockTrigger`
- canonical signature: `transferOwnership(address)`
- snapshot block: 25667385

### Contracts defining function `transferOwnership` (1)

**Ownable** (contract, `contracts/owner-manager/Ownable.sol`)

- inherits: `['Initializable']`

```solidity
function transferOwnership(address _newOwner) external onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ require(_newOwner != address(0), "Ownable/pendingOwner-not-zero-address"); _pendingOwner = _newOwner; emit OwnershipOffered(_newOwner); }
```

**Definition of modifier `onlyOwner`:**
```solidity
{ require(owner() == msg.sender, "Ownable/caller-not-owner"); _; }
```

### RPC query results

```
operational owner:   0xb4ff7e0830f8d2fcf1fa3778754149127c5b6e9b
upgrade controller:  0xb4ff7e0830f8d2fcf1fa3778754149127c5b6e9b
resolution path:     admin:0xe4a43062c93f74a47f97509292b1b4f6d22431f3 -> owner:0xb4ff7e0830f8d2fcf1fa3778754149127c5b6e9b
resolution status:   ok_via_proxyadmin
```

---

## I028

- proxy: `0x5b8d427b43d7757a38c82a35dbaf8aac4bf121f7` (UUPS)
- impl: `0xf24207b1a8aa9091bd1f8e8062c49582eeea72b8`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `DepositAddressMaker`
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
operational owner:   0x389ba913d2da10624b2ac3b01bfb4e471c3ff205
upgrade controller:  0x389ba913d2da10624b2ac3b01bfb4e471c3ff205
resolution path:     owner:0x389ba913d2da10624b2ac3b01bfb4e471c3ff205
resolution status:   ok_uups_onlyowner
UUPS _authorizeUpgrade: ONLY_OWNER
```

---

## I029

- proxy: `0x1fbb6c6251f22f5e852aeae965f5efd8a8eb12cd` (UUPS)
- impl: `0xd57dcd612c5f04797fccc24f22a43f42602bd8f2`
- domain: Mint_Burn / **target function: `safeMint`**
- etherscan contract name: `ERC721BurnableV3`
- canonical signature: `safeMint(address,uint256)`
- snapshot block: 25667385

### Contracts defining function `safeMint` (1)

**ERC721BurnableV3** (contract, `src/ERC721BurnableV3/ERC721BurnableV3.sol`)  <- LEAF (candidate final override)

- inherits: `['Initializable', 'ERC721Upgradeable', 'ERC721BurnableUpgradeable', 'ERC2981Upgradeable', 'OwnableUpgradeable', 'UUPSUpgradeable']`

```solidity
function safeMint(address to_, uint256 tokenId_) external onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ _safeMint(to_, tokenId_); }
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
operational owner:   0x2e70f8a381efd5142474e8ce61fa3d05d3ce0576
upgrade controller:  0x2e70f8a381efd5142474e8ce61fa3d05d3ce0576
resolution path:     owner:0x2e70f8a381efd5142474e8ce61fa3d05d3ce0576
resolution status:   ok_uups_onlyowner
UUPS _authorizeUpgrade: ONLY_OWNER
```

---

## I030

- proxy: `0xeae00e3db728c4f3f99dae8a69856730549808c3` (Transparent)
- impl: `0x942125201dbdf53841d7b7433c3e8be0511cdd45`
- domain: Fee_Parameter / **target function: `setConfig`**
- etherscan contract name: `LayerZeroHandle`
- canonical signature: `setConfig(uint16,uint16,uint256,bytes)`
- snapshot block: 25667385

### Contracts defining function `setConfig` (2)

**ILayerZeroUserApplicationConfig** (interface, `contracts/interfaces/ILayerZeroUserApplicationConfig.sol`)

- inherits: `[]`

```solidity
function setConfig(uint16 _version, uint16 _chainId, uint _configType, bytes calldata _config) external;
```

(declaration only - not an implementation)

**LzApp** (contract, `contracts/lzApp/LzApp.sol`)

- inherits: `['OwnableUpgradeable', 'ILayerZeroReceiver', 'ILayerZeroUserApplicationConfig']`

```solidity
function setConfig(uint16 _version, uint16 _chainId, uint _configType, bytes calldata _config) external override onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ lzEndpoint.setConfig(_version, _chainId, _configType, _config); }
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
resolution path:     admin:0x61dfdbcc65daf1f60fb1dbe703d84940da28526c -> owner:0xa926f089e07a9fd7a1a9438b1bb801963807a6d7
resolution status:   ok_via_proxyadmin
```

---
