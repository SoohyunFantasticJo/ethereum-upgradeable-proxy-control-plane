# ABI Difference Classification - Chunk 04 / 20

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


## T0016

- proxy: `0x096bd9a7a2e703670088c05035e23c7a9f428496` (Transparent)
- old impl: `0x35f8aee672cde8e5fd09c93d2bfe4ff5a9cf0756` - 20 non-view functions
- new impl: `0x51c37534ef4bb272cac10ab596ae843f786fd793` - 20 non-view functions

**n_removed = 3**, **n_added = 3**

### removed signatures (3)

```
__Staking_init(address,uint256,uint256,uint256)
restake(uint256,address,uint256,uint256,uint256)
stake(address,address,uint256,uint256,uint256)
```

### added signatures (3)

```
__Locking_init(address,uint256,uint256,uint256)
lock(address,address,uint256,uint256,uint256)
relock(uint256,address,uint256,uint256,uint256)
```

### Function names removed entirely (3)

```
__Staking_init, restake, stake
```

### New function names (3)

```
__Locking_init, lock, relock
```

### Same-name signature changes (0)

```
(none)
```

---

## T0017

- proxy: `0x23859b51117dbfbcdef5b757028b18d7759a4460` (Transparent)
- old impl: `0x48525600c08a59e0204629e7111ae22e3eaf40f3` - 27 non-view functions
- new impl: `0x9b3a238d3830f70ea0b865a53c31456fbc385024` - 26 non-view functions

**n_removed = 1**, **n_added = 0**

### removed signatures (1)

```
tempInit()
```

### added signatures (0)

```
(none)
```

### Function names removed entirely (1)

```
tempInit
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

## T0018

- proxy: `0xa656327cafd497f98f8744a0cea3a17e0a7df4df` (Transparent)
- old impl: `0xf6e395e399719a901093d5e8dea6c8c58869854c` - 21 non-view functions
- new impl: `0x947bf4c393016a95a999f81bbe8f1edd4143abb0` - 20 non-view functions

**n_removed = 1**, **n_added = 0**

### removed signatures (1)

```
setMultiSig(address)
```

### added signatures (0)

```
(none)
```

### Function names removed entirely (1)

```
setMultiSig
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

## T0019

- proxy: `0x4a537f61ef574153664c0dbc8c8f4b900cacbe5d` (Transparent)
- old impl: `0x8c4aca1e6158959bf171b7c3f87f9217655197a8` - 22 non-view functions
- new impl: `0x606e1c63b966c719b5c82eea3e696e9f8f6a900e` - 23 non-view functions

**n_removed = 1**, **n_added = 2**

### removed signatures (1)

```
__MaviaNFTLand_init(string)
```

### added signatures (2)

```
MaviaNFTLandInit(string)
fRevokeNFTOwnership(address,uint256[])
```

### Function names removed entirely (1)

```
__MaviaNFTLand_init
```

### New function names (2)

```
MaviaNFTLandInit, fRevokeNFTOwnership
```

### Same-name signature changes (0)

```
(none)
```

---

## T0020

- proxy: `0x10dea67478c5f8c5e2d90e5e9b26dbe60c54d800` (UUPS)
- old impl: `0xcfe803378d79d1180ebf030455040ea6513869df` - 17 non-view functions
- new impl: `0x87c752b0f70caa237edd7571b0845470a37de040` - 16 non-view functions

**n_removed = 1**, **n_added = 0**

### removed signatures (1)

```
batchTransfer(address[],uint256[])
```

### added signatures (0)

```
(none)
```

### Function names removed entirely (1)

```
batchTransfer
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
