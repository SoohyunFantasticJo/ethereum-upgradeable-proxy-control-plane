# ABI Difference Classification - Chunk 08 / 20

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


## T0036

- proxy: `0x02a9dcf4f4b166db60e0a279fb373be21d304a4a` (UUPS)
- old impl: `0x5ae71dcae12221960c989dd7d07a57da037baa7d` - 12 non-view functions
- new impl: `0xad5fa9394b451c0ef5545c2587d3a5e924078c8b` - 13 non-view functions

**n_removed = 1**, **n_added = 2**

### removed signatures (1)

```
claimAdminFee(address,uint48,address)
```

### added signatures (2)

```
batchClaimRewardsAndRestake(address,uint48[],address,bytes[],uint48)
claimAdminFee(address,address)
```

### Function names removed entirely (0)

```
(none)
```

### New function names (1)

```
batchClaimRewardsAndRestake
```

### Same-name signature changes (1)

```
claimAdminFee
  old: ['claimAdminFee(address,uint48,address)']
  new: ['claimAdminFee(address,address)']
```

---

## T0037

- proxy: `0xee679cbe271c0a638dd0d4800031d9750237e407` (Transparent)
- old impl: `0x6c711482385e47d48ad29ac644c7206136bb1421` - 31 non-view functions
- new impl: `0xbf00e07f08ec52d2e00f0974cbdf5876df24b38d` - 32 non-view functions

**n_removed = 1**, **n_added = 2**

### removed signatures (1)

```
saleOne((uint256[],uint256[],uint256[],uint256[],uint256[],uint256[],uint256[],uint256[],uint256[],uint256[]))
```

### added signatures (2)

```
saleOne((uint256[],uint256[],uint256[],uint256[],uint256[],uint256[],uint256[],uint256[],uint256[],uint256[],uint256[],uint256[]))
setSaleOneBeanzLimit(uint256)
```

### Function names removed entirely (0)

```
(none)
```

### New function names (1)

```
setSaleOneBeanzLimit
```

### Same-name signature changes (1)

```
saleOne
  old: ['saleOne((uint256[],uint256[],uint256[],uint256[],uint256[],uint256[],uint256[],uint256[],uint256[],uint256[]))']
  new: ['saleOne((uint256[],uint256[],uint256[],uint256[],uint256[],uint256[],uint256[],uint256[],uint256[],uint256[],uint256[],uint256[]))']
```

---

## T0038

- proxy: `0x9f4f69ddd56bbcae6f164acce3a99afef840b79f` (Transparent)
- old impl: `0x737f31173f47c5c17de46897ccc75470e659d9d7` - 14 non-view functions
- new impl: `0xc3b2174828f558178ba82fb2e565499f9a4069b3` - 14 non-view functions

**n_removed = 2**, **n_added = 2**

### removed signatures (2)

```
registerStakeTxn(string,string,uint8,uint256)
updateStakeTxn(string,string,uint8,uint256)
```

### added signatures (2)

```
registerStakeTxn(address,string,string,uint8,uint256)
updateStakeTxn(address,string,string,uint8,uint256)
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
registerStakeTxn
  old: ['registerStakeTxn(string,string,uint8,uint256)']
  new: ['registerStakeTxn(address,string,string,uint8,uint256)']
updateStakeTxn
  old: ['updateStakeTxn(string,string,uint8,uint256)']
  new: ['updateStakeTxn(address,string,string,uint8,uint256)']
```

---

## T0039

- proxy: `0x3d5409cce1d45233de1d4ebdee74b8e004abdd13` (Transparent)
- old impl: `0x5ace3dc6d531d71c693a56510cc7491f48b1c4e4` - 10 non-view functions
- new impl: `0x9837f7330870506d6626b91ac027c658d81157b8` - 10 non-view functions

**n_removed = 1**, **n_added = 1**

### removed signatures (1)

```
configUnlock(address,address,uint256,string,string)
```

### added signatures (1)

```
configUnlock(address,address,uint256,string,string,uint256)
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
configUnlock
  old: ['configUnlock(address,address,uint256,string,string)']
  new: ['configUnlock(address,address,uint256,string,string,uint256)']
```

---

## T0040

- proxy: `0x32a6268f9ba3642dda7892add74f1d34469a4259` (UUPS)
- old impl: `0x97f5b96c7dac8547251330b63760951a4fab448d` - 13 non-view functions
- new impl: `0xb76cf0f1d2e1a606c14044607c8c44878aae7186` - 13 non-view functions

**n_removed = 2**, **n_added = 2**

### removed signatures (2)

```
burn(address,address,uint256,uint256)
transferOnLiquidation(address,address,uint256,uint256)
```

### added signatures (2)

```
burn(address,address,uint256,uint256,uint256)
transferOnLiquidation(address,address,uint256,uint256,uint256)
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
burn
  old: ['burn(address,address,uint256,uint256)']
  new: ['burn(address,address,uint256,uint256,uint256)']
transferOnLiquidation
  old: ['transferOnLiquidation(address,address,uint256,uint256)']
  new: ['transferOnLiquidation(address,address,uint256,uint256,uint256)']
```

---
