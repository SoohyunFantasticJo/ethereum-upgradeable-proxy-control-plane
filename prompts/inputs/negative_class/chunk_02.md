# PBS False-Negative Audit - Chunk 02 / 20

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


## F006

- proxy: `0x282b7efecd4e53112fd330c1aa21fa9459d65ec9`
- impl: `0x1baf5746a78e80b3f3232d5a06029d81a6db68a8`
- domain: Treasury / **target function: `withdraw`**

### Definitions of function `withdraw` (1 contracts)

**TimeLock** (contract, `contracts/TimeLock.sol`)  ← LEAF

```solidity
function withdraw( uint256 lockBoxNumber, address beneficiary, string calldata _poolName ) external returns (bool) 
```

modifier: `[]`

body:
```solidity
{ require(poolLockTime[_poolName].exists, "Pool: not exists"); LockBoxStruct storage l = boxPool[_poolName][_msgSender()][ lockBoxNumber ]; require(l.balance > 0, "Benefeciary does not exists"); uint256 _unlockTime = l.depositTime.add( poolLockTime[_poolName].lockPeriod ); require(_unlockTime < block.timestamp, "Funds locked"); (uint256 amount, uint256 periods) = _calculateUnlockedTokens( beneficiary, lockBoxNumber, _poolName ); l.balance = l.balance.sub(amount); l.payed = l.payed.add(amount); l
```

Body checks:
```solidity
require(poolLockTime[_poolName].exists, "Pool: not exists");
require(l.balance > 0, "Benefeciary does not exists");
require(_unlockTime < block.timestamp, "Funds locked");
require( token.balanceOf(address(this)) >= amount && amount > 0, "Wrong amount or balance" );
```


---

## F007

- proxy: `0xe91e60bf51ea928518fd3e482c3ebc31e3b227ca`
- impl: `0x41eacd4f5d1d7df2657bee19ad988df5cfb14807`
- domain: Mint_Burn / **target function: `burn`**

### Definitions of function `burn` (1 contracts)

**UnikuraMembership** (contract, `contracts/UnikuraMembership/UnikuraMembership.sol`)  ← LEAF

```solidity
function burn(address from, uint256 id, uint256 amount) external 
```

modifier: `[]`

body:
```solidity
{ if (msg.sender != UnikuraMembershipStorage.layout().burnAddress) { revert BurnIncorrectSender(id, msg.sender); } _burn(from, id, amount); }
```

Body checks:
```solidity
revert BurnIncorrectSender(id, msg.sender);
```


---

## F008

- proxy: `0xd64430085ca6b1563fb10c67c120d14a643df876`
- impl: `0xc720b746f5363374754905bfb42b85c5565a414a`
- domain: Treasury / **target function: `withdraw`**

### Definitions of function `withdraw` (1 contracts)

**Vesting** (contract, `contracts/Vesting.sol`)  ← LEAF

```solidity
function withdraw(string memory name) public 
```

modifier: `[]`

body:
```solidity
{ require(canceled[name] == false, 'VESTING: Vesting has been canceled'); Item memory record = items[name]; Vested storage userRecord = records[msg.sender][name]; require(userRecord.amount != 0, 'VESTING: User Record does not exist'); require(userRecord.totalWithdrawn < userRecord.amount, 'VESTING: Exceeds allowed amount'); uint256 amountToWithdraw; uint256 totalAmountToWithdraw; if (withdrawRemainder[name]) { uint256 leftToWithdraw = userRecord.amount - userRecord.totalWithdrawn; userRecord.tot
```

Body checks:
```solidity
require(canceled[name] == false, 'VESTING: Vesting has been canceled');
require(userRecord.amount != 0, 'VESTING: User Record does not exist');
require(userRecord.totalWithdrawn < userRecord.amount, 'VESTING: Exceeds allowed amount');
require(record.startTime < block.timestamp, 'VESTING: Has not begun yet');
```


---

## F009

- proxy: `0xff7c59e2b5e2b08731b7cd6d61f0155957875dc7`
- impl: `0x61b35af29c4430d9813690e339e9b61907badbc1`
- domain: Mint_Burn / **target function: `executeBuyBurn`**

### Definitions of function `executeBuyBurn` (1 contracts)

**DXNPotUUPS_V2** (contract, `contracts/DXNPotUUPS_V2.sol`)  ← LEAF

```solidity
function executeBuyBurn(uint256 amountOutMinDXN, uint256 deadline) external nonReentrant 
```

modifier: `[]`

body:
```solidity
{ uint256 e = ethEligible; if (e == 0) revert NoEligibleEth(); if (rewardsLive) { _awardCallerTicket(msg.sender); } ethEligible = 0; uint256 dxnBought = swapAdapter.swapExactETHForDXN{value: e}( e, amountOutMinDXN, address(this), deadline ); bool ok = DXN.transfer(DEAD, dxnBought); if (!ok) revert TransferFailed(); uint256 goldMinted = 0; if (rewardsLive) { // Live mode: mint and distribute GOLD GOLD.mint(address(this), dxnBought); goldMinted = dxnBought; uint256 callerT = totalCallerTicketsThis
```

Body checks:
```solidity
revert NoEligibleEth();
revert TransferFailed();
```


---

## F010

- proxy: `0xd50c71394cd6c27918d77cfcf1945b9ab588650e`
- impl: `0x28a8a1f917a9f8895874e8138cb52d9dc3497081`
- domain: Treasury / **target function: `withdraw`**

### Definitions of function `withdraw` (3 contracts)

**AllocatorVaultV3_3** (contract, `src/allocator-vaults/AllocatorVaultV3_3.sol`)  ← LEAF

```solidity
function withdraw( uint256 _underlying, address receiver, address owner ) public override notPaused nonReentrant returns (uint256) 
```

modifier: `[]`

body:
```solidity
{ uint256 maxUnderlying = maxWithdraw(owner); require(_underlying > 0, "Cannot withdraw 0"); require(_underlying <= maxUnderlying, "Exceeded max withdraw"); _harvest(); uint256 assets = strategy.previewWithdraw(_underlying); uint256 shares = _convertToShares(assets, true); if (msg.sender != owner) { _spendAllowance(owner, msg.sender, shares); } _burn(owner, shares); if (config.hasCooldown) { IERC20(address(strategy)).safeTransfer(receiver, assets); } else { strategy.withdraw(_underlying, receive
```

Body checks:
```solidity
require(_underlying > 0, "Cannot withdraw 0");
require(_underlying <= maxUnderlying, "Exceeded max withdraw");
```

**ERC4626Upgradeable** (contract, `lib/openzeppelin-contracts-upgradeable/contracts/token/ERC20/extensions/ERC4626Upgradeable.sol`)

```solidity
function withdraw(uint256 assets, address receiver, address owner) public virtual returns (uint256) 
```

modifier: `[]`

body:
```solidity
{ uint256 maxAssets = maxWithdraw(owner); if (assets > maxAssets) { revert ERC4626ExceededMaxWithdraw(owner, assets, maxAssets); } uint256 shares = previewWithdraw(assets); _withdraw(_msgSender(), receiver, owner, assets, shares); return shares; }
```

Body checks:
```solidity
revert ERC4626ExceededMaxWithdraw(owner, assets, maxAssets);
```

**IERC4626** (interface, `lib/openzeppelin-contracts/contracts/interfaces/IERC4626.sol`)

```solidity
function withdraw(uint256 assets, address receiver, address owner) external returns (uint256 shares);
```

(declaration only)


---
