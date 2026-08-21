# PBS Owner-Gating Classification - Chunk 08 / 20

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


## I036

- proxy: `0x785c34312dfa6b74f6f1829f79ade39042222168` (Transparent)
- impl: `0x2a3fbdd4e77f9be9da38f40640aa5f09ac0d7165`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `BUMPTokenV2`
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
operational owner:   0x486dd7c8fee800400615fd7952e8e3b6071b2ff5
upgrade controller:  0x486dd7c8fee800400615fd7952e8e3b6071b2ff5
resolution path:     admin:0x6ed95f17301ca0138f9bcdd54a9a919a57554977 -> owner:0x486dd7c8fee800400615fd7952e8e3b6071b2ff5
resolution status:   ok_via_proxyadmin
```

---

## I037

- proxy: `0xd6ab2de4b7e207f0e393c067cde7cc03bc770aab` (UUPS)
- impl: `0xf398303b3e682f930b063ab093c29e50c5eb533e`
- domain: Mint_Burn / **target function: `safeMint`**
- etherscan contract name: `SignPass`
- canonical signature: `safeMint(address,uint256)`
- snapshot block: 25667385

### Contracts defining function `safeMint` (1)

**SignPass** (contract, `src/SignPass.sol`)  <- LEAF (candidate final override)

- inherits: `['OwnableUpgradeable', 'UUPSUpgradeable', 'ERC721AQueryableUpgradeable', 'ISPHook', 'IERC6066', 'IERC1271']`

```solidity
function safeMint(address to, uint256 quantity) external onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ _safeMint(to, quantity); }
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
operational owner:   0x55d22d83752a9be59b8959f97fcf3b2cabca5094
upgrade controller:  0x55d22d83752a9be59b8959f97fcf3b2cabca5094
resolution path:     owner:0x55d22d83752a9be59b8959f97fcf3b2cabca5094
resolution status:   ok_uups_onlyowner
UUPS _authorizeUpgrade: ONLY_OWNER
```

---

## I038

- proxy: `0x16be924a3af57e1c293818894810b591adff82b1` (Transparent)
- impl: `0xe77d6f93c3bd95ac939c916771a0ceecabff90eb`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `X404Hub`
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
operational owner:   0x93b7867a0de4de04ac7497db7c14a470e12516b0
upgrade controller:  0x93b7867a0de4de04ac7497db7c14a470e12516b0
resolution path:     admin:0x82fcf640f5ae4ccf310e3555dc7cd8cb3e1c5580 -> owner:0x93b7867a0de4de04ac7497db7c14a470e12516b0
resolution status:   ok_via_proxyadmin
```

---

## I039

- proxy: `0x2be273b49404410c1cd7f5c605e9846e780afd21` (UUPS)
- impl: `0x60d847d937a1a77893f030fbfcf2b03b8f9dce8f`
- domain: Mint_Burn / **target function: `setMaxSupplyForMint`**
- etherscan contract name: `CreepyFriends`
- canonical signature: `setMaxSupplyForMint(uint256)`
- snapshot block: 25667385

### Contracts defining function `setMaxSupplyForMint` (1)

**CreepyFriends** (contract, `contracts/CreepyFriends.sol`)  <- LEAF (candidate final override)

- inherits: `['ERC721AUpgradeable', 'OwnableUpgradeable', 'DefaultOperatorFiltererUpgradeable', 'UUPSUpgradeable']`

```solidity
function setMaxSupplyForMint(uint256 newValue) external onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ _maxSupplyForMint = newValue; }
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
operational owner:   0xf3d0752e8b668191b47c127729d1213d062334d4
upgrade controller:  0xf3d0752e8b668191b47c127729d1213d062334d4
resolution path:     owner:0xf3d0752e8b668191b47c127729d1213d062334d4
resolution status:   ok_uups_onlyowner
UUPS _authorizeUpgrade: ONLY_OWNER
```

---

## I040

- proxy: `0xdd0f9295c2e0b4e36ef722ffd4e80cea056f91a1` (Transparent)
- impl: `0x1837bb50fc66a002a69322f614ae0e63aa8ec966`
- domain: Mint_Burn / **target function: `setMaxMintable`**
- etherscan contract name: `RexV3`
- canonical signature: `setMaxMintable(uint16)`
- snapshot block: 25667385

### Contracts defining function `setMaxMintable` (2)

**RexV3** (contract, `/contracts/RexV3.sol`)  <- LEAF (candidate final override)

- inherits: `['Initializable', 'ERC721EnumerableUpgradeable', 'OwnableUpgradeable']`

```solidity
function setMaxMintable(uint16 quantity) external onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ MAX_TOKENS_MINTABLE = quantity; }
```

**Definition of modifier `onlyOwner`:**
```solidity
{ require(owner() == _msgSender(), "Ownable: caller is not the owner"); _; }
```

→ `_msgSender()`:
```solidity
{ return msg.sender; }
```

**Rex** (contract, `/contracts/Rex.sol`)  <- LEAF (candidate final override)

- inherits: `['Initializable', 'ERC721EnumerableUpgradeable', 'OwnableUpgradeable']`

```solidity
function setMaxMintable(uint16 quantity) external onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ MAX_TOKENS_MINTABLE = quantity; }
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
operational owner:   0x1da576c6ef9205daa8ad2fa254b223e90396f55d
upgrade controller:  0x1da576c6ef9205daa8ad2fa254b223e90396f55d
resolution path:     admin:0x8d26e57009cbfbc7e251fbf5092697d31049b297 -> owner:0x1da576c6ef9205daa8ad2fa254b223e90396f55d
resolution status:   ok_via_proxyadmin
```

---
