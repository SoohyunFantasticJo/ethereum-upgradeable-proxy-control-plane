# ABI Difference Classification - Chunk 07 / 20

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


## T0031

- proxy: `0xc1036d6bba2fe24c65823110b348ee80d3386acd` (Transparent)
- old impl: `0x672fb1c0f35dbd2074742765d23d18b80cbaaf22` - 5 non-view functions
- new impl: `0x5665f1f7ed2dcad5dc4cc9b41ca90bae9dee1a3a` - 5 non-view functions

**n_removed = 1**, **n_added = 1**

### removed signatures (1)

```
sendPrice((uint64,address)[])
```

### added signatures (1)

```
sendPrice((uint64,address)[],(uint32,address,uint256)[])
```

### Function names removed entirely (0)

```
(none)
```

### New function names (0)

```
(none)
```

### Same-name signature changes (1)

```
sendPrice
  old: ['sendPrice((uint64,address)[])']
  new: ['sendPrice((uint64,address)[],(uint32,address,uint256)[])']
```

---

## T0032

- proxy: `0xb3307c50f6047d5351c40ec1a04283b7e2daac9d` (Transparent)
- old impl: `0x8d8aaab05192165f39d2f8f58279383b7d60f840` - 34 non-view functions
- new impl: `0xdef510250d28fe35bf5e0bdc595cca8341fd70a7` - 34 non-view functions

**n_removed = 1**, **n_added = 1**

### removed signatures (1)

```
setLPBurnData(uint256,uint256,address)
```

### added signatures (1)

```
setLPBurnData(uint256,uint256,uint256,address)
```

### Function names removed entirely (0)

```
(none)
```

### New function names (0)

```
(none)
```

### Same-name signature changes (1)

```
setLPBurnData
  old: ['setLPBurnData(uint256,uint256,address)']
  new: ['setLPBurnData(uint256,uint256,uint256,address)']
```

---

## T0033

- proxy: `0xe793eaedc048b7441ed61b51acb5df107af996c2` (Transparent)
- old impl: `0x18c5f7536cb60d3b3fd14216142e8f7bba361895` - 24 non-view functions
- new impl: `0xddcdf3808a358cdaf66a1fe703b777deac9dfb54` - 24 non-view functions

**n_removed = 1**, **n_added = 1**

### removed signatures (1)

```
repurchase(uint256)
```

### added signatures (1)

```
repurchase(uint256,uint256)
```

### Function names removed entirely (0)

```
(none)
```

### New function names (0)

```
(none)
```

### Same-name signature changes (1)

```
repurchase
  old: ['repurchase(uint256)']
  new: ['repurchase(uint256,uint256)']
```

---

## T0034

- proxy: `0x02a9dcf4f4b166db60e0a279fb373be21d304a4a` (UUPS)
- old impl: `0xb579abd18ea1a43fed4ff59d692fc4d692458077` - 10 non-view functions
- new impl: `0xce41f91726719e2a9de5bb418644ccbc8a54a823` - 13 non-view functions

**n_removed = 1**, **n_added = 4**

### removed signatures (1)

```
initialize(address,(uint256,address,address,address))
```

### added signatures (4)

```
batchClaimRewards(address,uint48[],address,bytes[])
claimRewards(address,address,bytes)
initialize(address,address,(uint256,address,address,address,address))
setVault(address)
```

### Function names removed entirely (0)

```
(none)
```

### New function names (2)

```
batchClaimRewards, setVault
```

### Same-name signature changes (2)

```
claimRewards
  old: ['claimRewards(address,uint48,address,bytes)']
  new: ['claimRewards(address,address,bytes)', 'claimRewards(address,uint48,address,bytes)']
initialize
  old: ['initialize(address,(uint256,address,address,address))']
  new: ['initialize(address,address,(uint256,address,address,address,address))']
```

---

## T0035

- proxy: `0xe1f5c6fd86628e299955a84f44e2dfca47aaaaa4` (Transparent)
- old impl: `0x5e2b3a8b13acd0d5068c40618a4d56de32518f36` - 14 non-view functions
- new impl: `0x068d8c19cf10bc4a69f6c4a9ae9a48f6e251f3ed` - 14 non-view functions

**n_removed = 1**, **n_added = 1**

### removed signatures (1)

```
updatePaymentMode(address,uint256)
```

### added signatures (1)

```
updatePaymentMode(address,uint256,uint256)
```

### Function names removed entirely (0)

```
(none)
```

### New function names (0)

```
(none)
```

### Same-name signature changes (1)

```
updatePaymentMode
  old: ['updatePaymentMode(address,uint256)']
  new: ['updatePaymentMode(address,uint256,uint256)']
```

---
