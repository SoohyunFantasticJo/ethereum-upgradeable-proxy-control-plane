# PBS Owner-Gating Classification - Chunk 18 / 20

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


## I086

- proxy: `0x968c9090a217786f414025cef11540f801f38ee1` (Transparent)
- impl: `0x7a4cdea27964491f32a09f835116614d2c8dbf69`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `LendingMigrator`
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
operational owner:   0xe6b80f77a8b8fcd124ab748c720b7eaea83ddb4c
upgrade controller:  0x4e4c314e2391a58775be6a15d7a05419ba7d2b6e
resolution path:     admin:0xcfcf3a49552ec920497ee0debc965c31044d0118 -> owner:0x4e4c314e2391a58775be6a15d7a05419ba7d2b6e
resolution status:   ok_via_proxyadmin
```

---

## I087

- proxy: `0x6ccff93746805649913be963dbfe58d7e0c14ff6` (Transparent)
- impl: `0xaf99899a43fc3e4a0d9ff82080321ededfa7a77e`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `BPEGdBalancer`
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
{ require(owner() == _msgSender(), "Ownable: caller is not the owner"); _; }
```

→ `_msgSender()`:
```solidity
{ return msg.sender; }
```

### RPC query results

```
operational owner:   0xc062024809d24619543df83282cc01586c70d96f
upgrade controller:  0x6fe3091cb5f9fafc8240c98a7c9d9f35588d016e
resolution path:     admin:0xfab0b34536d95758c4d8910c769f7fbb94177a94 -> owner:0x6fe3091cb5f9fafc8240c98a7c9d9f35588d016e
resolution status:   ok_via_proxyadmin
```

---

## I088

- proxy: `0x5df977d385254d9a66ab8cd35e87e1e0c419b135` (Transparent)
- impl: `0x00b3443339ad09253925404a3385823c2cb9d2bd`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `FraktalFactoryV2`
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
operational owner:   0xfe94655fe300c4961b05985fde83c02672d3a8f1
upgrade controller:  0x101abf65bea7d6f19e7e539967424e6e90b7bdb7
resolution path:     admin:0xfa4b3c3a375ed28e830c7309b9b7d3057373cb32 -> owner:0x101abf65bea7d6f19e7e539967424e6e90b7bdb7
resolution status:   ok_via_proxyadmin
```

---

## I089

- proxy: `0x292055a9b947646d49006eb051640717b84725e5` (Transparent)
- impl: `0x590c2fc9928cdfc98869c47a69015c4b908a5c49`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `RevenueSplitFactory`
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
operational owner:   0x53dcccd6bc8c4e740bdd02f4db0a362902e767b0
upgrade controller:  0x99834733c91aae2f5bb0725105c9e843cb297a27
resolution path:     admin:0x1c48a55c8ece8057e734d0516114f96a61dcf487 -> owner:0x99834733c91aae2f5bb0725105c9e843cb297a27
resolution status:   ok_via_proxyadmin
```

---

## I090

- proxy: `0x7df0df1d6107895797aee9370f2b1e5b1db75228` (Transparent)
- impl: `0x029431288819b69d10118f873ac605c780c6cd79`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `PassengersArmory`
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
operational owner:   0x0ff1f05f6405df77b7bb9edeee227c0c8fc51ed3
upgrade controller:  0x1657c4956eb6072ec86a46b25fbc5ef36e404760
resolution path:     admin:0x5ce936dc75dd2ce0739cce4feb848615c7312444 -> owner:0x1657c4956eb6072ec86a46b25fbc5ef36e404760
resolution status:   ok_via_proxyadmin
```

---
