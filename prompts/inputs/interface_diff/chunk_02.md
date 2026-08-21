# ABI Difference Classification - Chunk 02 / 20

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


## T0006

- proxy: `0x3364f53cb866762aef66deef2a6b1a17c1f17f46` (Transparent)
- old impl: `0x5c18f45c4c62b0687425598579b026b90785c28e` - 28 non-view functions
- new impl: `0x90b51bc7bc88b7ed29d21b2896f9d07567041a7c` - 26 non-view functions

**n_removed = 3**, **n_added = 1**

### removed signatures (3)

```
flashRepay(address,address,uint256,uint256)
leverage(address,address,address,uint256,uint256,uint256)
updateSwapper(address)
```

### added signatures (1)

```
updateSmartFarmingManager(address)
```

### Function names removed entirely (3)

```
flashRepay, leverage, updateSwapper
```

### New function names (1)

```
updateSmartFarmingManager
```

### Same-name signature changes (0)

```
(none)
```

---

## T0007

- proxy: `0x8d8e7a5f27e7d4a6dcf5a071a733f3d94b02755a` (Transparent)
- old impl: `0x6d59e804adbfd88e788485dcff28a976cd7c00b4` - 24 non-view functions
- new impl: `0x2ba356c93ecc0f333b519c5db7514a65aed4de28` - 23 non-view functions

**n_removed = 2**, **n_added = 1**

### removed signatures (2)

```
submitAppealAndInitializeVoting(string,uint256)
submitClaimAndInitializeVoting(string,uint256)
```

### added signatures (1)

```
removeLiquidity(address)
```

### Function names removed entirely (2)

```
submitAppealAndInitializeVoting, submitClaimAndInitializeVoting
```

### New function names (1)

```
removeLiquidity
```

### Same-name signature changes (0)

```
(none)
```

---

## T0008

- proxy: `0x69b017beed352ee0e55d453ee359889795ed4247` (UUPS)
- old impl: `0x14b2c444e1d1d45f11ebc98b294a156ce3b8f3d9` - 27 non-view functions
- new impl: `0x5eb5babcefea846b220c82f222f00df95934f5f0` - 26 non-view functions

**n_removed = 1**, **n_added = 0**

### removed signatures (1)

```
zoraFeeForAmount(uint256)
```

### added signatures (0)

```
(none)
```

### Function names removed entirely (1)

```
zoraFeeForAmount
```

### New function names (0)

```
(none)
```

### Same-name signature changes (0)

```
(none)
```

---

## T0009

- proxy: `0xde204e5a060ba5d3b63c7a4099712959114c2d48` (Transparent)
- old impl: `0xc3630b805f10e91c2de084ac26c66bcd91f3d3fe` - 24 non-view functions
- new impl: `0x99c10a7abd93b2db6d1a2271e69f268a2c356b80` - 24 non-view functions

**n_removed = 1**, **n_added = 1**

### removed signatures (1)

```
initializeExistingPoolsByMarket(address[])
```

### added signatures (1)

```
setAuction(address)
```

### Function names removed entirely (1)

```
initializeExistingPoolsByMarket
```

### New function names (1)

```
setAuction
```

### Same-name signature changes (0)

```
(none)
```

---

## T0010

- proxy: `0xdf7806eaa13497efffdb1541d6b0fdd1a9566fd0` (Transparent)
- old impl: `0xd7f9cd4ba1e0cb712ae9e9cfaea1dbfe330b717f` - 19 non-view functions
- new impl: `0xb29ab4e099bc23dd10aef159b81d779b7da10064` - 18 non-view functions

**n_removed = 4**, **n_added = 3**

### removed signatures (4)

```
addLocks(uint256[],(address,uint256,uint256)[])
applyLTVBoost(uint256[],uint256[])
finalizeUpgrade(address,(uint128,uint128),(uint128,uint128),(uint128,uint128),(uint128,uint128),(uint128,uint128))
setJPEGLockedRateIncrease((uint128,uint128))
```

### added signatures (3)

```
applyLTVBoost(uint256[],uint256[],uint128[])
finalizeUpgrade(uint128,uint256[])
setJPEGLockedMaxRateIncrease((uint128,uint128))
```

### Function names removed entirely (2)

```
addLocks, setJPEGLockedRateIncrease
```

### New function names (1)

```
setJPEGLockedMaxRateIncrease
```

### Same-name signature changes (2)

```
applyLTVBoost
  old: ['applyLTVBoost(uint256[],uint256[])']
  new: ['applyLTVBoost(uint256[],uint256[],uint128[])']
finalizeUpgrade
  old: ['finalizeUpgrade(address,(uint128,uint128),(uint128,uint128),(uint128,uint128),(uint128,uint128),(uint128,uint128))']
  new: ['finalizeUpgrade(uint128,uint256[])']
```

---
