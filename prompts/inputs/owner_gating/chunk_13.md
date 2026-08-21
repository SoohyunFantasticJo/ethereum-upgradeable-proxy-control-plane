# PBS Owner-Gating Classification - Chunk 13 / 20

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


## I061

- proxy: `0xc1edd0fc253cf3ee2165f15886f94f016ea46e26` (Transparent)
- impl: `0xfcb32c7c24ec382fff09b4bf421610e18680c551`
- domain: Mint_Burn / **target function: `burn`**
- etherscan contract name: `Stablecoin`
- canonical signature: `burn(uint256)`
- snapshot block: 25667385

### Contracts defining function `burn` (1)

**Stablecoin** (contract, `src/Stablecoin.sol`)  <- LEAF (candidate final override)

- inherits: `['ERC20PermitUpgradeable', 'Ownable2StepUpgradeable', 'PausableUpgradeable']`

```solidity
function burn(uint256 amount) external onlyOwner returns (bool) 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ _burn(_msgSender(), amount); emit Burn(_msgSender(), _msgSender(), amount); return true; }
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
operational owner:   0x3b2495044e0feb738e13db453dfbe1c09de65bdb
upgrade controller:  0x154a62c55b4c17c06c60484f6b0959d7a566a4a9
resolution path:     admin:0x67e3c30175f9434c58b7d48474d5aba890b6d21a -> owner:0x154a62c55b4c17c06c60484f6b0959d7a566a4a9
resolution status:   ok_via_proxyadmin
```

---

## I062

- proxy: `0xfff9d7b0b6312ead0a1a993bf32f373449006f2f` (Transparent)
- impl: `0x159cfc49eba8c6342e7208534b53e67c21a43009`
- domain: Ownership_Role / **target function: `setAdminPermission`**
- etherscan contract name: `DfFinanceDeposits`
- canonical signature: `setAdminPermission(address,bool)`
- snapshot block: 25667385

### Contracts defining function `setAdminPermission` (1)

**Adminable** (contract, `./contracts/access/Adminable.sol`)

- inherits: `['Initializable', 'Ownable']`

```solidity
function setAdminPermission(address _admin, bool _status) public onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ admins[_admin] = _status; }
```

**Definition of modifier `onlyOwner`:**
```solidity
{ require(msg.sender == owner, "Permission denied"); _; }
```

```solidity
function setAdminPermission(address[] memory _admins, bool _status) public onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ // for (uint i = 0; i < _admins.length; i++) { // admins[_admins[i]] = _status; // } // }
```

**Definition of modifier `onlyOwner`:**
```solidity
{ require(msg.sender == owner, "Permission denied"); _; }
```

### RPC query results

```
operational owner:   0xdae0aca4b9b38199408ffab32562bf7b3b0495fe
upgrade controller:  0x8436065e27824f95df659b63f66f3f9790633fd9
resolution path:     admin:0x8436065e27824f95df659b63f66f3f9790633fd9
resolution status:   ok_admin_no_owner
```

---

## I063

- proxy: `0xc4181dc7bb31453c4a48689ce0cbe975e495321c` (Transparent)
- impl: `0x99d64871c9848fda3b3ff1ec2fc84033401ccd5b`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `InceptionVault_EL`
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

**IOwnable** (interface, `contracts/interfaces/common/IOwnable.sol`)  <- LEAF (candidate final override)

- inherits: `[]`

```solidity
function transferOwnership(address newOwner) external;
```

(declaration only - not an implementation)

### RPC query results

```
operational owner:   0x8e6c8799b542e507bfddca1a424867e885d96e79
upgrade controller:  0x650bd9dee50e3ee15cbb49749ff6abcf55a8fb1e
resolution path:     admin:0xb81e55e7ee6b286af6abfea4efad83f7ba4d1f1e -> owner:0x650bd9dee50e3ee15cbb49749ff6abcf55a8fb1e
resolution status:   ok_via_proxyadmin
```

---

## I064

- proxy: `0xa9930cc9af17470e171973a9e8228f9081ad0c8e` (Transparent)
- impl: `0x7cf336521cce0c1bc37b0b9e7f04877fc352e098`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `StakingPoolRewarder`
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
operational owner:   0xf6f393468816095361b636af200bbfbd23da3e6a
upgrade controller:  0x24568171b2d4b001b416834c3938d584cd8151ff
resolution path:     admin:0x3df8f8c66a39c7a44b6250f0152c89959666b0dd -> owner:0x24568171b2d4b001b416834c3938d584cd8151ff
resolution status:   ok_via_proxyadmin
```

---

## I065

- proxy: `0xdac306d72f48dbad805a11cbf7a512a277c084c9` (Transparent)
- impl: `0x2f712f52389bfb82963d47a2de3efad6f2963284`
- domain: Mint_Burn / **target function: `updateMasterMinter`**
- etherscan contract name: `FiatTokenV2_1`
- canonical signature: `updateMasterMinter(address)`
- snapshot block: 25667385

### Contracts defining function `updateMasterMinter` (1)

**FiatTokenV1** (contract, `/USER/Projects/EURR-StablR-Github/EURR-stablecoin-evm/contracts/v1/FiatTokenV1.sol`)

- inherits: `['AbstractFiatTokenV1', 'Ownable', 'Pausable', 'Blacklistable']`

```solidity
function updateMasterMinter(address _newMasterMinter) external onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ require( _newMasterMinter != address(0), "FiatToken: new masterMinter is the zero address" ); masterMinter = _newMasterMinter; emit MasterMinterChanged(masterMinter); }
```

**Definition of modifier `onlyOwner`:**
```solidity
{ require(msg.sender == _owner, "Ownable: caller is not the owner"); _; }
```

### RPC query results

```
operational owner:   0xd4b6543504df90faba649b80f8f669caffe0ad40
upgrade controller:  nan
resolution path:     nan
resolution status:   no_admin_slot
```

---
