# ABI Difference Classification - Chunk 09 / 20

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


## T0041

- proxy: `0x58e39879374901e17a790af039dc9ac06bacf25b` (UUPS)
- old impl: `0xb94a8dee845e424f14ba557f2c90daabb3bdb789` - 14 non-view functions
- new impl: `0xbd7d3a6d1d2d79286c2c859c2881e086748b4956` - 15 non-view functions

**n_removed = 1**, **n_added = 2**

### removed signatures (1)

```
nodeRegister(bytes,bool,(bytes,bytes32,uint256))
```

### added signatures (2)

```
nodeRegister(bytes,bool,address,(bytes,bytes32,uint256))
setAssetAccount(address[],address[])
```

### Function names removed entirely (0)

```
(none)
```

### New function names (1)

```
setAssetAccount
```

### Same-name signature changes (1)

```
nodeRegister
  old: ['nodeRegister(bytes,bool,(bytes,bytes32,uint256))']
  new: ['nodeRegister(bytes,bool,address,(bytes,bytes32,uint256))']
```

---

## T0042

- proxy: `0xdf7806eaa13497efffdb1541d6b0fdd1a9566fd0` (Transparent)
- old impl: `0xa98bc3e4842cee63bcd1d3351eb5fa0aaa1510d2` - 10 non-view functions
- new impl: `0x24f7406c6950c66a842c5f4403f694fc2fefb02a` - 10 non-view functions

**n_removed = 2**, **n_added = 2**

### removed signatures (2)

```
applyTraitBoost(uint256,uint256)
unlockJPEG(uint256)
```

### added signatures (2)

```
applyTraitBoost(uint256[],uint256[])
unlockJPEG(uint256[])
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
applyTraitBoost
  old: ['applyTraitBoost(uint256,uint256)']
  new: ['applyTraitBoost(uint256[],uint256[])']
unlockJPEG
  old: ['unlockJPEG(uint256)']
  new: ['unlockJPEG(uint256[])']
```

---

## T0043

- proxy: `0x429554411c8f0aceec899100d3aaccf2707748b3` (Transparent)
- old impl: `0x8974a3d9fa43db7ea327d755f45113157ce01b79` - 21 non-view functions
- new impl: `0x50f88fbbc50629b8b37f68c4dc28f712a8bf679b` - 23 non-view functions

**n_removed = 2**, **n_added = 4**

### removed signatures (2)

```
completeUnstaking((address,address,address,uint256,uint32,address[],uint256[]),address[],uint256)
completeUnstaking((address,address,address,uint256,uint32,address[],uint256[]),address[],uint256,bool)
```

### added signatures (4)

```
completeUnstaking((address,address,address,uint256,uint32,address[],uint256[]),address[])
completeUnstaking((address,address,address,uint256,uint32,address[],uint256[]),address[],bool)
initialize2()
revokeApprovalToEigenStrategyManager(address)
```

### Function names removed entirely (0)

```
(none)
```

### New function names (2)

```
initialize2, revokeApprovalToEigenStrategyManager
```

### Same-name signature changes (1)

```
completeUnstaking
  old: ['completeUnstaking((address,address,address,uint256,uint32,address[],uint256[]),address[],uint256)', 'completeUnstaking((address,address,address,uint256,uint32,address[],uint256[]),address[],uint256,bool)']
  new: ['completeUnstaking((address,address,address,uint256,uint32,address[],uint256[]),address[])', 'completeUnstaking((address,address,address,uint256,uint32,address[],uint256[]),address[],bool)']
```

---

## T0044

- proxy: `0xde204e5a060ba5d3b63c7a4099712959114c2d48` (Transparent)
- old impl: `0x99c10a7abd93b2db6d1a2271e69f268a2c356b80` - 24 non-view functions
- new impl: `0xaa61d496cb9b41364cb773659632a11a07aaa688` - 27 non-view functions

**n_removed = 2**, **n_added = 5**

### removed signatures (2)

```
createPool(address,address)
createPoolInitial(address,address,bytes32,string)
```

### added signatures (5)

```
createPool(address,address,bool)
createPoolInitial(address,address,bytes32,string,bool)
getKYCAttributes(address)
setProvisionalRepaymentUtilization(uint256)
setQuadrataReader(address)
```

### Function names removed entirely (0)

```
(none)
```

### New function names (3)

```
getKYCAttributes, setProvisionalRepaymentUtilization, setQuadrataReader
```

### Same-name signature changes (2)

```
createPool
  old: ['createPool(address,address)']
  new: ['createPool(address,address,bool)']
createPoolInitial
  old: ['createPoolInitial(address,address,bytes32,string)']
  new: ['createPoolInitial(address,address,bytes32,string,bool)']
```

---

## T0045

- proxy: `0xc84bc7ae99c0880cbb485471c2ceb385f522cffd` (UUPS)
- old impl: `0xfbfaa6141eed993d3999688672cb6453d7c246d5` - 17 non-view functions
- new impl: `0xa151de4d73131e5f65570ab43e8338ca7b5fa131` - 22 non-view functions

**n_removed = 2**, **n_added = 7**

### removed signatures (2)

```
batchEnterPool(bytes,address[])
enterPool(bytes,address)
```

### added signatures (7)

```
batchEnterPool(bytes,address[],uint256[])
enterPool(bytes,address,uint256)
initialize_version_2()
migrateFromV1Complete()
migrateUsersFromV1(address[])
migrateValidatorsFromV1(bytes[])
updateValidatorShares(bytes[],uint128[])
```

### Function names removed entirely (0)

```
(none)
```

### New function names (5)

```
initialize_version_2, migrateFromV1Complete, migrateUsersFromV1, migrateValidatorsFromV1, updateValidatorShares
```

### Same-name signature changes (2)

```
batchEnterPool
  old: ['batchEnterPool(bytes,address[])']
  new: ['batchEnterPool(bytes,address[],uint256[])']
enterPool
  old: ['enterPool(bytes,address)']
  new: ['enterPool(bytes,address,uint256)']
```

---
