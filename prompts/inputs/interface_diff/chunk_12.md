# ABI Difference Classification - Chunk 12 / 20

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


## T0056

- proxy: `0xd367051613979d1ec894233df9ede31591d0e5ff` (Transparent)
- old impl: `0x732f1b6f02114d33d7012aa119a01b3bda7cddd8` - 20 non-view functions
- new impl: `0x2cb91374624a5ec81ef205db379861b7154d49c3` - 20 non-view functions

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

## T0057

- proxy: `0x33e585dc5335131b9818c652b319a2258c2f47d1` (Transparent)
- old impl: `0xefb1665fdf0d402c724e10b6edf74525ecb05977` - 15 non-view functions
- new impl: `0x98515e3102e8e05bf03418a12027ef114292d730` - 15 non-view functions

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

## T0058

- proxy: `0x10dea67478c5f8c5e2d90e5e9b26dbe60c54d800` (UUPS)
- old impl: `0xea53c0f4b129cf3f3fba896f9f23ca18246e9b3c` - 16 non-view functions
- new impl: `0x7df8bfbf0f09e94200b6a158b421e2ccacc4830f` - 16 non-view functions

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

## T0059

- proxy: `0x9e24525ca50817f11a05d80ac68fe20be2d7bc29` (UUPS)
- old impl: `0x6e2ee6b095bc19aa25c7708a2b4584264d137f16` - 14 non-view functions
- new impl: `0xe963434866a3e22fb566de2e902f34884a807f51` - 14 non-view functions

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

## T0060

- proxy: `0x5610297eb32542b8f13378fe7d783dcb1ac3b1a1` (UUPS)
- old impl: `0xdecb606ee9140f229df78f9e40041ead61610f8f` - 20 non-view functions
- new impl: `0x9747e1ff73f1759217afd212dd36d21360d0880a` - 20 non-view functions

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
