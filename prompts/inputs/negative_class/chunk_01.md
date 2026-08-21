# PBS False-Negative Audit - Chunk 01 / 20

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


## F001

- proxy: `0x32b2a50a93ce946fb447ea5cff37e3571e2ab8e0`
- impl: `0x9cadd64555e5eb74437bb54ec652b7cd85739e12`
- domain: Treasury / **target function: `withdraw`**

### Definitions of function `withdraw` (1 contracts)

**DepositWithdrawToken** (contract, `src/core/coins/DepositWithdrawToken.sol`)

```solidity
function withdraw(uint256 _amount, uint8 _v, bytes32 _r, bytes32 _s) external virtual nonReentrant returns (uint256) 
```

modifier: `[]`

body:
```solidity
{ _checkPermissions(msg.sender); _assertWithdrawSignature(msg.sender, _amount, _v, _r, _s); return _withdrawTo(msg.sender, msg.sender, _amount); }
```


---

## F002

- proxy: `0x8644c0fded361d1920e068ba4b09996e26729435`
- impl: `0xf972f71332af1b7967ad21921b8ef4de84c94e72`
- domain: Treasury / **target function: `withdrawAtMaturity`**

### Definitions of function `withdrawAtMaturity` (1 contracts)

**Market** (contract, `contracts/Market.sol`)  ← LEAF

```solidity
function withdrawAtMaturity( uint256 maturity, uint256 positionAssets, uint256 minAssetsRequired, address receiver, address owner ) external returns (uint256 assetsDiscounted) 
```

modifier: `[]`

body:
```solidity
{ if (positionAssets == 0) revert ZeroWithdraw(); // reverts on failure FixedLib.checkPoolState(maturity, maxFuturePools, FixedLib.State.VALID, FixedLib.State.MATURED); FixedLib.Pool storage pool = fixedPools[maturity]; uint256 backupEarnings = pool.accrueEarnings(maturity); FixedLib.Position memory position = fixedDepositPositions[maturity][owner]; if (positionAssets > position.principal + position.fee) positionAssets = position.principal + position.fee; // verify if there are any penalties/fee
```

Body checks:
```solidity
revert ZeroWithdraw();
revert Disagreement();
revert InsufficientProtocolLiquidity();
```


---

## F003

- proxy: `0x386b76d9ca5f5fb150b6bfb35cf5379b22b26dd8`
- impl: `0x25df2d6ddca09c0f9fce19373896be075f4f7d98`
- domain: Bridge_Message / **target function: `bridgeETHTo`**

### Definitions of function `bridgeETHTo` (1 contracts)

**StandardBridge** (contract, `src/universal/StandardBridge.sol`)

```solidity
function bridgeETHTo(address _to, uint32 _minGasLimit, bytes calldata _extraData) public payable 
```

modifier: `[]`

body:
```solidity
{ _initiateBridgeETH(msg.sender, _to, msg.value, _minGasLimit, _extraData); }
```


---

## F004

- proxy: `0x6802df79bcbbf019fe5cb366ff25720d1365cfd3`
- impl: `0x4465f6f545ce5654362960e56d80ca6315de0072`
- domain: Mint_Burn / **target function: `burn`**

### Definitions of function `burn` (1 contracts)

**ERC1155BurnableUpgradeable** (contract, `@openzeppelin/contracts-upgradeable/token/ERC1155/extensions/ERC1155BurnableUpgradeable.sol`)

```solidity
function burn( address account, uint256 id, uint256 value ) public virtual 
```

modifier: `[]`

body:
```solidity
{ require( account == _msgSender() || isApprovedForAll(account, _msgSender()), "ERC1155: caller is not owner nor approved" ); _burn(account, id, value); }
```

Body checks:
```solidity
require( account == _msgSender() || isApprovedForAll(account, _msgSender()), "ERC1155: caller is not owner nor approved" );
```


---

## F005

- proxy: `0xd1b78d9c30671a8cf3a1fcc64de59d17f54a82c9`
- impl: `0x6710016c8dd9075f1be5f3f229a9439180019e0f`
- domain: Mint_Burn / **target function: `burnForPhysical`**

### Definitions of function `burnForPhysical` (1 contracts)

**ITEM** (contract, `contracts/ITEM.sol`)  ← LEAF

```solidity
function burnForPhysical(uint256 _amount) external 
```

modifier: `[]`

body:
```solidity
{ address caller = _msgSender(); uint256 currentPhysicalId = physicalId; if (!isPhysicalActive) revert ITEM__NotReadyYet(); physicalAmount[currentPhysicalId][caller] += _amount; burn(caller, currentPhysicalId, _amount); emit BurnedPhysical( currentPhysicalId, _amount, physicalAmount[currentPhysicalId][caller], caller ); }
```

Body checks:
```solidity
revert ITEM__NotReadyYet();
```


---
