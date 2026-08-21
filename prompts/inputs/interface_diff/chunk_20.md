# ABI Difference Classification - Chunk 20 / 20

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


## T0096

- proxy: `0x46d52e41c2f300bc82217ce22b920c34995204eb` (Transparent)
- old impl: `0x08d7e8ce124921caafd7670502379ced0065c832` - 29 non-view functions
- new impl: `0x420c99a4b0e4cb65c4cabf2b4d2526372aa1ac6e` - 30 non-view functions

**n_removed = 0**, **n_added = 1**

### removed signatures (0)

```
(none)
```

### added signatures (1)

```
initializeV2(address)
```

### Function names removed entirely (0)

```
(none)
```

### New function names (1)

```
initializeV2
```

### Same-name signature changes (0)

```
(none)
```

---

## T0097

- proxy: `0x5610297eb32542b8f13378fe7d783dcb1ac3b1a1` (UUPS)
- old impl: `0x9747e1ff73f1759217afd212dd36d21360d0880a` - 20 non-view functions
- new impl: `0x927a83c679a5e1a6435d6bfaef7f20d4db23e2cc` - 27 non-view functions

**n_removed = 0**, **n_added = 7**

### removed signatures (0)

```
(none)
```

### added signatures (7)

```
consolidateValidators(bytes,bytes,bytes)
donateAssets()
fundValidators(bytes,bytes)
rescueAssets()
setAdmin(address)
setFeePercent(uint16)
withdrawValidators(bytes,bytes)
```

### Function names removed entirely (0)

```
(none)
```

### New function names (7)

```
consolidateValidators, donateAssets, fundValidators, rescueAssets, setAdmin, setFeePercent, withdrawValidators
```

### Same-name signature changes (0)

```
(none)
```

---

## T0098

- proxy: `0x0c6937e884fcb4b376de1f957770e2e1f8262986` (UUPS)
- old impl: `0xcb17b589165f0fc94a4ff152f9c05edcfc0ef67f` - 23 non-view functions
- new impl: `0x201901be4211886b298ac1652b0e916f948f52f0` - 27 non-view functions

**n_removed = 0**, **n_added = 4**

### removed signatures (0)

```
(none)
```

### added signatures (4)

```
deposit(address,uint256,string,address)
moveAssetsToIsolatedBorrowerPool(address,address,uint256)
reinitialize(address[])
setIsolatedBorrowerPool(address,bool)
```

### Function names removed entirely (0)

```
(none)
```

### New function names (3)

```
moveAssetsToIsolatedBorrowerPool, reinitialize, setIsolatedBorrowerPool
```

### Same-name signature changes (1)

```
deposit
  old: ['deposit(address,uint256,string)']
  new: ['deposit(address,uint256,string)', 'deposit(address,uint256,string,address)']
```

---

## T0099

- proxy: `0x3c897aecd164ba40cd61b5877704c72f477e31cf` (UUPS)
- old impl: `0x6131d4900cd8dc328fb3cf6dffefbc628f02e7d9` - 2 non-view functions
- new impl: `0x7c009ae557234d094d798a03d21e3c1c1cad3b42` - 14 non-view functions

**n_removed = 0**, **n_added = 12**

### removed signatures (0)

```
(none)
```

### added signatures (12)

```
claimRewards(uint256)
delegate(uint256,address,address)
depositIntoGovernance(uint256)
finalizeWithdraw(uint256,address)
initiateWithdraw(uint256,address)
initiateWithdrawFromGovernance(uint256)
moveFundsBackToATP()
proposeWithLock(address)
stake(uint256,address,(uint256,uint256),(uint256,uint256,uint256,uint256),(uint256,uint256),bool)
stakeWithProvider(uint256,uint256,uint16,address,bool)
voteInGovernance(uint256,uint256,bool)
withdrawAllTokensToBeneficiary()
```

### Function names removed entirely (0)

```
(none)
```

### New function names (12)

```
claimRewards, delegate, depositIntoGovernance, finalizeWithdraw, initiateWithdraw, initiateWithdrawFromGovernance, moveFundsBackToATP, proposeWithLock, stake, stakeWithProvider, voteInGovernance, withdrawAllTokensToBeneficiary
```

### Same-name signature changes (0)

```
(none)
```

---

## T0100

- proxy: `0xf19f4490a7fccfef2dab8199acdb2dc1b9027c18` (Transparent)
- old impl: `0x39946ff7f4a0fe32f5b7cdcfc66c53c3d0360866` - 23 non-view functions
- new impl: `0xb6a54c66e25ca43c16ec589e8f8f34686436fced` - 24 non-view functions

**n_removed = 0**, **n_added = 1**

### removed signatures (0)

```
(none)
```

### added signatures (1)

```
setRedeemFeeRate(uint256)
```

### Function names removed entirely (0)

```
(none)
```

### New function names (1)

```
setRedeemFeeRate
```

### Same-name signature changes (0)

```
(none)
```

---
