# ABI Difference Classification - Chunk 03 / 20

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


## T0011

- proxy: `0x741bd193b6b40f8703d2e116fd1965421f290f58` (Transparent)
- old impl: `0xf9890755e99400e2cad5e1a313e1ba1cc8050a70` - 24 non-view functions
- new impl: `0x3d0ee9407f9a1e92b6d17e32fb5bcdc30a46c2a0` - 23 non-view functions

**n_removed = 1**, **n_added = 0**

### removed signatures (1)

```
processRequestsBatch(uint256[])
```

### added signatures (0)

```
(none)
```

### Function names removed entirely (1)

```
processRequestsBatch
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

## T0012

- proxy: `0x35231d4c2d8b8adcb5617a638a0c4548684c7c70` (Transparent)
- old impl: `0xc97d8e6f57b0d64971453ddc6eb8483fec9d163a` - 2 non-view functions
- new impl: `0xcc48e741996b0d77b38d9dc2bf9217e65e368e06` - 8 non-view functions

**n_removed = 2**, **n_added = 8**

### removed signatures (2)

```
deploy(bytes,bytes32)
deployAndInit(bytes,bytes32,bytes)
```

### added signatures (8)

```
dispatch(uint32,bytes32,bytes)
initialize(address,address)
pause()
process(bytes,bytes)
renounceOwnership()
setDefaultIsm(address)
transferOwnership(address)
unpause()
```

### Function names removed entirely (2)

```
deploy, deployAndInit
```

### New function names (8)

```
dispatch, initialize, pause, process, renounceOwnership, setDefaultIsm, transferOwnership, unpause
```

### Same-name signature changes (0)

```
(none)
```

---

## T0013

- proxy: `0x8eaf0d69c062099c414c2af823538129a67fe406` (Transparent)
- old impl: `0xff873d2a55be5b71e6f3fca5259c914bad6491a3` - 11 non-view functions
- new impl: `0x629e9c35d4ec81ad0a594c39cdec07094cdf2213` - 9 non-view functions

**n_removed = 3**, **n_added = 1**

### removed signatures (3)

```
getUpdatedPrice(address,bytes[])
grantModerator(address)
revokeModerator(address)
```

### added signatures (1)

```
setTokenDecimals(uint8)
```

### Function names removed entirely (3)

```
getUpdatedPrice, grantModerator, revokeModerator
```

### New function names (1)

```
setTokenDecimals
```

### Same-name signature changes (0)

```
(none)
```

---

## T0014

- proxy: `0xa9ba1a433ec326bca975aef9a1641b42717197e7` (Transparent)
- old impl: `0xa1db4616deac5a6db6c79faf29d1967be5aa9739` - 20 non-view functions
- new impl: `0x58a95009edbf6fe17c5e6c97b58c42d6acecee1e` - 20 non-view functions

**n_removed = 3**, **n_added = 3**

### removed signatures (3)

```
migrateBoxesPad(uint256,uint256)
proxyInitialize(address)
slicePadMigrate()
```

### added signatures (3)

```
C_claimGAS2For(address,uint256[])
C_unboxFor(address,uint256[])
O_setNameAndSymbol(string,string)
```

### Function names removed entirely (3)

```
migrateBoxesPad, proxyInitialize, slicePadMigrate
```

### New function names (3)

```
C_claimGAS2For, C_unboxFor, O_setNameAndSymbol
```

### Same-name signature changes (0)

```
(none)
```

---

## T0015

- proxy: `0xfeb12a82c3d6e14fa67a8c683bf16dd2d39db0f7` (Transparent)
- old impl: `0xea86d0927d838bfbfb099b2b5d1773a5025a33e9` - 29 non-view functions
- new impl: `0xdb62e51bb105e6d4184b5f7cffcad47177bed0e9` - 29 non-view functions

**n_removed = 4**, **n_added = 4**

### removed signatures (4)

```
buyWithETHWertWL(address,uint256)
buyWithEthWL(uint256)
buyWithUSDTWL(uint256)
initialize(address,address,uint256,uint256,uint256[][3],uint256,address,bool,uint256,uint256,uint256)
```

### added signatures (4)

```
buyWithETHWertWL(address,uint256,uint256,bytes)
buyWithEthWL(uint256,uint256,bytes)
buyWithUSDTWL(uint256,uint256,bytes)
setWLSigner(address)
```

### Function names removed entirely (1)

```
initialize
```

### New function names (1)

```
setWLSigner
```

### Same-name signature changes (3)

```
buyWithETHWertWL
  old: ['buyWithETHWertWL(address,uint256)']
  new: ['buyWithETHWertWL(address,uint256,uint256,bytes)']
buyWithEthWL
  old: ['buyWithEthWL(uint256)']
  new: ['buyWithEthWL(uint256,uint256,bytes)']
buyWithUSDTWL
  old: ['buyWithUSDTWL(uint256)']
  new: ['buyWithUSDTWL(uint256,uint256,bytes)']
```

---
