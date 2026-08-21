# PBS False-Negative Audit - Chunk 19 / 20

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


## F091

- proxy: `0x6c4f65d3e7da3bc1f00194aa81fc00fc4916f229`
- impl: `0x4fd7e62edcf34e4f31e99ca0f6af84130947d3d7`
- domain: Treasury / **target function: `withdraw`**

### Definitions of function `withdraw` (2 contracts)

**BentCVXRewarder** (contract, `contracts/bentCVX/BentCVXRewarder.sol`)  ← LEAF

```solidity
function withdraw(address _user, uint256 _amount) external override onlyBentCVXStaking 
```

modifier: `['onlyBentCVXStaking']`

body:
```solidity
{ require( balanceOf[_user] >= _amount && _amount != 0, Errors.INVALID_AMOUNT ); _updateAccPerShare(true, _user); _burn(_user, _amount); _updateUserRewardDebt(_user); emit Withdraw(_user, _amount); }
```

**modifier `onlyBentCVXStaking`:**
```solidity
{ require(bentCVXStaking == _msgSender(), Errors.UNAUTHORIZED); _; }
```

→ `_msgSender()`:
```solidity
{ return msg.sender; }
```

Body checks:
```solidity
require( balanceOf[_user] >= _amount && _amount != 0, Errors.INVALID_AMOUNT );
```

**IBentCVXRewarder** (interface, `contracts/interfaces/IBentCVXRewarder.sol`)

```solidity
function withdraw(address _user, uint256 _amount) external;
```

(declaration only)


---

## F092

- proxy: `0x842ffbf1ad5314503904626122376f71603a3cf9`
- impl: `0x4b1576df8d8911d2f404391a7f8facefa7f4b6da`
- domain: Treasury / **target function: `withdrawAdminFees`**

### Definitions of function `withdrawAdminFees` (1 contracts)

**Pool** (contract, `contracts/Pool.sol`)

```solidity
function withdrawAdminFees(address recipient) external nonReentrant 
```

modifier: `[]`

body:
```solidity
{ uint256 amount = _unscale(BorrowLogic._withdrawAdminFees(_storage, recipient), false); /* Transfer cash from Pool to recipient */ _storage.currencyToken.safeTransfer(recipient, amount); emit AdminFeesWithdrawn(recipient, amount); }
```


---

## F093

- proxy: `0xb202ccbebb4c472657f16f30bf277d3be7f4781a`
- impl: `0xebe9ad0be3ec72c3df0389b51471d4d3ab441a28`
- domain: Treasury / **target function: `withdraw`**

### Definitions of function `withdraw` (2 contracts)

**UZV1Staking** (contract, `contracts/UZV1Staking.sol`)  ← LEAF

```solidity
function withdraw(uint256 _amount) external override whenNotPaused returns (uint256) 
```

modifier: `[]`

body:
```solidity
{ return _withdraw(activeTokens[0], _amount); }
```

```solidity
function withdraw(address _lpToken, uint256 _amount) external override whenNotPaused returns (uint256) 
```

modifier: `[]`

body:
```solidity
{ return _withdraw(_lpToken, _amount); }
```

**IUZV1Staking** (interface, `contracts/interfaces/IUZV1Staking.sol`)

```solidity
function withdraw(uint256 _amount) external returns (uint256);
```

(declaration only)

```solidity
function withdraw(address _lpToken, uint256 _amount) external returns (uint256);
```

(declaration only)


---

## F094

- proxy: `0x89b185485b9961a9177260174de6d95a5101be71`
- impl: `0x33c85f51b3d5b80d650add4e46255dbecd07c977`
- domain: Oracle / **target function: `feedOraclePrice`**

### Definitions of function `feedOraclePrice` (1 contracts)

**XAnchorBridge** (contract, `ethereum/XAnchorBridge.sol`)  ← LEAF

```solidity
function feedOraclePrice( bytes memory oraclePriceVAA ) external 
```

modifier: `[]`

body:
```solidity
{ WormholeCoreBridge wormholeCoreBridge = WormholeCoreBridge( WORMHOLE_CORE_BRIDGE ); ( WormholeCoreBridge.VM memory oraclePriceVM, bool validOraclePriceVAA, string memory reasonValidOraclePriceVAA ) = wormholeCoreBridge.parseAndVerifyVM( oraclePriceVAA ); require( validOraclePriceVAA, reasonValidOraclePriceVAA ); require( oraclePriceVM.emitterAddress == TERRA_ANCHOR_BRIDGE_ADDRESS, "message does not come from terra anchor bridge" ); require( oraclePriceVM.payload.length == 32, "invalid oraclePr
```

Body checks:
```solidity
require( validOraclePriceVAA, reasonValidOraclePriceVAA );
require( oraclePriceVM.emitterAddress == TERRA_ANCHOR_BRIDGE_ADDRESS, "message does not come from terra anchor bridge" );
require( oraclePriceVM.payload.length == 32, "invalid oraclePriceVAA encoded length" );
require( oraclePriceVM.timestamp > exchangeRateTimestamp, "oracle price is stale" );
```


---

## F095

- proxy: `0xda3cb1b836678255dda230c3853dc491296b2374`
- impl: `0x29c829792dba54d8532ad142e46cf929dc21f9a0`
- domain: Oracle / **target function: `setPythOracle`**

### Definitions of function `setPythOracle` (1 contracts)

**PythPriceProvider** (contract, `contracts/priceOracle/priceproviders/PythPriceProvider.sol`)  ← LEAF

```solidity
function setPythOracle(address newPythOracle) public onlyModerator 
```

modifier: `['onlyModerator']`

body:
```solidity
{ require(newPythOracle != address(0), "PythPriceProvider: Invalid priceProvider!"); pythOracle = newPythOracle; emit SetPythOracle(newPythOracle); }
```

**modifier `onlyModerator`:**
```solidity
{ require(hasRole(MODERATOR_ROLE, msg.sender), "Caller is not the moderator"); _; }
```

→ `hasRole()`:
```solidity
{ return _roles[role].members[account]; }
```

Body checks:
```solidity
require(newPythOracle != address(0), "PythPriceProvider: Invalid priceProvider!");
```


---
