# PBS False-Negative Audit - Chunk 16 / 20

Classify each of the following 5 records individually.

These functions were classified by the automated pipeline as **not owner-gated**.
The objective is to identify records that were actually owner-gated but missed by the pipeline.
The automated classification is withheld.

## Classification criteria

| Class | Condition |
|---|---|
| OWNER_GATED | the modifier or function body ultimately resolves to owner(), _owner, or an owner state-variable comparison |
| ROLE_GATED | role-based authorization such as onlyRole or hasRole |
| MSGSENDER_SPECIFIC | msg.sender is compared with a specific non-owner address or mapping |
| SELF_SERVICE | the caller acts only on the caller's own assets or position |
| PUBLIC_UNGATED | no caller access-control check is present |
| INTERNAL | internal / private |
| NOT_IN_SOURCE | the target function cannot be found in the source |
| INCONCLUSIVE | the verdict cannot be determined |

**Important**
- `require(msg.sender == owner)` is OWNER_GATED.
- `require(msg.sender == someOtherAddress)` is MSGSENDER_SPECIFIC.
- `_burn(msg.sender, amount)` is SELF_SERVICE when it affects only the caller's assets.
- Inspect all modifiers when several are attached.
- Follow helper definitions such as `_checkOwner()`.

## Output format

```
F001 | OWNER_GATED | h | contract=MyToken | evidence=require(msg.sender == owner) | direct comparison with the owner state variable
```

Fields: `fp_id | class | confidence(h/m/l) | contract=X | evidence=key code | reason`

Copy the `contract=` name exactly from the supplied data.
Output exactly 5 lines in this format and no additional explanation.

---


## F076

- proxy: `0x4766913e7a519c1c6d7718e47688b256ca20d0cc`
- impl: `0xf7f9ad482550f04ad3e2fd7b78ed199ff6377dde`
- domain: Pause / **target function: `pause`**

### Definitions of function `pause` (1 contracts)

**Pausable** (contract, `src/common/Pausable.sol`)

```solidity
function pause() external virtual onlyPauser 
```

modifier: `['onlyPauser']`

body:
```solidity
{ _pause(); }
```

**modifier `onlyPauser`:**
```solidity
{ require(_msgSender() == pauser, "Pausable: caller is not the pauser"); _; }
```

→ `_msgSender()`:
```solidity
{ return msg.sender; }
```


---

## F077

- proxy: `0xf51551afd112a50fc5eda0454111078fe6e6096e`
- impl: `0xd29ed48868e393248645680ee4432999812eb30e`
- domain: Pause / **target function: `unpause`**

### Definitions of function `unpause` (2 contracts)

**AbsInbox** (contract, `src/bridge/AbsInbox.sol`)

```solidity
function unpause() external onlyRollupOrOwner 
```

modifier: `['onlyRollupOrOwner']`

body:
```solidity
{ _unpause(); }
```

**modifier `onlyRollupOrOwner`:**
```solidity
{ IOwnable rollup = bridge.rollup(); if (msg.sender != address(rollup)) { address rollupOwner = rollup.owner(); if (msg.sender != rollupOwner) { revert NotRollupOrOwner(msg.sender, address(rollup), rollupOwner); } } _; }
```

**IInboxBase** (interface, `src/bridge/IInboxBase.sol`)

```solidity
function unpause() external;
```

(declaration only)


---

## F078

- proxy: `0xfe8de16f2663c61187c1e15fb04d773e6ac668cc`
- impl: `0xd0402b29d7bbafebbcee32970cac3a5234b8515d`
- domain: Pause / **target function: `unpause`**

### Definitions of function `unpause` (2 contracts)

**Pausable** (contract, `contracts/access/Pausable.sol`)

```solidity
function unpause() external onlyPauseAdmin 
```

modifier: `['onlyPauseAdmin']`

body:
```solidity
{ _unpause(); }
```

**modifier `onlyPauseAdmin`:**
```solidity
{ _onlyRole(pauseAdminRole(), msg.sender); _; }
```

→ `_onlyRole()`:
```solidity
{ require(accessControl.hasRole(role, account), "WMAC: hasnt role"); }
```

**IMToken** (interface, `contracts/interfaces/IMToken.sol`)  ← LEAF

```solidity
function unpause() external;
```

(declaration only)


---

## F079

- proxy: `0x883860178f95d0c82413edc1d6de530cb4771d55`
- impl: `0xaaf173e6b65aa4473c830edb402d26b7a33c5e94`
- domain: Pause / **target function: `unpause`**

### Definitions of function `unpause` (2 contracts)

**Rewards** (contract, `contracts/client-incentives/Rewards.sol`)  ← LEAF

```solidity
function unpause() public onlyOwnerOrAdmin 
```

modifier: `['onlyOwnerOrAdmin']`

body:
```solidity
{ _unpause(); }
```

**modifier `onlyOwnerOrAdmin`:**
```solidity
{ RewardsStorage storage $ = _getRewardsStorage(); if (!(owner() == _msgSender() || $.admin == _msgSender())) revert OnlyOwnerOrAdmin(); _; }
```

→ `_getRewardsStorage()`:
```solidity
{ assembly { $.slot := RewardsStorageLocation } }
```

**INounsAuctionHouseV2** (interface, `contracts/interfaces/INounsAuctionHouseV2.sol`)  ← LEAF

```solidity
function unpause() external;
```

(declaration only)


---

## F080

- proxy: `0x2fb6256b066f4631580fbd25dde42f49dbae674c`
- impl: `0x0000cac5cd8e6c712ee5e2e128ade3587268a0a2`
- domain: Pause / **target function: `freezeDefaultCreators`**

### Definitions of function `freezeDefaultCreators` (1 contracts)

**ERC721Base** (contract, `contracts/test/token/erc721/recomet-erc721/ERC721Base.sol`)

```solidity
function freezeDefaultCreators() external onlyAdminOrOwner 
```

modifier: `['onlyAdminOrOwner']`

body:
```solidity
{ _freezeDefaultCreators(); }
```

**modifier `onlyAdminOrOwner`:**
```solidity
{ address sender = _msgSender(); (bool isValid, string memory errorMessage) = _validateAdminOrOwner( sender ); require(isValid, errorMessage); _; }
```

→ `_msgSender()`:
```solidity
{ return super._msgSender(); }
```


---
