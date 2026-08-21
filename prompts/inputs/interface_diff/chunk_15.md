# ABI Difference Classification - Chunk 15 / 20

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


## T0071

- proxy: `0xb66a603f4cfe17e3d27b87a8bfcad319856518b8` (Transparent)
- old impl: `0x8cb617a1e1cac6724d6b934ae5c5fd1db2037666` - 16 non-view functions
- new impl: `0xf9625d1eb6d2eeb0b71a7577c3e505bc5277ec99` - 16 non-view functions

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

## T0072

- proxy: `0x740623249ec52bbeed37abdd62b8b5f456721dda` (Transparent)
- old impl: `0x53e5f6bba0ba8bdbf10bd94159c02283df3c1f81` - 19 non-view functions
- new impl: `0x8d32292266a7b1e08d92b718e85379f3cfcf4d73` - 19 non-view functions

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

## T0073

- proxy: `0xa9ba1a433ec326bca975aef9a1641b42717197e7` (Transparent)
- old impl: `0xb53efceceea820751538e7ae1871a1a02d649cb7` - 20 non-view functions
- new impl: `0xa1db4616deac5a6db6c79faf29d1967be5aa9739` - 20 non-view functions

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

## T0074

- proxy: `0x5d774dc691463acb6de21e457e8cefe5856f86d6` (UUPS)
- old impl: `0x6ecd7e5da1ac318d809acf2161c88f0f4c538d39` - 12 non-view functions
- new impl: `0x41f90c8affdf5de9812e87c200d39a37d8bd0036` - 12 non-view functions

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

## T0075

- proxy: `0xc1ef32d4b959f2200efdeddedada226461d14dac` (UUPS)
- old impl: `0x30c87c4bc03fd331dd662291d08c2fb70037bc5c` - 21 non-view functions
- new impl: `0x9016897e4ffdd345bafc407c762a3c7a00ba2eff` - 21 non-view functions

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
