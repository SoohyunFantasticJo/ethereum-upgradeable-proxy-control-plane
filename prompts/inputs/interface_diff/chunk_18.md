# ABI Difference Classification - Chunk 18 / 20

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


## T0086

- proxy: `0x00723c39194f7f449be736da0d1c4ec809dde793` (UUPS)
- old impl: `0x650024344325a2e9099737786b60ca9bde9a8cce` - 14 non-view functions
- new impl: `0x5247320e435161594a36f0c6c5a404039962b075` - 17 non-view functions

**n_removed = 0**, **n_added = 3**

### removed signatures (0)

```
(none)
```

### added signatures (3)

```
lock(string,uint256[])
setEventState(string,uint256)
unlock(string,uint256[])
```

### Function names removed entirely (0)

```
(none)
```

### New function names (3)

```
lock, setEventState, unlock
```

### Same-name signature changes (0)

```
(none)
```

---

## T0087

- proxy: `0x5ad76e93a3a852c9af760da3fdb7983c265d8997` (Transparent)
- old impl: `0x7510ad64b4bc582e8831ec34da910db144208fde` - 24 non-view functions
- new impl: `0x16d0f3947d8b285ce08f667be90515d98277b302` - 26 non-view functions

**n_removed = 0**, **n_added = 2**

### removed signatures (0)

```
(none)
```

### added signatures (2)

```
upgradeBalance(address[],uint256[])
upgradeNextDistribution(address[],uint256[])
```

### Function names removed entirely (0)

```
(none)
```

### New function names (2)

```
upgradeBalance, upgradeNextDistribution
```

### Same-name signature changes (0)

```
(none)
```

---

## T0088

- proxy: `0xa8b5ef53a182f552c30720abfb4e54eecf7d5b9c` (Transparent)
- old impl: `0x6303cc2ccc9a6e5c6b6fbf571427fd6b28c86f18` - 7 non-view functions
- new impl: `0x0d0f72c7a3d4b3824917755a46c7ebed427f656d` - 8 non-view functions

**n_removed = 0**, **n_added = 1**

### removed signatures (0)

```
(none)
```

### added signatures (1)

```
unpause()
```

### Function names removed entirely (0)

```
(none)
```

### New function names (1)

```
unpause
```

### Same-name signature changes (0)

```
(none)
```

---

## T0089

- proxy: `0xdb5070d7494891c75f8e46d6bd1b74d6fe54fa81` (Transparent)
- old impl: `0x9ae4ece64499cfcaee7fc4508ff373e3a2fa6966` - 10 non-view functions
- new impl: `0xfaa01b43cda3731525f8a0ebeb6bf097501f2517` - 18 non-view functions

**n_removed = 0**, **n_added = 8**

### removed signatures (0)

```
(none)
```

### added signatures (8)

```
closeWhiteList()
mintWhitelist(uint256,bytes)
openWhiteList(address,uint256,uint256)
setMToken(address)
setMintOpen()
setPublicPrice(uint256)
setWhitelistPrice(uint256)
transferBack(address,address,uint256)
```

### Function names removed entirely (0)

```
(none)
```

### New function names (8)

```
closeWhiteList, mintWhitelist, openWhiteList, setMToken, setMintOpen, setPublicPrice, setWhitelistPrice, transferBack
```

### Same-name signature changes (0)

```
(none)
```

---

## T0090

- proxy: `0xa8cb2e35f594b308726b242136f0a8995bf19e97` (UUPS)
- old impl: `0xdecb606ee9140f229df78f9e40041ead61610f8f` - 20 non-view functions
- new impl: `0x927a83c679a5e1a6435d6bfaef7f20d4db23e2cc` - 27 non-view functions

**n_removed = 0**, **n_added = 7**

### removed signatures (0)

```
(none)
```

### added signatures (7)

```
consolidateValidators(bytes,bytes,bytes)
donateAssets()
fundValidators(bytes,bytes)
rescueAssets()
setAdmin(address)
setFeePercent(uint16)
withdrawValidators(bytes,bytes)
```

### Function names removed entirely (0)

```
(none)
```

### New function names (7)

```
consolidateValidators, donateAssets, fundValidators, rescueAssets, setAdmin, setFeePercent, withdrawValidators
```

### Same-name signature changes (0)

```
(none)
```

---
