# ABI Difference Classification - Chunk 13 / 20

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


## T0061

- proxy: `0x28576b9810988ba806f00a5fb4c318111a26b143` (UUPS)
- old impl: `0x3d5d9ce516d5d17d223ff9a054758791d7ba915d` - 14 non-view functions
- new impl: `0xdf857e38d7ebb44f76e92df68b34fcdcd51d5779` - 14 non-view functions

**n_removed = 0**, **n_added = 0**

### removed signatures (0)

```
(none)
```

### added signatures (0)

```
(none)
```

### Function names removed entirely (0)

```
(none)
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

## T0062

- proxy: `0x3d5409cce1d45233de1d4ebdee74b8e004abdd13` (Transparent)
- old impl: `0xe36793f0b4db71ff0a5216412f80ba89b2927445` - 9 non-view functions
- new impl: `0x3bd40b4258fbc246ccc5571d438f0323ae132e28` - 9 non-view functions

**n_removed = 0**, **n_added = 0**

### removed signatures (0)

```
(none)
```

### added signatures (0)

```
(none)
```

### Function names removed entirely (0)

```
(none)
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

## T0063

- proxy: `0x69f37e419bd1457d2a25ed3f5d418169caae8d1f` (Transparent)
- old impl: `0x4143e1127c04087aac4899555c8b02566b165e94` - 22 non-view functions
- new impl: `0x59428622e995946de439521d5996e4a42d42ccbc` - 23 non-view functions

**n_removed = 0**, **n_added = 1**

### removed signatures (0)

```
(none)
```

### added signatures (1)

```
setDelegateCashForToken(address,uint256[],bool)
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
setDelegateCashForToken
  old: ['setDelegateCashForToken(uint256[],bool)']
  new: ['setDelegateCashForToken(address,uint256[],bool)', 'setDelegateCashForToken(uint256[],bool)']
```

---

## T0064

- proxy: `0x695a02f9270a36525d58b1a19a05dfa9c9167e21` (Transparent)
- old impl: `0xf458324fa42b63146c881d615157dd5ea26761e7` - 13 non-view functions
- new impl: `0xd4e57d44b9a8b182549d097e932291578fd46bb7` - 14 non-view functions

**n_removed = 0**, **n_added = 1**

### removed signatures (0)

```
(none)
```

### added signatures (1)

```
zapInToken(address,uint256,address)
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
zapInToken
  old: ['zapInToken(uint256)']
  new: ['zapInToken(address,uint256,address)', 'zapInToken(uint256)']
```

---

## T0065

- proxy: `0xda4d2152b2230e33c80b0a88b7c28b1c464ee3c2` (Transparent)
- old impl: `0x950f63d235d163314e68c80a9d5c06200fac7978` - 28 non-view functions
- new impl: `0x818d1d77aacbbec1e52c132f5f567fa5069e9d2d` - 28 non-view functions

**n_removed = 0**, **n_added = 0**

### removed signatures (0)

```
(none)
```

### added signatures (0)

```
(none)
```

### Function names removed entirely (0)

```
(none)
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
