# PBS False-Negative Audit - Chunk 20 / 20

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


## F096

- proxy: `0x80314d77e86d70a67126da86ec823f5fc018c010`
- impl: `0x58b8c376cbd6d57df0a5d495079f57b90fc82865`
- domain: Oracle / **target function: `oracleRegister`**

### Definitions of function `oracleRegister` (1 contracts)

**OracleProtectionManager** (contract, `contracts/oracleprotection/OracleProtectionManager.sol`)  ← LEAF

```solidity
function oracleRegister(address _account) public virtual 
```

modifier: `[]`

body:
```solidity
{ address oracleAddress = _hypernativeOracle(); IHypernativeOracle oracle = IHypernativeOracle(oracleAddress); if (hypernativeOracleIsStrictMode()) { oracle.registerStrict(_account); } else { oracle.register(_account); } }
```


---

## F097

- proxy: `0xf0b5b6126ec7ec4b12e52ce184a47d59bba752b0`
- impl: `0xb668497be5b320791099b740b5f6a75bce3ee306`
- domain: Fee_Parameter / **target function: `setRateManager`**

### Definitions of function `setRateManager` (1 contracts)

**BasePool** (contract, `src/staking/BasePool.sol`)

```solidity
function setRateManager(address _rateManager) public onlyDao 
```

modifier: `['onlyDao']`

body:
```solidity
{ _setRateManager(_rateManager); }
```

**modifier `onlyDao`:**
```solidity
{ _onlyDao(); _; }
```

→ `_onlyDao()`:
```solidity
{ if (msg.sender != dao) revert Errors.PermissionDenied(); }
```


---

## F098

- proxy: `0xf52834404a51f5af1cdbeedaa95b60c8b2187ba0`
- impl: `0xc3d127c37957492955c11e15ccf1d2f20010230f`
- domain: Fee_Parameter / **target function: `setFeeReceiver`**

### Definitions of function `setFeeReceiver` (1 contracts)

**IdleCDO** (contract, `contracts/IdleCDO.sol`)

```solidity
function setFeeReceiver(address _feeReceiver) external 
```

modifier: `[]`

body:
```solidity
{ _checkOnlyOwner(); require((feeReceiver = _feeReceiver) != address(0), '0'); }
```

Body checks:
```solidity
require((feeReceiver = _feeReceiver) != address(0), '0');
```


---

## F099

- proxy: `0x386b76d9ca5f5fb150b6bfb35cf5379b22b26dd8`
- impl: `0x25df2d6ddca09c0f9fce19373896be075f4f7d98`
- domain: Bridge_Message / **target function: `finalizeBridgeERC20`**

### Definitions of function `finalizeBridgeERC20` (1 contracts)

**StandardBridge** (contract, `src/universal/StandardBridge.sol`)

```solidity
function finalizeBridgeERC20( address _localToken, address _remoteToken, address _from, address _to, uint256 _amount, bytes calldata _extraData ) public onlyOtherBridge 
```

modifier: `['onlyOtherBridge']`

body:
```solidity
{ require(paused() == false, "StandardBridge: paused"); if (_isOptimismMintableERC20(_localToken)) { require( _isCorrectTokenPair(_localToken, _remoteToken), "StandardBridge: wrong remote token for Optimism Mintable ERC20 local token" ); OptimismMintableERC20(_localToken).mint(_to, _amount); } else { deposits[_localToken][_remoteToken] = deposits[_localToken][_remoteToken] - _amount; IERC20(_localToken).safeTransfer(_to, _amount); } // Emit the correct events. By default this will be ERC20Bridge
```

**modifier `onlyOtherBridge`:**
```solidity
{ require( msg.sender == address(messenger) && messenger.xDomainMessageSender() == address(otherBridge), "StandardBridge: function can only be called from the other bridge" ); _; }
```

→ `xDomainMessageSender()`:
```solidity
{ require( xDomainMsgSender != Constants.DEFAULT_L2_SENDER, "CrossDomainMessenger: xDomainMessageSender is not set" ); return xDomainMsgSender; }
```

Body checks:
```solidity
require(paused() == false, "StandardBridge: paused");
```


---

## F100

- proxy: `0x842ffbf1ad5314503904626122376f71603a3cf9`
- impl: `0x4b1576df8d8911d2f404391a7f8facefa7f4b6da`
- domain: Ownership_Role / **target function: `setAdminFee`**

### Definitions of function `setAdminFee` (1 contracts)

**Pool** (contract, `contracts/Pool.sol`)

```solidity
function setAdminFee(uint32 rate, address feeShareRecipient, uint16 feeShareSplit) external 
```

modifier: `[]`

body:
```solidity
{ BorrowLogic._setAdminFee(_storage, _getFeeShareStorage(), rate, feeShareRecipient, feeShareSplit); emit AdminFeeUpdated(rate, feeShareRecipient, feeShareSplit); }
```


---
