# PBS False-Negative Audit - Chunk 15 / 20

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


## F071

- proxy: `0xc5b07a55501014f36ec5d39d950a321439f6dd76`
- impl: `0x00463e35640fdec2b4ea7175bb882bb766b95c39`
- domain: Mint_Burn / **target function: `preMint`**

### Definitions of function `preMint` (1 contracts)

**MetaMoja** (contract, `contracts/MetaMoja.sol`)  ← LEAF

```solidity
function preMint( address _to, uint256 _mintAmount, uint256 _maxMintableAmount, bytes32[] calldata _merkleProof ) external payable mintCompliance(_mintAmount) saleCompliance(_to, _mintAmount, isPreActive) nonReentrant 
```

modifier: `[]`

body:
```solidity
{ require( _mintAmount <= _maxMintableAmount - _amountMinted[_to], "Insufficient mints left" ); require( _verify(_to, _maxMintableAmount, _merkleProof), "Invalid Merkle Proof" ); unchecked { _amountMinted[_to] += _mintAmount; } _safeMint(_to, _mintAmount); uint256 mintAmountLeft; unchecked { mintAmountLeft = _maxMintableAmount - _amountMinted[_to]; } emit MintAmount(mintAmountLeft, totalMinted(), _to); }
```

Body checks:
```solidity
require( _mintAmount <= _maxMintableAmount - _amountMinted[_to], "Insufficient mints left" );
require( _verify(_to, _maxMintableAmount, _merkleProof), "Invalid Merkle Proof" );
```


---

## F072

- proxy: `0xcc5460cf8f81caa790b87910364e67ddb50e242b`
- impl: `0x83e8e110a18e1d40b40a4b7b4ecad1d5f8ee4930`
- domain: Pause / **target function: `unpause`**

### Definitions of function `unpause` (1 contracts)

**EigenpiePreDepositHelper** (contract, `contracts/EigenpiePreDepositHelper.sol`)  ← LEAF

```solidity
function unpause() external onlyDefaultAdmin 
```

modifier: `['onlyDefaultAdmin']`

body:
```solidity
{ _unpause(); }
```

**modifier `onlyDefaultAdmin`:**
```solidity
{ if (!IAccessControl(address(eigenpieConfig)).hasRole(EigenpieConstants.DEFAULT_ADMIN_ROLE, msg.sender)) { revert IEigenpieConfig.CallerNotEigenpieConfigAdmin(); } _; }
```


---

## F073

- proxy: `0xcaf7d2ae2c8de1512b2bd392eebb0b95192b2262`
- impl: `0x7545202873b706317ca8ccc7479fb4b21098b205`
- domain: Pause / **target function: `pause`**

### Definitions of function `pause` (2 contracts)

**CampaignFactory** (contract, `contracts/CampaignFactory.sol`)  ← LEAF

```solidity
function pause(uint256 campaignId) external 
```

modifier: `[]`

body:
```solidity
{ _requireOnlyOwner(); Campaign memory campaign = campaigns[campaignId]; if (campaign.endTime < uint48(block.timestamp)) revert CampaignIsExpired(); if (campaign.paused) revert CampaignAlreadyPaused(); campaign.paused = true; campaigns[campaignId] = campaign; emit CampaignPaused(campaignId); }
```

Body checks:
```solidity
revert CampaignIsExpired();
revert CampaignAlreadyPaused();
```

**ICampaignFactory** (interface, `contracts/ICampaignFactory.sol`)

```solidity
function pause(uint256 campaignId) external;
```

(declaration only)


---

## F074

- proxy: `0x68592c5c98c4f4a8a4bc6da2121e65da3d1c0917`
- impl: `0x4b2bb29d769b0d2150ea65c6286ee421b338c28e`
- domain: Pause / **target function: `pause`**

### Definitions of function `pause` (1 contracts)

**Pausable** (contract, `src/v1/Pausable.sol`)

```solidity
function pause() external onlyPauser 
```

modifier: `['onlyPauser']`

body:
```solidity
{ paused = true; emit Pause(); }
```

**modifier `onlyPauser`:**
```solidity
{ require(msg.sender == pauser, "Pausable: caller is not the pauser"); _; }
```


---

## F075

- proxy: `0xf52834404a51f5af1cdbeedaa95b60c8b2187ba0`
- impl: `0xc3d127c37957492955c11e15ccf1d2f20010230f`
- domain: Pause / **target function: `pause`**

### Definitions of function `pause` (1 contracts)

**IdleCDO** (contract, `contracts/IdleCDO.sol`)

```solidity
function pause() external 
```

modifier: `[]`

body:
```solidity
{ _checkOnlyOwnerOrGuardian(); _pause(); }
```


---
