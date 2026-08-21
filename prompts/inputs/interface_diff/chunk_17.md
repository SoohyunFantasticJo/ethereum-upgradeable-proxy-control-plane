# ABI Difference Classification - Chunk 17 / 20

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


## T0081

- proxy: `0x39a90926306e11497ec5fe1c459910258b620edd` (Transparent)
- old impl: `0xfe9b3d40db0ec8f97d9ea638e926b3aeed8cf29b` - 5 non-view functions
- new impl: `0x63dd9fb4b0af7a158e819cdfe781082bcb60e21d` - 7 non-view functions

**n_removed = 0**, **n_added = 2**

### removed signatures (0)

```
(none)
```

### added signatures (2)

```
blacklistDisputeGame(address)
setRespectedGameType(uint32)
```

### Function names removed entirely (0)

```
(none)
```

### New function names (2)

```
blacklistDisputeGame, setRespectedGameType
```

### Same-name signature changes (0)

```
(none)
```

---

## T0082

- proxy: `0xaf3fe954177720b8e90dbc2fd8223148977b0988` (UUPS)
- old impl: `0x0b61fb1ae8c8f761adb2b8233a598757c505493d` - 18 non-view functions
- new impl: `0xf38a537685139be2b51a52a5cc6da9c6b75fc755` - 20 non-view functions

**n_removed = 0**, **n_added = 2**

### removed signatures (0)

```
(none)
```

### added signatures (2)

```
enumerateTokens()
setTreasuryAddress(address)
```

### Function names removed entirely (0)

```
(none)
```

### New function names (2)

```
enumerateTokens, setTreasuryAddress
```

### Same-name signature changes (0)

```
(none)
```

---

## T0083

- proxy: `0x9f4f69ddd56bbcae6f164acce3a99afef840b79f` (Transparent)
- old impl: `0x569c02b1282f69bf2cad0387415108f14fb4d344` - 16 non-view functions
- new impl: `0x4213df326f9b8139245e62fae3b3f4a6e5b65ec9` - 17 non-view functions

**n_removed = 0**, **n_added = 1**

### removed signatures (0)

```
(none)
```

### added signatures (1)

```
transferAssets(address,address,uint256)
```

### Function names removed entirely (0)

```
(none)
```

### New function names (1)

```
transferAssets
```

### Same-name signature changes (0)

```
(none)
```

---

## T0084

- proxy: `0xa8cb2e35f594b308726b242136f0a8995bf19e97` (UUPS)
- old impl: `0x35dc754f157b32ba0941ffcd89d16d3d0b2ca6cf` - 19 non-view functions
- new impl: `0x9747e1ff73f1759217afd212dd36d21360d0880a` - 20 non-view functions

**n_removed = 0**, **n_added = 1**

### removed signatures (0)

```
(none)
```

### added signatures (1)

```
transferOsTokenPositionToEscrow(uint256)
```

### Function names removed entirely (0)

```
(none)
```

### New function names (1)

```
transferOsTokenPositionToEscrow
```

### Same-name signature changes (0)

```
(none)
```

---

## T0085

- proxy: `0x4a537f61ef574153664c0dbc8c8f4b900cacbe5d` (Transparent)
- old impl: `0x606e1c63b966c719b5c82eea3e696e9f8f6a900e` - 23 non-view functions
- new impl: `0x551a35032f09644b760809541b2318ba4bf92165` - 24 non-view functions

**n_removed = 0**, **n_added = 1**

### removed signatures (0)

```
(none)
```

### added signatures (1)

```
fSetBlacklist(address,bool)
```

### Function names removed entirely (0)

```
(none)
```

### New function names (1)

```
fSetBlacklist
```

### Same-name signature changes (0)

```
(none)
```

---
