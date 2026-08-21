# PBS Owner-Gating Classification - Chunk 09 / 20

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


## I041

- proxy: `0xf0b5b6126ec7ec4b12e52ce184a47d59bba752b0` (UUPS)
- impl: `0xb668497be5b320791099b740b5f6a75bce3ee306`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `ZKCPool`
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
operational owner:   0x588a5cfefe75238d1ec4101145944eb98c88b17a
upgrade controller:  0x588a5cfefe75238d1ec4101145944eb98c88b17a
resolution path:     owner:0x588a5cfefe75238d1ec4101145944eb98c88b17a
resolution status:   ok_uups_onlyowner
UUPS _authorizeUpgrade: ONLY_OWNER
```

---

## I042

- proxy: `0x861d6a03520fdf9d7b974a06161a151416362f2d` (UUPS)
- impl: `0x7265432765e4ecaec77c452b3c4beed6367f8325`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `DelegationTracker`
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
operational owner:   0xfad69bd739c64cc8e3f1c3bb3b60fe4f160174cc
upgrade controller:  0xfad69bd739c64cc8e3f1c3bb3b60fe4f160174cc
resolution path:     owner:0xfad69bd739c64cc8e3f1c3bb3b60fe4f160174cc
resolution status:   ok_uups_onlyowner
UUPS _authorizeUpgrade: ONLY_OWNER
```

---

## I043

- proxy: `0xe8e7a3073b79fc20b4c274f2cb2ca21151ac6831` (UUPS)
- impl: `0x25598594077e8f89404c318ab31e3ddf2fc76e94`
- domain: Mint_Burn / **target function: `mintReservedTokens`**
- etherscan contract name: `WealthCircle`
- canonical signature: `mintReservedTokens(uint8,uint256)`
- snapshot block: 25667385

### Contracts defining function `mintReservedTokens` (1)

**WealthCircle** (contract, `contracts/WealthCircle.sol`)  <- LEAF (candidate final override)

- inherits: `['Initializable', 'ERC721Upgradeable', 'ERC721EnumerableUpgradeable', 'ERC2981Upgradeable', 'OwnableUpgradeable', 'UUPSUpgradeable']`

```solidity
function mintReservedTokens(Tier tier, uint256 amount) external onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ TierData storage tierDataRef = tierData[tier]; require( tierDataRef.reservedTokensRemaining >= amount, "Not enough reserved tokens left" ); uint256 newTokenId = tokenIdCounter; tokenIdCounter += amount; for (uint256 i = 1; i <= amount; i++) { _safeMint(OwnableUpgradeable.owner(), newTokenId + i); 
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
operational owner:   0x669b08adce7f35ae23e458a605716847bd96f257
upgrade controller:  0x669b08adce7f35ae23e458a605716847bd96f257
resolution path:     owner:0x669b08adce7f35ae23e458a605716847bd96f257
resolution status:   ok_uups_onlyowner
UUPS _authorizeUpgrade: ONLY_OWNER
```

---

## I044

- proxy: `0xae0207c757aa2b4019ad96edd0092ddc63ef0c50` (UUPS)
- impl: `0x5226fe30fa7bf20c1cd33f125f77d0c42d3c23b5`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `ConfidentialWrapperV3`
- canonical signature: `transferOwnership(address)`
- snapshot block: 25667385

### Contracts defining function `transferOwnership` (2)

**Ownable2StepUpgradeable** (contract, `@openzeppelin/contracts-upgradeable/access/Ownable2StepUpgradeable.sol`)

- inherits: `['Initializable', 'OwnableUpgradeable']`

```solidity
function transferOwnership(address newOwner) public virtual override onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ Ownable2StepStorage storage $ = _getOwnable2StepStorage(); $._pendingOwner = newOwner; emit OwnershipTransferStarted(owner(), newOwner); }
```

**Definition of modifier `onlyOwner`:**
```solidity
{ _checkOwner(); _; }
```

→ `_checkOwner()`:
```solidity
{ if (owner() != _msgSender()) { revert OwnableUnauthorizedAccount(_msgSender()); } }
```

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
operational owner:   0xb6d69d5f334d8b97b194617b53c6ab62f8681ef3
upgrade controller:  0xb6d69d5f334d8b97b194617b53c6ab62f8681ef3
resolution path:     owner:0xb6d69d5f334d8b97b194617b53c6ab62f8681ef3
resolution status:   ok_uups_onlyowner
UUPS _authorizeUpgrade: ONLY_OWNER
```

---

## I045

- proxy: `0xae03a16647824a4d80186c8c1837a3888ac17966` (UUPS)
- impl: `0x774ea6eaab1bd2ed8885c655907929fe0b5a738d`
- domain: Mint_Burn / **target function: `editMinter`**
- etherscan contract name: `CosmicGearsbyFrankMullerImpl`
- canonical signature: `editMinter(address,uint256,uint256,uint256)`
- snapshot block: 25667385

### Contracts defining function `editMinter` (1)

**CosmicGearsbyFrankMullerImpl** (contract, `src/CosmicGearsbyFrankMullerImpl.sol`)  <- LEAF (candidate final override)

- inherits: `['ERC721EnumerableUpgradeable', 'OwnableUpgradeable', 'UUPSUpgradeable']`

```solidity
function editMinter(address _minter, uint256 _minterType, uint256 _cap, uint256 _startId) external onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ MinterStruct storage m = minters[_minter]; m.cap = _cap; m.minterType = _minterType; m.startId = _startId; }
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
operational owner:   0x994899087b2d35da8493129d7269d2b90c2b6a2a
upgrade controller:  0x994899087b2d35da8493129d7269d2b90c2b6a2a
resolution path:     owner:0x994899087b2d35da8493129d7269d2b90c2b6a2a
resolution status:   ok_uups_onlyowner
UUPS _authorizeUpgrade: ONLY_OWNER
```

---
