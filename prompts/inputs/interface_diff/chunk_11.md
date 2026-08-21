# ABI Difference Classification - Chunk 11 / 20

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


## T0051

- proxy: `0x26dcfbfa8bc267b250432c01c982eaf81cc5480c` (Transparent)
- old impl: `0x50be7ae35c5bf838d060045f33f93449f9aff49c` - 14 non-view functions
- new impl: `0x2c00ce1a935ff8c9e78580533e2e17c36281c26e` - 14 non-view functions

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

## T0052

- proxy: `0xe1f5c6fd86628e299955a84f44e2dfca47aaaaa4` (Transparent)
- old impl: `0xb597b44bd057d3648baf9f9d059d9d9f218b9c96` - 17 non-view functions
- new impl: `0x907cfab561d4963016a77e8b72b74b400e36c4e4` - 17 non-view functions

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

## T0053

- proxy: `0x3955641fe1a2367be6db951910ac05ffcde14bdf` (Transparent)
- old impl: `0x52c374f7daec8633cf9ffd80814c06e787d6705e` - 18 non-view functions
- new impl: `0x8bac46b8ac76c0f15db2b60a2ea2573480fe7c82` - 18 non-view functions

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

## T0054

- proxy: `0x71e8225a38d0caa22108afc5a09dcfe47c3bcba2` (Transparent)
- old impl: `0x490be459c7886e5c61d49933fa512707a941019e` - 19 non-view functions
- new impl: `0xcf8cd233b2939793c126c7a75df10947871d2818` - 19 non-view functions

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

## T0055

- proxy: `0xee591146a6e6ea55db3f7ed236887a25fa406826` (UUPS)
- old impl: `0xfd444341198e5381d72eb212600ffce299ca7ced` - 15 non-view functions
- new impl: `0x88eed3bbca38b020aaed5dcc563f26d708647197` - 15 non-view functions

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
