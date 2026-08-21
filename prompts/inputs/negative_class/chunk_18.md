# PBS False-Negative Audit - Chunk 18 / 20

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


## F086

- proxy: `0x813d0b40cf2022ccaf7451220abe7c7efb01d0ee`
- impl: `0x7a776fe72e75fece6ecab154e823b30f28653caa`
- domain: Pause / **target function: `pause`**

### Definitions of function `pause` (1 contracts)

**VerifyingPaymaster** (contract, `src/VerifyingPaymaster.sol`)  ← LEAF

```solidity
function pause() external onlyPauser 
```

modifier: `['onlyPauser']`

body:
```solidity
{ entryPoint = IEntryPoint(address(0)); }
```

**modifier `onlyPauser`:**
```solidity
{ require(msg.sender == pauser, InvalidPauser(msg.sender)); _; }
```


---

## F087

- proxy: `0x5f7e306c0b484ed13bea0973b6d16afc1b24c80e`
- impl: `0x9ca2e31552dc1271cbff97432769d17b0dcdb762`
- domain: Treasury / **target function: `withdrawEthToFeesCollector`**

### Definitions of function `withdrawEthToFeesCollector` (1 contracts)

**JAave** (contract, `/USER/Documents/DeFi/tranche-aave-protocol/contracts/JAave.sol`)  ← LEAF

```solidity
function withdrawEthToFeesCollector(uint256 _amount) external onlyAdmins 
```

modifier: `['onlyAdmins']`

body:
```solidity
{ TransferETHHelper.safeTransferETH(feesCollectorAddress, _amount); }
```

**modifier `onlyAdmins`:**
```solidity
{ require(IJAdminTools(adminToolsAddress).isAdmin(msg.sender), "JAave: not an Admin"); _; }
```


---

## F088

- proxy: `0x7e6e3efc9a69b06646a7227ddce396173129c98c`
- impl: `0x8ccd28b05cfc3d9082aaed8724753949b3531da3`
- domain: Treasury / **target function: `withdrawCollateral`**

### Definitions of function `withdrawCollateral` (3 contracts)

**Core** (contract, `contracts/core/Core.sol`)  ← LEAF

```solidity
function withdrawCollateral(uint256 loanId, uint256 collateralAmount) external onlyBoutique whenNotPaused 
```

modifier: `['onlyBoutique']`

body:
```solidity
{ Data.Loan storage loan = _getAndCheckLoan(loanId); loan.collateralAmount -= collateralAmount; emit LoanCollateralWithdrew(loanId, collateralAmount); }
```

**modifier `onlyBoutique`:**
```solidity
{ _checkBoutique(); _; }
```

→ `_checkBoutique()`:
```solidity
{ CoreStorage storage $ = _getCoreStorage(); uint256 length = $._boutiques.length; for (uint256 i; i < length;) { if ($._boutiques[i] == _msgSender()) return; unchecked { ++i; } } revert Errors.Boutiq
```

**IBoutique** (interface, `contracts/interfaces/IBoutique.sol`)  ← LEAF

```solidity
function withdrawCollateral(uint256 loanId, uint256 collateralAmount) external;
```

(declaration only)

**ICorePool** (interface, `contracts/interfaces/ICorePool.sol`)

```solidity
function withdrawCollateral(uint256 loanId, uint256 collateralAmount) external;
```

(declaration only)


---

## F089

- proxy: `0xf52834404a51f5af1cdbeedaa95b60c8b2187ba0`
- impl: `0xc3d127c37957492955c11e15ccf1d2f20010230f`
- domain: Treasury / **target function: `withdrawAA`**

### Definitions of function `withdrawAA` (1 contracts)

**IdleCDO** (contract, `contracts/IdleCDO.sol`)

```solidity
function withdrawAA(uint256 _amount) external returns (uint256) 
```

modifier: `[]`

body:
```solidity
{ require(!paused() || allowAAWithdraw, '3'); return _withdraw(_amount, AATranche); }
```

Body checks:
```solidity
require(!paused() || allowAAWithdraw, '3');
```


---

## F090

- proxy: `0x37f3855ef805739189cc2dd9f1435a6cd8af87ce`
- impl: `0x195e970a68e14ebe8d27cdf92286443cd8122eb2`
- domain: Treasury / **target function: `withdrawERC20`**

### Definitions of function `withdrawERC20` (1 contracts)

**Balance** (contract, `src/Balance.sol`)  ← LEAF

```solidity
function withdrawERC20(address tokenContractAddress, uint256 amount) external onlyWithdrawalAddress 
```

modifier: `['onlyWithdrawalAddress']`

body:
```solidity
{ IERC20Upgradeable token = IERC20Upgradeable(tokenContractAddress); require(token.balanceOf(address(this)) >= amount, "Insufficient Token balance in the contract"); token.safeTransfer(_withdrawalAddress, amount); }
```

**modifier `onlyWithdrawalAddress`:**
```solidity
{ require(msg.sender == _withdrawalAddress, "Caller is not the withdrawal address"); _; }
```

Body checks:
```solidity
require(token.balanceOf(address(this)) >= amount, "Insufficient Token balance in the contract");
```


---
