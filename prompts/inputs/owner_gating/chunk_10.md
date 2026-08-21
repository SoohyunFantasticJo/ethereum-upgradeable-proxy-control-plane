# PBS Owner-Gating Classification - Chunk 10 / 20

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


## I046

- proxy: `0x236501327e701692a281934230af0b6be8df3353` (UUPS)
- impl: `0xbdb50eff425fb2b1b67fea21b8420eeb6d99ccc0`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `FluenceToken`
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
operational owner:   0x7f629403fdcc02ad83aa5debd1d4b1548982afac
upgrade controller:  0x7f629403fdcc02ad83aa5debd1d4b1548982afac
resolution path:     owner:0x7f629403fdcc02ad83aa5debd1d4b1548982afac
resolution status:   ok_uups_onlyowner
UUPS _authorizeUpgrade: ONLY_OWNER
```

---

## I047

- proxy: `0x06e54ada21565c4f2ebe2bc1e3c4bd04262a4616` (Transparent)
- impl: `0x36b2224904dfa116e27194cc9877eb11aa474bb8`
- domain: Bridge_Message / **target function: `setCrossChainGasLimit`**
- etherscan contract name: `L1Comptroller`
- canonical signature: `setCrossChainGasLimit(uint32)`
- snapshot block: 25667385

### Contracts defining function `setCrossChainGasLimit` (1)

**L1Comptroller** (contract, `src/L1Comptroller.sol`)  <- LEAF (candidate final override)

- inherits: `['OwnableUpgradeable', 'PausableUpgradeable']`

```solidity
function setCrossChainGasLimit( uint32 newCrossChainGasLimit ) external onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ if (newCrossChainGasLimit == 0) revert ZeroValue(); crossChainCallGasLimit = newCrossChainGasLimit; emit CrossChainGasLimitModified(newCrossChainGasLimit); }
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
operational owner:   0xb76e40277b79b78dfa954cbec863d0e4fd0656ca
upgrade controller:  0xb76e40277b79b78dfa954cbec863d0e4fd0656ca
resolution path:     admin:0xf1153533986a4db948e899c881824c7c4d3678f5 -> owner:0xb76e40277b79b78dfa954cbec863d0e4fd0656ca
resolution status:   ok_via_proxyadmin
```

---

## I048

- proxy: `0xeb99c8c87c5e0c2dcb01e2a1e35aa01f5889f677` (UUPS)
- impl: `0x7c82666ce6c2dcfd8458148c98c8b156d6bc0d80`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `L1OpEURCBridgeAdapter`
- canonical signature: `transferOwnership(address)`
- snapshot block: 25667385

### Contracts defining function `transferOwnership` (3)

**IEURC** (interface, `src/interfaces/external/IEURC.sol`)  <- LEAF (candidate final override)

- inherits: `['IERC20']`

```solidity
function transferOwnership(address _newOwner) external;
```

(declaration only - not an implementation)

**OwnableUpgradeable** (contract, `node_modules/@openzeppelin/contracts-upgradeable/access/OwnableUpgradeable.sol`)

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

**Ownable** (contract, `node_modules/@openzeppelin/contracts/access/Ownable.sol`)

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
operational owner:   0xd2d7535e099f26ebfba26d96bd1a661d3531d0e9
upgrade controller:  0xd2d7535e099f26ebfba26d96bd1a661d3531d0e9
resolution path:     owner:0xd2d7535e099f26ebfba26d96bd1a661d3531d0e9
resolution status:   ok_uups_onlyowner
UUPS _authorizeUpgrade: ONLY_OWNER
```

---

## I049

- proxy: `0xe0e0b996e793b9305a22cbcd58cea55b821e0d54` (Transparent)
- impl: `0x727a07b3febeab40af4320a3da307c226d10b3c0`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `stakingManagerV1`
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
operational owner:   0x37893851b836b47efe3185b3a0079a3e648139af
upgrade controller:  0x37893851b836b47efe3185b3a0079a3e648139af
resolution path:     admin:0x80f6bc49df53040b791fe7601d83cd69d7e1c116 -> owner:0x37893851b836b47efe3185b3a0079a3e648139af
resolution status:   ok_via_proxyadmin
```

---

## I050

- proxy: `0x948b9645409072f75da0d023caf8044e01b37851` (Transparent)
- impl: `0x0c1d27f5ea7d6f4dd69976838e254091c3045ba1`
- domain: Ownership_Role / **target function: `setAdmin`**
- etherscan contract name: `PresaleV1`
- canonical signature: `setAdmin(address)`
- snapshot block: 25667385

### Contracts defining function `setAdmin` (1)

**PresaleV1** (contract, `contracts/ETH/PresaleV1.sol`)  <- LEAF (candidate final override)

- inherits: `['Initializable', 'ReentrancyGuardUpgradeable', 'OwnableUpgradeable', 'PausableUpgradeable']`

```solidity
function setAdmin(address _admin) external onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ admin = _admin; }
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
operational owner:   0x6a6217bba443130d2af479415934d7317591cc9d
upgrade controller:  0x6a6217bba443130d2af479415934d7317591cc9d
resolution path:     admin:0x90f7b2398149fe4a845656e46065ba2fa91d4714 -> owner:0x6a6217bba443130d2af479415934d7317591cc9d
resolution status:   ok_via_proxyadmin
```

---
