# ABI Difference Classification - Chunk 06 / 20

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


## T0026

- proxy: `0x23859b51117dbfbcdef5b757028b18d7759a4460` (Transparent)
- old impl: `0x7fda6e8c2147fb8ffe7993b2021025f6d2eabc4f` - 25 non-view functions
- new impl: `0xcd9be960bb452c880bc96724fcb3d53b2a93d943` - 25 non-view functions

**n_removed = 1**, **n_added = 1**

### removed signatures (1)

```
buyWithSignedPriceBulk(address,address,uint256,address[],uint256[],uint256,bytes,bytes,uint256)
```

### added signatures (1)

```
buyWithSignedPriceBulk(address,address,uint256,address[],uint256[],uint256,bytes,bytes[],uint256)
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
buyWithSignedPriceBulk
  old: ['buyWithSignedPriceBulk(address,address,uint256,address[],uint256[],uint256,bytes,bytes,uint256)']
  new: ['buyWithSignedPriceBulk(address,address,uint256,address[],uint256[],uint256,bytes,bytes[],uint256)']
```

---

## T0027

- proxy: `0x69f37e419bd1457d2a25ed3f5d418169caae8d1f` (Transparent)
- old impl: `0x98a3894af804d0da09bce3ccf92ba3cf841df581` - 14 non-view functions
- new impl: `0x3d2dcd3df15c9bac0f31cec54b1ef82c632f866e` - 15 non-view functions

**n_removed = 1**, **n_added = 2**

### removed signatures (1)

```
initialize(address,string,string,address)
```

### added signatures (2)

```
initialize(address,string,string,address,address)
setClaimAdmin(address)
```

### Function names removed entirely (0)

```
(none)
```

### New function names (1)

```
setClaimAdmin
```

### Same-name signature changes (1)

```
initialize
  old: ['initialize(address,string,string,address)']
  new: ['initialize(address,string,string,address,address)']
```

---

## T0028

- proxy: `0x7c2a19e54e48718f6c60908a9cff3396e4ea1eba` (Transparent)
- old impl: `0x51369e05661e494dc7d4264156eef915fd5d5c61` - 10 non-view functions
- new impl: `0x7d9eb80519a9f0951b4ccf9aa7a6d78542b7fac8` - 11 non-view functions

**n_removed = 2**, **n_added = 3**

### removed signatures (2)

```
initialize(address,uint256,uint256,uint256,uint256)
setAssetData(address,uint256,uint256,uint256)
```

### added signatures (3)

```
initialize(address,uint256,uint256,uint256,uint256,uint256)
setAssetData(address,uint256)
setTwapInterval(uint256)
```

### Function names removed entirely (0)

```
(none)
```

### New function names (1)

```
setTwapInterval
```

### Same-name signature changes (2)

```
initialize
  old: ['initialize(address,uint256,uint256,uint256,uint256)']
  new: ['initialize(address,uint256,uint256,uint256,uint256,uint256)']
setAssetData
  old: ['setAssetData(address,uint256,uint256,uint256)']
  new: ['setAssetData(address,uint256)']
```

---

## T0029

- proxy: `0xddfbe9173c90deb428fdd494cb16125653172919` (Transparent)
- old impl: `0x1191af218e6b57884462882de4d1cc3270ae90ee` - 29 non-view functions
- new impl: `0xdd4d1e110980e3d63bfdf11f7d9b18553139c0e5` - 29 non-view functions

**n_removed = 1**, **n_added = 1**

### removed signatures (1)

```
burn(address,uint256)
```

### added signatures (1)

```
initializeV3()
```

### Function names removed entirely (0)

```
(none)
```

### New function names (1)

```
initializeV3
```

### Same-name signature changes (1)

```
burn
  old: ['burn(address,uint256)', 'burn(uint256)']
  new: ['burn(uint256)']
```

---

## T0030

- proxy: `0x5356b8e06589de894d86b24f4079c629e8565234` (Transparent)
- old impl: `0x743c08bf07ad3d3b79d98ef2495d8ac832abffa8` - 34 non-view functions
- new impl: `0x7b79820e1aa2a9dd4d6533acbc52065278578683` - 38 non-view functions

**n_removed = 1**, **n_added = 5**

### removed signatures (1)

```
addPaymentToken(address,address,uint256,bool)
```

### added signatures (5)

```
addPaymentToken(address,address,uint256,uint256,bool)
redeemInstant(address,uint256,uint256,address)
redeemRequest(address,uint256,address)
safeBulkApproveRequest(uint256[])
safeBulkApproveRequest(uint256[],uint256)
```

### Function names removed entirely (0)

```
(none)
```

### New function names (1)

```
safeBulkApproveRequest
```

### Same-name signature changes (3)

```
addPaymentToken
  old: ['addPaymentToken(address,address,uint256,bool)']
  new: ['addPaymentToken(address,address,uint256,uint256,bool)']
redeemInstant
  old: ['redeemInstant(address,uint256,uint256)']
  new: ['redeemInstant(address,uint256,uint256)', 'redeemInstant(address,uint256,uint256,address)']
redeemRequest
  old: ['redeemRequest(address,uint256)']
  new: ['redeemRequest(address,uint256)', 'redeemRequest(address,uint256,address)']
```

---
