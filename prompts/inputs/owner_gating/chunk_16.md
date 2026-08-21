# PBS Owner-Gating Classification - Chunk 16 / 20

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


## I076

- proxy: `0x86d1b857b2165592a946eec7e53cc1596ecedf09` (Transparent)
- impl: `0x517213b0d4f3b356ef087b1dc4250a8f088f9105`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `MultiReward`
- canonical signature: `transferOwnership(address)`
- snapshot block: 25667385

### Contracts defining function `transferOwnership` (1)

**OwnableUpgradeable** (contract, `<single-file>`)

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
operational owner:   0xcf6f383ea84ed1089f350d21e676ceb5277feb64
upgrade controller:  0xe6b7c2dff46ac854c58c7323c41fbed65b382f2b
resolution path:     admin:0x8495e1f9eb8d29b7b5775f33b454671b7e3fa94f -> owner:0xe6b7c2dff46ac854c58c7323c41fbed65b382f2b
resolution status:   ok_via_proxyadmin
```

---

## I077

- proxy: `0x67051bb2602793e1b183bc414acdccebaa224433` (Transparent)
- impl: `0x6aa7557a9605c905d9372c8f30970d55fe35e505`
- domain: Bridge_Message / **target function: `addBridge`**
- etherscan contract name: `HypNative`
- canonical signature: `addBridge(uint32,address)`
- snapshot block: 25667385

### Contracts defining function `addBridge` (1)

**MovableCollateralRouter** (contract, `contracts/token/libs/MovableCollateralRouter.sol`)

- inherits: `['FungibleTokenRouter']`

```solidity
function addBridge( uint32 domain, ValueTransferBridge bridge ) external onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ // constrain to a subset of Router.domains() _mustHaveRemoteRouter(domain); _allowedBridges[domain].add(address(bridge)); }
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
operational owner:   0xdf1d4b4279f41b24925314e726152bb252040156
upgrade controller:  0xbc22b7d5864ea111fc8d15e80bc97dc09c9260b0
resolution path:     admin:0x220375118d0600a8fce7bf1aad5fcf2ae6ed069b -> owner:0xbc22b7d5864ea111fc8d15e80bc97dc09c9260b0
resolution status:   ok_via_proxyadmin
```

---

## I078

- proxy: `0x871770e3e03bfaefa3597056e540a1a9c9ac7f6b` (Transparent)
- impl: `0x851bf5940ff334e9e5e6e240ca3f78057e287377`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `BearXNFTStaking`
- canonical signature: `transferOwnership(address)`
- snapshot block: 25667385

### Contracts defining function `transferOwnership` (1)

**OwnableUpgradeable** (contract, `<single-file>`)

- inherits: `['Initializable', 'ContextUpgradeable']`

```solidity
function transferOwnership(address newOwner) public virtual onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ require( newOwner != address(0), "Ownable: new owner is the zero address" ); _transferOwnership(newOwner); }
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
operational owner:   0xec94ad5ab6397cc0cac3cb82daa4faba24a6b1d2
upgrade controller:  0x41c1cda50d6a4d1a774c4775bfd9131cf1865c8f
resolution path:     admin:0x41c1cda50d6a4d1a774c4775bfd9131cf1865c8f
resolution status:   ok_eoa_admin
```

---

## I079

- proxy: `0x4e3ee5e7bda77076f6976c4ed28b1464a757c4f1` (Transparent)
- impl: `0xfc0baff8e9b71e1fec04b86197ed3b3d7251e09f`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `B3LApeStaking`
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
operational owner:   0x2d34c1ef0c1abbd0205b68f79644566a1a318b73
upgrade controller:  0x9098da8610c254ffa0b1905ac763963cba406e33
resolution path:     admin:0xd746fbbf10c3ac2b47c61cfdfa7485f8f20d934e -> owner:0x9098da8610c254ffa0b1905ac763963cba406e33
resolution status:   ok_via_proxyadmin
```

---

## I080

- proxy: `0xe9451142a3b561f327b8d93e6d4e213e098e9ea3` (Transparent)
- impl: `0xdb3f721e9649b319b11a461ed72a1cd2a988ac61`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `DAORegistry`
- canonical signature: `transferOwnership(address)`
- snapshot block: 25667385

### Contracts defining function `transferOwnership` (1)

**Ownable** (contract, `<single-file>`)

- inherits: `['Initializable', 'Context']`

```solidity
function transferOwnership(address newOwner) public onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ _transferOwnership(newOwner); }
```

**Definition of modifier `onlyOwner`:**
```solidity
{ require(isOwner(), "Ownable: caller is not the owner"); _; }
```

### RPC query results

```
operational owner:   0xe5b49414b2e130c28a4e67ab6fe34acdc0d4bedf
upgrade controller:  0x2bc1fed4c65c9b1dc2baaff2f3198acc42c41778
resolution path:     admin:0x2bc1fed4c65c9b1dc2baaff2f3198acc42c41778
resolution status:   ok_eoa_admin
```

---
