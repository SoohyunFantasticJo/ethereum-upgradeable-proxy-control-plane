# PBS False-Negative Audit - Chunk 04 / 20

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


## F016

- proxy: `0xc1d7a926635081d24f232969379556e08d87e10a`
- impl: `0xaf46a10963620ef537031ce71303354692f18615`
- domain: Mint_Burn / **target function: `mint`**

### Definitions of function `mint` (2 contracts)

**IERC4626** (interface, `lib/openzeppelin-contracts/contracts/interfaces/IERC4626.sol`)

```solidity
function mint(uint256 shares, address receiver) external returns (uint256 assets);
```

(declaration only)

**ERC4626Upgradeable** (contract, `lib/openzeppelin-contracts-upgradeable/contracts/token/ERC20/extensions/ERC4626Upgradeable.sol`)

```solidity
function mint(uint256 shares, address receiver) public virtual returns (uint256) 
```

modifier: `[]`

body:
```solidity
{ uint256 maxShares = maxMint(receiver); if (shares > maxShares) { revert ERC4626ExceededMaxMint(receiver, shares, maxShares); } uint256 assets = previewMint(shares); _deposit(_msgSender(), receiver, assets, shares); return assets; }
```

Body checks:
```solidity
revert ERC4626ExceededMaxMint(receiver, shares, maxShares);
```


---

## F017

- proxy: `0x1aed6e67279c5669b4af8a52e65ea0283b79334c`
- impl: `0x5c9ce63077071c0b8790f7a312c8f689e2108945`
- domain: Treasury / **target function: `withdraw`**

### Definitions of function `withdraw` (1 contracts)

**stakingManagerV2** (contract, `contracts/stakingManagerV2.sol`)  ← LEAF

```solidity
function withdraw() external 
```

modifier: `[]`

body:
```solidity
{ PoolStaker memory staker = poolStakers[msg.sender]; uint256 amount = staker.amount; require(staker.stakedTime + lockedTime <= block.timestamp && claimStart + lockedTime <= block.timestamp, 'you are not allowed to withdraw before locked Time'); require(amount > 0, "Withdraw amount can't be zero"); // Pay rewards harvestRewards(); //delete staker delete poolStakers[msg.sender]; // Update pool tokensStaked -= amount; // Withdraw tokens emit Withdraw(msg.sender, amount); stakeToken.safeTransfer(ms
```

Body checks:
```solidity
require(staker.stakedTime + lockedTime <= block.timestamp && claimStart + lockedTime <= block.timestamp, 'you are not allowed to withdraw before locked Time');
require(amount > 0, "Withdraw amount can't be zero");
```


---

## F018

- proxy: `0xfff9d7b0b6312ead0a1a993bf32f373449006f2f`
- impl: `0x159cfc49eba8c6342e7208534b53e67c21a43009`
- domain: Treasury / **target function: `withdraw`**

### Definitions of function `withdraw` (5 contracts)

**DfFinanceDeposits** (contract, `./contracts/deposits/DfFinanceDeposits.sol`)  ← LEAF

```solidity
function withdraw( address dfWallet, uint256 amountDAI, uint256 amountUSDC, uint256 amountETH, uint256 amountWBTC, address receiver, uint256 flashloanDAI, uint256 flashloanUSDC, FlashloanProvider flashloanType, address flashloanFromAddress ) public o
```

modifier: `['onlyOwnerOrAdmin']`

body:
```solidity
{ require(wallets[dfWallet].owner == msg.sender); require(receiver != address(0)); // Update states wallets[dfWallet].deposit = (amountDAI < wallets[dfWallet].deposit) ? sub(wallets[dfWallet].deposit, amountDAI) : 0; wallets[dfWallet].depositUSDC = (amountUSDC < wallets[dfWallet].depositUSDC) ? uint64(sub(wallets[dfWallet].depositUSDC, amountUSDC)) : 0; wallets[dfWallet].depositETH = (amountETH < wallets[dfWallet].depositETH) ? uint96(sub(wallets[dfWallet].depositETH, amountETH)) : 0; wallets[df
```

**modifier `onlyOwnerOrAdmin`:**
```solidity
{ require(msg.sender == owner || admins[msg.sender], "Permission denied"); _; }
```

Body checks:
```solidity
require(wallets[dfWallet].owner == msg.sender);
require(receiver != address(0));
```

**FundsManager** (contract, `./contracts/access/FundsManager.sol`)

```solidity
function withdraw(address token, uint256 amount) public onlyOwner 
```

modifier: `['onlyOwner']`

body:
```solidity
{ if (token == address(0x0)) { owner.transfer(amount); } else { IToken(token).universalTransfer(owner, amount); } }
```

**modifier `onlyOwner`:**
```solidity
{ require(msg.sender == owner, "Permission denied"); _; }
```

**IToken** (interface, `./contracts/interfaces/IToken.sol`)  ← LEAF

```solidity
function withdraw(uint amount) external;
```

(declaration only)

**IDfWallet** (interface, `./contracts/interfaces/IDfWallet.sol`)  ← LEAF

```solidity
function withdraw( address _tokenIn, address _cTokenIn, address _tokenOut, address _cTokenOut ) external payable;
```

(declaration only)

```solidity
function withdraw( address _tokenIn, address _cTokenIn, uint256 amountRedeem, address _tokenOut, address _cTokenOut, uint256 amountPayback ) external payable returns(uint256);
```

(declaration only)


---

## F019

- proxy: `0x289bcb95dc01f6cb3864e741b205c17874da22c9`
- impl: `0xf7309b901a9a13dc2ef977a4c4667ed8f75cd05a`
- domain: Mint_Burn / **target function: `mint`**

### Definitions of function `mint` (1 contracts)

**TokenRun** (contract, `<single-file>`)  ← LEAF

```solidity
function mint() public payable 
```

modifier: `[]`

body:
```solidity
{ require(enableMint, "mint not enabled"); require(totalSupply() < maxSupply(), "sold out"); require(msg.value >= mintPrice, "insufficient value"); require(mintAddr[msg.sender] < maxPerWallet, "reached the maximum"); mintAddr[msg.sender] += 1; safeMint(msg.sender, 1); soulBonding[totalSupply()] = msg.sender; }
```

Body checks:
```solidity
require(enableMint, "mint not enabled");
require(totalSupply() < maxSupply(), "sold out");
require(msg.value >= mintPrice, "insufficient value");
require(mintAddr[msg.sender] < maxPerWallet, "reached the maximum");
```


---

## F020

- proxy: `0xfe8de16f2663c61187c1e15fb04d773e6ac668cc`
- impl: `0xd0402b29d7bbafebbcee32970cac3a5234b8515d`
- domain: Fee_Parameter / **target function: `setFeeReceiver`**

### Definitions of function `setFeeReceiver` (2 contracts)

**ManageableVault** (contract, `contracts/abstract/ManageableVault.sol`)

```solidity
function setFeeReceiver(address receiver) external onlyVaultAdmin 
```

modifier: `['onlyVaultAdmin']`

body:
```solidity
{ _validateAddress(receiver, true); feeReceiver = receiver; emit SetFeeReceiver(msg.sender, receiver); }
```

**modifier `onlyVaultAdmin`:**
```solidity
{ _onlyRole(vaultRole(), msg.sender); _; }
```

→ `_onlyRole()`:
```solidity
{ require(accessControl.hasRole(role, account), "WMAC: hasnt role"); }
```

**IManageableVault** (interface, `contracts/interfaces/IManageableVault.sol`)

```solidity
function setFeeReceiver(address reciever) external;
```

(declaration only)


---
