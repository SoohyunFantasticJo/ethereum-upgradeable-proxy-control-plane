# ABI Difference Classification - Chunk 16 / 20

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


## T0076

- proxy: `0x6efc003d3f3658383f06185503340c2cf27a57b6` (Transparent)
- old impl: `0x39d9c2120a4ca5e67a6ed6ce66c8e98eae886bb0` - 28 non-view functions
- new impl: `0x90d8a7e831624caa846d6ff6aa296ac551694e4b` - 36 non-view functions

**n_removed = 0**, **n_added = 8**

### removed signatures (0)

```
(none)
```

### added signatures (8)

```
batchEditBoost((uint256,uint256[])[])
batchStartBoost((uint256,uint256[])[])
batchStopBoost(uint256[])
editBoost(uint256,uint256[])
initializeV4()
removeCaptainz(uint256)
setCaptainzContract(address)
startBoost(uint256,uint256[])
```

### Function names removed entirely (0)

```
(none)
```

### New function names (8)

```
batchEditBoost, batchStartBoost, batchStopBoost, editBoost, initializeV4, removeCaptainz, setCaptainzContract, startBoost
```

### Same-name signature changes (0)

```
(none)
```

---

## T0077

- proxy: `0x0eb9ca2484855049a07158a0a6dce84a4fecfb69` (Transparent)
- old impl: `0x628feabc9c761e65fe99735973499a404cdbbe93` - 10 non-view functions
- new impl: `0x6dc181f76b24e465e8fd732df2c297acbad83e9b` - 11 non-view functions

**n_removed = 0**, **n_added = 1**

### removed signatures (0)

```
(none)
```

### added signatures (1)

```
withdrawFundsToOwner(address)
```

### Function names removed entirely (0)

```
(none)
```

### New function names (1)

```
withdrawFundsToOwner
```

### Same-name signature changes (0)

```
(none)
```

---

## T0078

- proxy: `0x028204276f36d6dfa78ad90dadcdc0c747334da9` (UUPS)
- old impl: `0x1948645cd9f10162eae7823cd0a7986c61b4b89e` - 10 non-view functions
- new impl: `0xb7e8f6367f342a4d6e714d07a63e8eaea3759541` - 11 non-view functions

**n_removed = 0**, **n_added = 1**

### removed signatures (0)

```
(none)
```

### added signatures (1)

```
makeWeeklyTasksV2(uint256,uint16,uint16)
```

### Function names removed entirely (0)

```
(none)
```

### New function names (1)

```
makeWeeklyTasksV2
```

### Same-name signature changes (0)

```
(none)
```

---

## T0079

- proxy: `0xd7637649eb780dcebbbdd11e33a70c5d02b04302` (Transparent)
- old impl: `0x1cec4edd428b31a7153e4190bdce3793c2be3e51` - 26 non-view functions
- new impl: `0x2a0d36dd081683d9dbcc14da314cdc07ccea0355` - 29 non-view functions

**n_removed = 0**, **n_added = 3**

### removed signatures (0)

```
(none)
```

### added signatures (3)

```
equipUserPart(uint256,bytes32,uint256,uint256)
equipUserSkin(uint256,bytes32)
initializeV2(address)
```

### Function names removed entirely (0)

```
(none)
```

### New function names (3)

```
equipUserPart, equipUserSkin, initializeV2
```

### Same-name signature changes (0)

```
(none)
```

---

## T0080

- proxy: `0x3364f53cb866762aef66deef2a6b1a17c1f17f46` (Transparent)
- old impl: `0x90b51bc7bc88b7ed29d21b2896f9d07567041a7c` - 26 non-view functions
- new impl: `0xd14de5e043120b6abebfdef3b2c1b4728035c238` - 27 non-view functions

**n_removed = 0**, **n_added = 1**

### removed signatures (0)

```
(none)
```

### added signatures (1)

```
toggleBridgingIsActive()
```

### Function names removed entirely (0)

```
(none)
```

### New function names (1)

```
toggleBridgingIsActive
```

### Same-name signature changes (0)

```
(none)
```

---
