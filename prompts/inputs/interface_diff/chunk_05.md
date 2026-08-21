# ABI Difference Classification - Chunk 05 / 20

Classify each of the following 5 records individually.

## Classification criteria

| Class | Condition |
|---|---|
| NO_CHANGE | removed 0, added 0 |
| ADDITION_ONLY | removed 0, added >= 1 |
| FUNCTION_REMOVED | at least one function name disappears entirely and added = 0 |
| SIGNATURE_CHANGED | the function name remains but parameters change, no function name disappears, and added = 0 |
| MIXED_ADD_REMOVE | removals and additions are both present |
| INCONCLUSIVE | classification is not possible, for example because an ABI is unavailable |

**Precedence rule:** If both removals and additions are present, always assign MIXED_ADD_REMOVE.
Even when a function name disappears, do not assign FUNCTION_REMOVED if any addition is present.

## Output format

For each record, respond in exactly the following format.
**Copy n_removed and n_added exactly from the supplied data.**
The copied fields are used for integrity checks; a record is invalid if they are incorrect.

```
T0001 | MIXED_ADD_REMOVE | h | n_removed=11 | n_added=20 | 11 removals and 20 additions coexist
```

Field order: `transition_id | class | confidence(h/m/l) | n_removed=N | n_added=N | reason`

Output exactly 5 lines in this format and no additional explanation.

---


## T0021

- proxy: `0x8d8e7a5f27e7d4a6dcf5a071a733f3d94b02755a` (Transparent)
- old impl: `0x22e4723284976814d905f59d3dec6987e65db59c` - 20 non-view functions
- new impl: `0x85a72746f4ff8fa46fe0f91b98e0f5ee43efd06c` - 24 non-view functions

**n_removed = 18**, **n_added = 22**

### removed signatures (18)

```
__PolicyBookFacade_init(address,address,uint256)
addLiquidity(uint256)
addLiquidityAndStake(uint256,uint256)
addLiquidityAndStakeFor(address,uint256,uint256)
addLiquidityFromDistributorFor(address,uint256)
buyPolicy(uint256,uint256)
buyPolicyFor(address,uint256,uint256)
buyPolicyFromDistributor(uint256,uint256,address)
buyPolicyFromDistributorFor(address,uint256,uint256,address)
deployLeverageFundsAfterRebalance(uint256,uint8)
deployVirtualFundsAfterRebalance(uint256)
forceUpdateBMICoverStakingRewardMultiplier()
reevaluateProvidedLeverageStable()
requestWithdrawal(uint256)
setMPLs(uint256,uint256)
setRebalancingThreshold(uint256)
setSafePricingModel(bool)
withdrawLiquidity()
```

### added signatures (22)

```
__PolicyBook_init(address,uint8,string,string)
addLiquidity(address,address,uint256,uint256)
addLiquidityFor(address,uint256)
approve(address,uint256)
buyPolicy(address,address,uint256,uint256,uint256,address)
commitClaim(address,uint256,uint8)
commitWithdrawnClaim(address)
decreaseAllowance(address,uint256)
endActivePolicy(address)
increaseAllowance(address,uint256)
permit(address,address,uint256,uint256,uint8,bytes32,bytes32)
requestWithdrawal(uint256,address)
setPolicyBookFacade(address)
submitAppealAndInitializeVoting(string)
submitClaimAndInitializeVoting(string)
transfer(address,uint256)
transferFrom(address,address,uint256)
unlockTokens()
updateEpochsInfo()
updateLiquidity(uint256)
whitelist(bool)
withdrawLiquidity(address)
```

### Function names removed entirely (14)

```
__PolicyBookFacade_init, addLiquidityAndStake, addLiquidityAndStakeFor, addLiquidityFromDistributorFor, buyPolicyFor, buyPolicyFromDistributor, buyPolicyFromDistributorFor, deployLeverageFundsAfterRebalance, deployVirtualFundsAfterRebalance, forceUpdateBMICoverStakingRewardMultiplier, reevaluateProvidedLeverageStable, setMPLs, setRebalancingThreshold, setSafePricingModel
```

### New function names (18)

```
__PolicyBook_init, addLiquidityFor, approve, commitClaim, commitWithdrawnClaim, decreaseAllowance, endActivePolicy, increaseAllowance, permit, setPolicyBookFacade, submitAppealAndInitializeVoting, submitClaimAndInitializeVoting, transfer, transferFrom, unlockTokens, updateEpochsInfo, updateLiquidity, whitelist
```

### Same-name signature changes (4)

