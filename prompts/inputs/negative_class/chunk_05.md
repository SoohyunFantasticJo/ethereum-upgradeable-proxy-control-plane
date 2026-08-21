# PBS False-Negative Audit - Chunk 05 / 20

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


## F021

- proxy: `0xae03a16647824a4d80186c8c1837a3888ac17966`
- impl: `0x774ea6eaab1bd2ed8885c655907929fe0b5a738d`
- domain: Mint_Burn / **target function: `mint`**

### Definitions of function `mint` (1 contracts)

**CosmicGearsbyFrankMullerImpl** (contract, `src/CosmicGearsbyFrankMullerImpl.sol`)  ← LEAF

```solidity
function mint(address _to) external returns (uint256 tokenId) 
```

modifier: `[]`

body:
```solidity
{ MinterStruct storage m = minters[msg.sender]; tokenId = m.startId + m.minted; if(m.minterType != 1) revert notMinter(); if(tokenId > m.cap) revert mintCap(tokenId, m.cap); m.minted++; _mint(_to, tokenId); }
```

Body checks:
```solidity
revert notMinter();
revert mintCap(tokenId, m.cap);
```


---

## F022

- proxy: `0xc243d5ce20e73e25bf3d20f4c2c7cdafbcfe2a95`
- impl: `0x6d6f8323d898e69dfe0c6286fef9c870ca355916`
- domain: Mint_Burn / **target function: `mint`**

### Definitions of function `mint` (1 contracts)

**Mint_** (contract, `Mint_.sol`)  ← LEAF

```solidity
function mint(address addr, string memory url) public 
```

modifier: `[]`

body:
```solidity
{ require(msg.sender == server_address, "Address mismatch"); _safeMint(addr, counter + 1); _setTokenURI(counter + 1, url); counter += 1; }
```

Body checks:
```solidity
require(msg.sender == server_address, "Address mismatch");
```


---

## F023

- proxy: `0x031de51f3e8016514bd0963d0b2ab825a591db9a`
- impl: `0x0500e355c5342efa9dbc958d129a6949cc38794d`
- domain: Mint_Burn / **target function: `mint`**

### Definitions of function `mint` (1 contracts)

**EspTokenV2** (contract, `contracts/src/EspTokenV2.sol`)  ← LEAF

```solidity
function mint(address to, uint256 amount) public 
```

modifier: `[]`

body:
```solidity
{ require(msg.sender == rewardClaim, OnlyRewardClaim()); _mint(to, amount); }
```

Body checks:
```solidity
require(msg.sender == rewardClaim, OnlyRewardClaim());
```


---

## F024

- proxy: `0x4298449e248acdcb9da49bd452624b596ed56097`
- impl: `0xf04c3d441f3bb880adc5a73cb4c1b4a4048cbfa1`
- domain: Mint_Burn / **target function: `publicMint`**

### Definitions of function `publicMint` (1 contracts)

**Grumpies** (contract, `contracts/Grumpies.sol`)  ← LEAF

```solidity
function publicMint(bytes calldata signature, uint256 tokenId) external 
```

modifier: `[]`

body:
```solidity
{ if (saleState != SaleState.Public) revert SaleNotActive(); require(commit[_msgSender()] > 0, "no commit left"); _useAllowance(_msgSender(), tokenId, signature); totalSupply_++; _mint(_msgSender(), tokenId); }
```

Body checks:
```solidity
revert SaleNotActive();
require(commit[_msgSender()] > 0, "no commit left");
```


---

## F025

- proxy: `0x55573fa1aa85ee3d4e85156c38a02d4deca95ced`
- impl: `0x9aa2ecbdaa3d2c678ddd84751e0ad428a6383266`
- domain: Treasury / **target function: `withdraw`**

### Definitions of function `withdraw` (2 contracts)

**SoftVault** (contract, `lib/blueberry-core/contracts/vault/SoftVault.sol`)  ← LEAF

```solidity
function withdraw(uint256 shareAmount) external override nonReentrant returns (uint256 withdrawAmount) 
```

modifier: `[]`

body:
```solidity
{ if (shareAmount == 0) revert Errors.ZERO_AMOUNT(); IBErc20 bToken = getBToken(); IERC20Upgradeable underlyingToken = getUnderlyingToken(); IProtocolConfig config = getConfig(); _burn(msg.sender, shareAmount); uint256 uBalanceBefore = underlyingToken.balanceOf(address(this)); if (bToken.redeem(shareAmount) != 0) revert Errors.REDEEM_FAILED(shareAmount); uint256 uBalanceAfter = underlyingToken.balanceOf(address(this)); withdrawAmount = uBalanceAfter - uBalanceBefore; IERC20(address(underlyingTok
```

Body checks:
```solidity
revert Errors.ZERO_AMOUNT();
revert Errors.REDEEM_FAILED(shareAmount);
```

**ISoftVault** (interface, `lib/blueberry-core/contracts/interfaces/ISoftVault.sol`)

```solidity
function withdraw(uint256 amount) external returns (uint256 withdrawAmount);
```

(declaration only)


---
