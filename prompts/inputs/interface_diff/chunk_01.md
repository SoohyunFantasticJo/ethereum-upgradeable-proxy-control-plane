# ABI Difference Classification - Chunk 01 / 20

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


## T0001

- proxy: `0x82f5104b23ff2fa54c2345f821dac9369e9e0b26` (Transparent)
- old impl: `0xaf108ae0ad8700ac41346acb620e828c03bb8848` - 17 non-view functions
- new impl: `0x09bba67c316e59840699124a8dc0bbda6a2a9d59` - 26 non-view functions

**n_removed = 11**, **n_added = 20**

### removed signatures (11)

```
addToken(address)
addTvlModule(address)
cancelWithdrawalRequest()
delegateCall(address,bytes)
deposit(address,uint256[],uint256,uint256)
emergencyWithdraw(uint256[],uint256)
externalCall(address,bytes)
processWithdrawals(address[])
registerWithdrawal(address,uint256,uint256[],uint256,uint256,bool)
removeToken(address)
removeTvlModule(address)
```

### added signatures (20)

```
claim(address,address,uint256)
deposit(uint256,address)
deposit(uint256,address,address)
initialize((uint256,address,address,address,address,bool,bool,bool,string,string))
migrate(address)
migrateApproval(address,address)
migrateMultiple(address[])
mint(uint256,address)
pauseDeposits()
pauseWithdrawals()
pushIntoSymbiotic()
pushRewards(uint256,bytes)
redeem(uint256,address,address)
setDepositWhitelist(bool)
setDepositorWhitelistStatus(address,bool)
setFarm(uint256,(address,address,address,address,uint256))
setLimit(uint256)
unpauseDeposits()
unpauseWithdrawals()
withdraw(uint256,address,address)
```

### Function names removed entirely (10)

```
addToken, addTvlModule, cancelWithdrawalRequest, delegateCall, emergencyWithdraw, externalCall, processWithdrawals, registerWithdrawal, removeToken, removeTvlModule
```

### New function names (18)

```
claim, initialize, migrate, migrateApproval, migrateMultiple, mint, pauseDeposits, pauseWithdrawals, pushIntoSymbiotic, pushRewards, redeem, setDepositWhitelist, setDepositorWhitelistStatus, setFarm, setLimit, unpauseDeposits, unpauseWithdrawals, withdraw
```

### Same-name signature changes (1)

```
deposit
  old: ['deposit(address,uint256[],uint256,uint256)']
  new: ['deposit(uint256,address)', 'deposit(uint256,address,address)']
```

---

## T0002

- proxy: `0x7a74b6d3a07d3249ea2fbb58e47f0daf6d6a2ebf` (Transparent)
- old impl: `0x8d48fd51ffeb99b1ad1224038e46166cfc7d9de3` - 33 non-view functions
- new impl: `0x3ceddef5cbe54674fcbe1b4368a68b8d6a20fc46` - 31 non-view functions

**n_removed = 6**, **n_added = 4**

### removed signatures (6)

```
addToFeeWhitelist(address)
decreaseAllowance(address,uint256)
increaseAllowance(address,uint256)
removeFromFeeWhitelist(address)
updateFeeCollector(address)
updateWithdrawFee(uint256)
```

### added signatures (4)

```
setup()
updateMaximumProfitAsFee(uint256)
updateMinimumDepositLimit(uint256)
updateUniversalFee(uint256)
```

### Function names removed entirely (6)

```
addToFeeWhitelist, decreaseAllowance, increaseAllowance, removeFromFeeWhitelist, updateFeeCollector, updateWithdrawFee
```

### New function names (4)

```
setup, updateMaximumProfitAsFee, updateMinimumDepositLimit, updateUniversalFee
```

### Same-name signature changes (0)

```
(none)
```

---

## T0003

- proxy: `0x429554411c8f0aceec899100d3aaccf2707748b3` (Transparent)
- old impl: `0xfc4460e7da0f94dbb8b0171b1a9d373ab4559f7e` - 13 non-view functions
- new impl: `0x68de8884076e4a824704dcb5c7de032e80d42dc2` - 14 non-view functions

**n_removed = 2**, **n_added = 3**

### removed signatures (2)

```
claimRewards(uint256)
initiateWithdrawRewards()
```

### added signatures (3)

```
completeUnstaking((address,address,address,uint256,uint32,address[],uint256[]),address[],uint256)
delegateTo(address,(bytes,uint256),bytes32)
initiateUnstaking((address[],uint256[],address))
```

### Function names removed entirely (2)

```
claimRewards, initiateWithdrawRewards
```

### New function names (3)

```
completeUnstaking, delegateTo, initiateUnstaking
```

### Same-name signature changes (0)

```
(none)
```

---

## T0004

- proxy: `0xda4d2152b2230e33c80b0a88b7c28b1c464ee3c2` (Transparent)
- old impl: `0xa23e6f6a7eb0c7c0fa4369a4eb1bdaf4ac07302f` - 28 non-view functions
- new impl: `0x52367e2c45f8d6d7168da47819ca6c49dacb093d` - 28 non-view functions

**n_removed = 1**, **n_added = 1**

### removed signatures (1)

```
_collect()
```

### added signatures (1)

```
collect()
```

### Function names removed entirely (1)

```
_collect
```

### New function names (1)

```
collect
```

### Same-name signature changes (0)

```
(none)
```

---

## T0005

- proxy: `0x05fa779ce734d3d0569269c184d4aecdcd26ce38` (Transparent)
- old impl: `0x020942d58adccabe76cc3b84b914788440883d09` - 27 non-view functions
- new impl: `0x51eb0951f6d310c86178f35e525c9bde57aa88c2` - 21 non-view functions

**n_removed = 7**, **n_added = 1**

### removed signatures (7)

```
__PendleVoteManagerMainChain_init(address,address,address,address,address)
addPool(address,uint16)
forcePopLastPool()
forceSetMarketPID(address,uint256)
setBribeManager(address)
setRemoteDelegate(address,bool)
updateAllowedOperator(address,bool)
```

### added signatures (1)

```
addPool(address,uint256)
```

### Function names removed entirely (6)

```
__PendleVoteManagerMainChain_init, forcePopLastPool, forceSetMarketPID, setBribeManager, setRemoteDelegate, updateAllowedOperator
```

### New function names (0)

```
(none)
```

### Same-name signature changes (1)

```
addPool
  old: ['addPool(address,uint16)']
  new: ['addPool(address,uint256)']
```

---