```
addLiquidity
  old: ['addLiquidity(uint256)']
  new: ['addLiquidity(address,address,uint256,uint256)']
buyPolicy
  old: ['buyPolicy(uint256,uint256)']
  new: ['buyPolicy(address,address,uint256,uint256,uint256,address)']
requestWithdrawal
  old: ['requestWithdrawal(uint256)']
  new: ['requestWithdrawal(uint256,address)']
withdrawLiquidity
  old: ['withdrawLiquidity()']
  new: ['withdrawLiquidity(address)']
```

---

## T0022

- proxy: `0xa656327cafd497f98f8744a0cea3a17e0a7df4df` (Transparent)
- old impl: `0xf4c28978dc2e1432937d6b899c8040c675fcee3e` - 22 non-view functions
- new impl: `0xe80564e8f58da9ad7d58cd56f77885c65b838c9c` - 21 non-view functions

**n_removed = 2**, **n_added = 1**

### removed signatures (2)

```
lockPosition(uint256,uint256,bool)
lockPositionChild(uint256,uint256,uint256,bytes,bool)
```

### added signatures (1)

```
lockPositionChild(uint256,uint256,uint256,bytes,bool,uint256)
```

### Function names removed entirely (1)

```
lockPosition
```

### New function names (0)

```
(none)
```

### Same-name signature changes (1)

```
lockPositionChild
  old: ['lockPositionChild(uint256,uint256,uint256,bytes,bool)']
  new: ['lockPositionChild(uint256,uint256,uint256,bytes,bool,uint256)']
```

---

## T0023

- proxy: `0x5aa024edcc1c43faf9a76f95b19bd7fea0003c34` (Transparent)
- old impl: `0xa687e8e5ef2877f35baee5db4f18c7bf65f28ca5` - 35 non-view functions
- new impl: `0xb8655371415300697a0f83beb227b0e87cf4f70a` - 35 non-view functions

**n_removed = 1**, **n_added = 1**

### removed signatures (1)

```
initialize(address,address,address,uint256,uint256,uint256[][3],uint256,address,bool,uint256)
```

### added signatures (1)

```
buyWithUSDCWERT(address,uint256,bool)
```

### Function names removed entirely (1)

```
initialize
```

### New function names (1)

```
buyWithUSDCWERT
```

### Same-name signature changes (0)

```
(none)
```

---

## T0024

- proxy: `0x0ed8385365adffc23350e92423c3844b07761087` (UUPS)
- old impl: `0xa1abf4ef6eb0324b613dc05420e1f768ed705ae2` - 9 non-view functions
- new impl: `0x9fd0f977f2e9db560419ef8bf6a887703f2d04f0` - 5 non-view functions

**n_removed = 5**, **n_added = 1**

### removed signatures (5)

```
initialize()
renounceOwnership()
transferOwnership(address)
upgradeTo(address)
upgradeToAndCall(address,bytes)
```

### added signatures (1)

```
withdrawReth(address,uint256)
```

### Function names removed entirely (5)

```
initialize, renounceOwnership, transferOwnership, upgradeTo, upgradeToAndCall
```

### New function names (1)

```
withdrawReth
```

### Same-name signature changes (0)

```
(none)
```

---

## T0025

- proxy: `0x32b06756c3308fa66e072cac91313050a45d0943` (Transparent)
- old impl: `0x3f780e4fb4dbbadf87343988854de4c80c11925f` - 16 non-view functions
- new impl: `0xd8b17c8100d54ca09433b721a8fe193ab8d1508f` - 16 non-view functions

**n_removed = 7**, **n_added = 7**

### removed signatures (7)

```
burn(address,uint256)
claim()
setAccrualTime(uint256)
setBaseCapacity(uint256)
setPlotCapacity(uint256)
stake(uint256,uint256[],uint256[])
withdraw(uint256,uint256[],uint256[])
```

### added signatures (7)

```
cancelRequest((uint256,address),bytes)
pause()
setAuthorizedSigner(address)
setRequestDuration(uint256)
stake((uint256,address,uint256,uint256[],uint256[],uint256),bytes)
unpause()
withdraw((uint256,address,uint256,uint256[],uint256[],uint256),bytes)
```

### Function names removed entirely (5)

```
burn, claim, setAccrualTime, setBaseCapacity, setPlotCapacity
```

### New function names (5)

```
cancelRequest, pause, setAuthorizedSigner, setRequestDuration, unpause
```

### Same-name signature changes (2)

```
stake
  old: ['stake(uint256,uint256[],uint256[])']
  new: ['stake((uint256,address,uint256,uint256[],uint256[],uint256),bytes)']
withdraw
  old: ['withdraw(uint256,uint256[],uint256[])']
  new: ['withdraw((uint256,address,uint256,uint256[],uint256[],uint256),bytes)']
```

---
