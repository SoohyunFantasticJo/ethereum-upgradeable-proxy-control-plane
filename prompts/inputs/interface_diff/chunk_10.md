# ABI Difference Classification - Chunk 10 / 20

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


## T0046

- proxy: `0x71e8225a38d0caa22108afc5a09dcfe47c3bcba2` (Transparent)
- old impl: `0x9831fcd763eabee5a89a02a3af193c5b1cd3255e` - 15 non-view functions
- new impl: `0x16aa47534622a0e89c79496e6d738834d5c2d010` - 18 non-view functions

**n_removed = 1**, **n_added = 4**

### removed signatures (1)

```
mint(string,bytes,uint256)
```

### added signatures (4)

```
initializeV2()
mint(string,bytes,uint256,bool)
setAllowedFreeMints(address,uint256)
setMorphBlackLocker(address)
```

### Function names removed entirely (0)

```
(none)
```

### New function names (3)

```
initializeV2, setAllowedFreeMints, setMorphBlackLocker
```

### Same-name signature changes (1)

```
mint
  old: ['mint(string,bytes,uint256)']
  new: ['mint(string,bytes,uint256,bool)']
```

---

## T0047

- proxy: `0xee679cbe271c0a638dd0d4800031d9750237e407` (Transparent)
- old impl: `0x0bc7b78bb5d1edcf82319effe07ff73e56cab4d0` - 29 non-view functions
- new impl: `0x2d2f6c1496b13292d1b52f21c6fb954c01f73681` - 29 non-view functions

**n_removed = 1**, **n_added = 1**

### removed signatures (1)

```
saleOne((uint256[],uint256[],uint256[],uint256[],uint256[],uint256[],uint256[],uint256[]))
```

### added signatures (1)

```
saleOne((uint256[],uint256[],uint256[],uint256[],uint256[],uint256[],uint256[],uint256[],uint256[],uint256[]))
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
saleOne
  old: ['saleOne((uint256[],uint256[],uint256[],uint256[],uint256[],uint256[],uint256[],uint256[]))']
  new: ['saleOne((uint256[],uint256[],uint256[],uint256[],uint256[],uint256[],uint256[],uint256[],uint256[],uint256[]))']
```

---

## T0048

- proxy: `0xbe1f842e7e0afd2c2322aae5d34ba899544b29db` (UUPS)
- old impl: `0x80b0486a9d985f3ad918c9b1b1e19d724a1c99b7` - 13 non-view functions
- new impl: `0xaa7448de2be3ebdf9b5b0fa614accd119b3898bc` - 13 non-view functions

**n_removed = 2**, **n_added = 2**

### removed signatures (2)

```
burn(address,address,uint256,uint256)
transferOnLiquidation(address,address,uint256,uint256)
```

### added signatures (2)

```
burn(address,address,uint256,uint256,uint256)
transferOnLiquidation(address,address,uint256,uint256,uint256)
```

### Function names removed entirely (0)

```
(none)
```

### New function names (0)

```
(none)
```

### Same-name signature changes (2)

```
burn
  old: ['burn(address,address,uint256,uint256)']
  new: ['burn(address,address,uint256,uint256,uint256)']
transferOnLiquidation
  old: ['transferOnLiquidation(address,address,uint256,uint256)']
  new: ['transferOnLiquidation(address,address,uint256,uint256,uint256)']
```

---

## T0049

- proxy: `0xb6713e65d290f95ef69abba2f948eea84d05949a` (Transparent)
- old impl: `0xa682937781ca18918fd46c0844f267760416afe8` - 12 non-view functions
- new impl: `0x5b2013b35c15e9e98bc70858be9a453b4e45a33e` - 12 non-view functions

**n_removed = 2**, **n_added = 2**

### removed signatures (2)

```
addPool(address,address,uint256,uint256,uint256,uint256)
updatePool(uint256,address,uint256,uint256,uint256)
```

### added signatures (2)

```
addPool(address,address,uint256,uint256,uint256,uint256,bool)
updatePool(uint256,address,uint256,uint256,uint256,bool)
```

### Function names removed entirely (0)

```
(none)
```

### New function names (0)

```
(none)
```

### Same-name signature changes (2)

```
addPool
  old: ['addPool(address,address,uint256,uint256,uint256,uint256)']
  new: ['addPool(address,address,uint256,uint256,uint256,uint256,bool)']
updatePool
  old: ['updatePool(uint256,address,uint256,uint256,uint256)']
  new: ['updatePool(uint256,address,uint256,uint256,uint256,bool)']
```

---

## T0050

- proxy: `0x7c2a19e54e48718f6c60908a9cff3396e4ea1eba` (Transparent)
- old impl: `0x359424a81392588206cbb33159d6aebc292cb404` - 13 non-view functions
- new impl: `0xbca9005da4ddcf608b5ca9bbc62a8c1622b3b327` - 15 non-view functions

**n_removed = 1**, **n_added = 3**

### removed signatures (1)

```
initialize(address,uint256,uint256,uint256,uint256,uint256)
```

### added signatures (3)

```
initialize(address,uint256,uint256,uint256,uint256,uint256,uint8)
setPriceStale(address[],bool)
updateDecimals(uint8)
```

### Function names removed entirely (0)

```
(none)
```

### New function names (2)

```
setPriceStale, updateDecimals
```

### Same-name signature changes (1)

```
initialize
  old: ['initialize(address,uint256,uint256,uint256,uint256,uint256)']
  new: ['initialize(address,uint256,uint256,uint256,uint256,uint256,uint8)']
```

---
