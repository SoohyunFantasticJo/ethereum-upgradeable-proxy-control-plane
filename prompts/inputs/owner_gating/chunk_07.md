# PBS Owner-Gating Classification - Chunk 07 / 20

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


## I031

- proxy: `0x5f7e306c0b484ed13bea0973b6d16afc1b24c80e` (Transparent)
- impl: `0x9ca2e31552dc1271cbff97432769d17b0dcdb762`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `JAave`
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
operational owner:   0x386da53b71c8ea17beae2ee79befc4e7f23b243f
upgrade controller:  0x386da53b71c8ea17beae2ee79befc4e7f23b243f
resolution path:     admin:0x526fda2373a58462e00ef1657d28ab962a6b1aab -> owner:0x386da53b71c8ea17beae2ee79befc4e7f23b243f
resolution status:   ok_via_proxyadmin
```

---

## I032

- proxy: `0x8da875700e63a5ebbc72e6f1949b345f09199bd2` (Transparent)
- impl: `0xbe0cc18cc61e01d9a5f87ca4d446e6a5a46a6883`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `TTRewards`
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
operational owner:   0xfe07855a88ca3765031f9c647527586f16fc7a0f
upgrade controller:  0xfe07855a88ca3765031f9c647527586f16fc7a0f
resolution path:     admin:0x56350d9cb2347646e01392cdee6c712f19b74333 -> owner:0xfe07855a88ca3765031f9c647527586f16fc7a0f
resolution status:   ok_via_proxyadmin
```

---

## I033

- proxy: `0xc5b07a55501014f36ec5d39d950a321439f6dd76` (UUPS)
- impl: `0x00463e35640fdec2b4ea7175bb882bb766b95c39`
- domain: Mint_Burn / **target function: `ownerMint`**
- etherscan contract name: `MetaMoja`
- canonical signature: `ownerMint(address,uint256)`
- snapshot block: 25667385

### Contracts defining function `ownerMint` (1)

**MetaMoja** (contract, `contracts/MetaMoja.sol`)  <- LEAF (candidate final override)

- inherits: `['IERC4906', 'Initializable', 'UUPSUpgradeable', 'ERC721AQueryableUpgradeable', 'OwnableUpgradeable', 'ERC2981Upgradeable']`

```solidity
function ownerMint( address _to, uint256 _mintAmount ) external onlyOwner mintCompliance(_mintAmount) 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ _safeMint(_to, _mintAmount); }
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
operational owner:   0x21bf73a085467ac12e3a3d8cbb8ee4fcfd1003e9
upgrade controller:  0x21bf73a085467ac12e3a3d8cbb8ee4fcfd1003e9
resolution path:     owner:0x21bf73a085467ac12e3a3d8cbb8ee4fcfd1003e9
resolution status:   ok_uups_onlyowner
UUPS _authorizeUpgrade: ONLY_OWNER
```

---

## I034

- proxy: `0x6c4f65d3e7da3bc1f00194aa81fc00fc4916f229` (Transparent)
- impl: `0x4fd7e62edcf34e4f31e99ca0f6af84130947d3d7`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `BentCVXRewarder`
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
operational owner:   0xabb8b277f49de499b902a1e09a2aca727595b544
upgrade controller:  0xabb8b277f49de499b902a1e09a2aca727595b544
resolution path:     admin:0xf2b77d9b1bf97d4e2cc212d275d8c3dff41f4167 -> owner:0xabb8b277f49de499b902a1e09a2aca727595b544
resolution status:   ok_via_proxyadmin
```

---

## I035

- proxy: `0xbe4b862c48c4314678d3a7bc8f2a15419c2ace78` (Transparent)
- impl: `0xa32f2df6de9dfc48b53d7113f6ad7a516ee32f96`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `LB`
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
operational owner:   0x57a703bd8496a28e904fe3b300cb6dc5cf2d616a
upgrade controller:  0x57a703bd8496a28e904fe3b300cb6dc5cf2d616a
resolution path:     admin:0xade812fc7b63c7ae6775f67b711c34babecce36b -> owner:0x57a703bd8496a28e904fe3b300cb6dc5cf2d616a
resolution status:   ok_via_proxyadmin
```

---
