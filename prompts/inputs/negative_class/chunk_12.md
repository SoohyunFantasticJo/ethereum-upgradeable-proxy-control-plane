# PBS False-Negative Audit - Chunk 12 / 20

Classify each of the following 5 records individually.

These functions were classified by the automated pipeline as **not owner-gated**.
The objective is to identify records that were actually owner-gated but missed by the pipeline.
The automated classification is withheld.

## Classification criteria

| Class | Condition |
|---|---|
| OWNER_GATED | the modifier or function body ultimately resolves to owner(), _owner, or an owner state-variable comparison |
| ROLE_GATED | role-based authorization such as onlyRole or hasRole |
| MSGSENDER_SPECIFIC | msg.sender is compared with a specific non-owner address or mapping |
| SELF_SERVICE | the caller acts only on the caller's own assets or position |
| PUBLIC_UNGATED | no caller access-control check is present |
| INTERNAL | internal / private |
| NOT_IN_SOURCE | the target function cannot be found in the source |
| INCONCLUSIVE | the verdict cannot be determined |

**Important**
- `require(msg.sender == owner)` is OWNER_GATED.
- `require(msg.sender == someOtherAddress)` is MSGSENDER_SPECIFIC.
- `_burn(msg.sender, amount)` is SELF_SERVICE when it affects only the caller's assets.
- Inspect all modifiers when several are attached.
- Follow helper definitions such as `_checkOwner()`.

## Output format

```
F001 | OWNER_GATED | h | contract=MyToken | evidence=require(msg.sender == owner) | direct comparison with the owner state variable
```

Fields: `fp_id | class | confidence(h/m/l) | contract=X | evidence=key code | reason`

Copy the `contract=` name exactly from the supplied data.
Output exactly 5 lines in this format and no additional explanation.

---


## F056

- proxy: `0x044e874f23f9a7e5dad696554a116c4bb62fecb7`
- impl: `0x6cf0f8a64ed69ed35761d7c4de091517bb2ed160`
- domain: Mint_Burn / **target function: `burn`**

### Definitions of function `burn` (1 contracts)

**GMIToken** (contract, `contracts/gmi-token/GMIToken.sol`)  ← LEAF

```solidity
function burn( address _account, uint256 _amount ) external onlyMintersOrOwner whenNotPaused nonReentrant returns (bool) 
```

modifier: `['onlyMintersOrOwner']`

body:
```solidity
{ _burn(_account, _amount); return true; }
```

**modifier `onlyMintersOrOwner`:**
```solidity
{ require(minters[msg.sender] || msg.sender == owner(), "GMIToken: Only minter or owner is allowed"); _; }
```

→ `owner()`:
```solidity
{ return _owner; }
```


---

## F057

- proxy: `0xdac306d72f48dbad805a11cbf7a512a277c084c9`
- impl: `0x2f712f52389bfb82963d47a2de3efad6f2963284`
- domain: Mint_Burn / **target function: `increaseMinterAllowance`**

### Definitions of function `increaseMinterAllowance` (1 contracts)

**FiatTokenV2_1** (contract, `/USER/Projects/EURR-StablR-Github/EURR-stablecoin-evm/contracts/v2/FiatTokenV2_1.sol`)  ← LEAF

```solidity
function increaseMinterAllowance(address minter, uint256 increment) external virtual whenNotPaused onlyMasterMinter notBlacklisted(msg.sender) notBlacklisted(minter) returns (bool) 
```

modifier: `['onlyMasterMinter']`

body:
```solidity
{ require(minters[minter], "address not a minter"); minterAllowed[minter] = minterAllowed[minter].add(increment); emit IncreaseMinterAllowance(minter, increment); return true; }
```

**modifier `onlyMasterMinter`:**
```solidity
{ require( msg.sender == masterMinter, "FiatToken: caller is not the masterMinter" ); _; }
```

Body checks:
```solidity
require(minters[minter], "address not a minter");
```


---

## F058

- proxy: `0x4660e2026c64358addd648755001a620a8914e52`
- impl: `0xe889652901c555f3f9c921c5b9fb94e57c188134`
- domain: Mint_Burn / **target function: `batchBurn`**

### Definitions of function `batchBurn` (2 contracts)

**AssetContract** (contract, `contracts/nft/AssetContract.sol`)

```solidity
function batchBurn( address _from, uint256[] memory _ids, uint256[] memory _quantities ) public override 
```

modifier: `[]`

body:
```solidity
{ require(_ids.length == _quantities.length, "Lengths don't match"); for (uint256 i = 0; i < _ids.length; i++) { require( _ownsTokenAmount(_from, _ids[i], _quantities[i]), "AssetContract#batchBurn: ONLY_TOKEN_AMOUNT_OWNED_ALLOWED" ); } super.batchBurn(_from, _ids, _quantities); }
```

Body checks:
```solidity
require(_ids.length == _quantities.length, "Lengths don't match");
require( _ownsTokenAmount(_from, _ids[i], _quantities[i]), "AssetContract#batchBurn: ONLY_TOKEN_AMOUNT_OWNED_ALLOWED" );
```

**ERC1155Tradable** (contract, `contracts/nft/ERC1155Tradable.sol`)

```solidity
function batchBurn( address _from, uint256[] memory _ids, uint256[] memory _quantities ) public virtual onlyApproved(_from) 
```

modifier: `['onlyApproved']`

body:
```solidity
{ _burnBatch(_from, _ids, _quantities); }
```

**modifier `onlyApproved`:**
```solidity
{ require( _from == _msgSender() || isApprovedForAll(_from, _msgSender()), "ERC1155Tradable#onlyApproved: CALLER_NOT_ALLOWED" ); _; }
```

→ `_msgSender()`:
```solidity
{ return ContextMixin.msgSender(); }
```


---

## F059

- proxy: `0x3b3ee1931dc30c1957379fac9aba94d1c48a5405`
- impl: `0xe7c29cba93ef8017c7824dd0f25923c38d08065c`
- domain: Mint_Burn / **target function: `mintWithCreatorPaymentFactory`**

### Definitions of function `mintWithCreatorPaymentFactory` (1 contracts)

**NFT721Mint** (contract, `contracts/mixins/NFT721Mint.sol`)

```solidity
function mintWithCreatorPaymentFactory( string memory tokenIPFSPath, address paymentAddressFactory, bytes memory paymentAddressCallData ) public returns (uint256 tokenId) 
```

modifier: `[]`

body:
```solidity
{ address payable tokenCreatorPaymentAddress = _proxyCallAndReturnContractAddress( paymentAddressFactory, paymentAddressCallData ); tokenId = mintWithCreatorPaymentAddress(tokenIPFSPath, tokenCreatorPaymentAddress); }
```


---

## F060

- proxy: `0x68592c5c98c4f4a8a4bc6da2121e65da3d1c0917`
- impl: `0x4b2bb29d769b0d2150ea65c6286ee421b338c28e`
- domain: Mint_Burn / **target function: `removeMinter`**

### Definitions of function `removeMinter` (1 contracts)

**FiatTokenV1** (contract, `src/v1/FiatTokenV1.sol`)

```solidity
function removeMinter( address minter ) external onlyMasterMinter returns (bool) 
```

modifier: `['onlyMasterMinter']`

body:
```solidity
{ minters[minter] = false; minterAllowed[minter] = 0; emit MinterRemoved(minter); return true; }
```

**modifier `onlyMasterMinter`:**
```solidity
{ require( msg.sender == masterMinter, "FiatToken: caller is not the masterMinter" ); _; }
```


---
