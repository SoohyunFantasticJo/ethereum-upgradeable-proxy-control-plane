# PBS Owner-Gating Classification - Chunk 15 / 20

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


## I071

- proxy: `0x1c44f9be658bde68e7b4091e9bd349fc64724450` (Transparent)
- impl: `0xdac8654b397ced488dce2a5429d1530724857456`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `PendleXStocksSY`
- canonical signature: `transferOwnership(address,bool,bool)`
- snapshot block: 25667385

### Contracts defining function `transferOwnership` (1)

**BoringOwnableUpgradeableV2** (contract, `contracts/sy/contracts/core/libraries/BoringOwnableUpgradeableV2.sol`)

- inherits: `['BoringOwnableUpgradeableData', 'Initializable']`

```solidity
function transferOwnership(address newOwner, bool direct, bool renounce) public onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ if (direct) { // Checks require(newOwner != address(0) || renounce, "Ownable: zero address"); // Effects emit OwnershipTransferred(owner, newOwner); owner = newOwner; pendingOwner = address(0); } else { // Effects pendingOwner = newOwner; } }
```

**Definition of modifier `onlyOwner`:**
```solidity
{ require(msg.sender == owner, "Ownable: caller is not the owner"); _; }
```

### RPC query results

```
operational owner:   0x2ad631f72fb16d91c4953a7f4260a97c2fe2f31e
upgrade controller:  0x8119ec16f0573b7dac7c0cb94eb504fb32456ee1
resolution path:     admin:0xa28c08f165116587d4f3e708743b4dee155c5e64 -> owner:0x8119ec16f0573b7dac7c0cb94eb504fb32456ee1
resolution status:   ok_via_proxyadmin
```

---

## I072

- proxy: `0x312853485a41f76f20a14f927cd0ea676588936c` (Transparent)
- impl: `0xd5e165c91b576e72baa1c71746996ace81146a47`
- domain: Fee_Parameter / **target function: `setTreasury`**
- etherscan contract name: `PoolFactory`
- canonical signature: `setTreasury(address)`
- snapshot block: 25667385

### Contracts defining function `setTreasury` (1)

**PoolFactory** (contract, `contracts/PoolFactory.sol`)  <- LEAF (candidate final override)

- inherits: `['OwnableUpgradeable']`

```solidity
function setTreasury(address treasury_) external onlyOwner 
```

Applied modifiers: `['onlyOwner']`

body:
```solidity
{ require(treasury_ != address(0), "AIZ"); treasury = treasury_; emit TreasurySet(treasury_); }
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
operational owner:   0x43a43d3404eac5fa1ec4f4bb0879495d500e390b
upgrade controller:  0x223d59fa315d7693df4238d1a5748c964e615923
resolution path:     admin:0x223d59fa315d7693df4238d1a5748c964e615923
resolution status:   ok_admin_no_owner
```

---

## I073

- proxy: `0x4766913e7a519c1c6d7718e47688b256ca20d0cc` (Transparent)
- impl: `0xf7f9ad482550f04ad3e2fd7b78ed199ff6377dde`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `PaymentV1`
- canonical signature: `transferOwnership(address)`
- snapshot block: 25667385

### Contracts defining function `transferOwnership` (1)

**Ownable** (contract, `lib/openzeppelin-contracts/contracts/access/Ownable.sol`)

- inherits: `['Context']`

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
operational owner:   0xe5046a74855484d535d3a19a966a633736c26be8
upgrade controller:  0x07f3f77ae0a84533afdcfc30d05cc0260f21f2ae
resolution path:     admin:0x07f3f77ae0a84533afdcfc30d05cc0260f21f2ae
resolution status:   ok_eoa_admin
```

---

## I074

- proxy: `0x68592c5c98c4f4a8a4bc6da2121e65da3d1c0917` (Transparent)
- impl: `0x4b2bb29d769b0d2150ea65c6286ee421b338c28e`
- domain: Mint_Burn / **target function: `updateMasterMinter`**
- etherscan contract name: `FiatTokenV2_1_L1_Arbitrum`
- canonical signature: `updateMasterMinter(address)`
- snapshot block: 25667385

### Contracts defining function `updateMasterMinter` (1)

**FiatTokenV1** (contract, `src/v1/FiatTokenV1.sol`)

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
{ _checkOwner(); _; }
```

→ `_checkOwner()`:
```solidity
{ require(owner() == _msgSender(), "Ownable: caller is not the owner"); }
```

### RPC query results

```
operational owner:   0xabfd9948933b975ee9a668a57c776ecf73f6d840
upgrade controller:  nan
resolution path:     nan
resolution status:   no_admin_slot
```

---

## I075

- proxy: `0x691150d2776a524859124122ae76be1736cd95e4` (Transparent)
- impl: `0x3386f8bb9f7b707b583d729122b6c2720744011b`
- domain: Ownership_Role / **target function: `transferOwnership`**
- etherscan contract name: `Dao`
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
operational owner:   0x55b5b4cb250bcf77bc1a13254952067a810e1966
upgrade controller:  0xc198fb8d3645c0cc537a20b5b6cac5a5968a63fc
resolution path:     admin:0x27b4a5c36e1524e66f446ad97fa68292e03371a6 -> owner:0xc198fb8d3645c0cc537a20b5b6cac5a5968a63fc
resolution status:   ok_via_proxyadmin
```

---
