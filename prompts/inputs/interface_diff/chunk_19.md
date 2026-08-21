# ABI Difference Classification - Chunk 19 / 20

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


## T0091

- proxy: `0x6efc003d3f3658383f06185503340c2cf27a57b6` (Transparent)
- old impl: `0x14f775cd820e78d008a6322ac18f093b348697e2` - 29 non-view functions
- new impl: `0xc78675cc6c604b53d5b030564c04a483c9cc9dae` - 30 non-view functions

**n_removed = 0**, **n_added = 1**

### removed signatures (0)

```
(none)
```

### added signatures (1)

```
initializeV5()
```

### Function names removed entirely (0)

```
(none)
```

### New function names (1)

```
initializeV5
```

### Same-name signature changes (0)

```
(none)
```

---

## T0092

- proxy: `0x6c60779fbe1c304b38df569cc0cb1fc79349be3b` (Transparent)
- old impl: `0x10fc7e5af0abeeb42f947a15d1fdbcc9651c4f55` - 19 non-view functions
- new impl: `0x0fdb7356bb5c2a92eae65ea4c1842d9c02bd231e` - 20 non-view functions

**n_removed = 0**, **n_added = 1**

### removed signatures (0)

```
(none)
```

### added signatures (1)

```
forceUpdateBMICoverStakingRewardMultiplier()
```

### Function names removed entirely (0)

```
(none)
```

### New function names (1)

```
forceUpdateBMICoverStakingRewardMultiplier
```

### Same-name signature changes (0)

```
(none)
```

---

## T0093

- proxy: `0xa1e2481a9cd0cb0447eeb1cbc26f1b3fff3bec20` (UUPS)
- old impl: `0x4cbd824685f1e21b119f230b54d65c5a7d2a5330` - 17 non-view functions
- new impl: `0xade2ef0101278fe11490f2ee2aad7915a094ade9` - 18 non-view functions

**n_removed = 0**, **n_added = 1**

### removed signatures (0)

```
(none)
```

### added signatures (1)

```
claimFor(uint256,address,address,uint256,bytes)
```

### Function names removed entirely (0)

```
(none)
```

### New function names (1)

```
claimFor
```

### Same-name signature changes (0)

```
(none)
```

---

## T0094

- proxy: `0xb66a603f4cfe17e3d27b87a8bfcad319856518b8` (Transparent)
- old impl: `0x588da869464f8c8eafa264f5b446e6c9bd4543ac` - 12 non-view functions
- new impl: `0x8cb617a1e1cac6724d6b934ae5c5fd1db2037666` - 16 non-view functions

**n_removed = 0**, **n_added = 4**

### removed signatures (0)

```
(none)
```

### added signatures (4)

```
addMinter(address)
addMinters(address[])
removeMinter(address)
setBaseURI(string)
```

### Function names removed entirely (0)

```
(none)
```

### New function names (4)

```
addMinter, addMinters, removeMinter, setBaseURI
```

### Same-name signature changes (0)

```
(none)
```

---

## T0095

- proxy: `0xe793eaedc048b7441ed61b51acb5df107af996c2` (Transparent)
- old impl: `0xce9552002c44446097434350be026c7e08fc6f30` - 19 non-view functions
- new impl: `0xd1d06567db5952883b4bd0959aa21a12222d4e00` - 20 non-view functions

**n_removed = 0**, **n_added = 1**

### removed signatures (0)

```
(none)
```

### added signatures (1)

```
flashStrategyFromStandardStrategy(uint256[],uint256,uint256,bytes,bytes)
```

### Function names removed entirely (0)

```
(none)
```

### New function names (1)

```
flashStrategyFromStandardStrategy
```

### Same-name signature changes (0)

```
(none)
```

---
