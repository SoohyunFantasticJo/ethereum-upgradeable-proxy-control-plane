# PBS False-Negative Audit - Chunk 10 / 20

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


## F046

- proxy: `0x5c28366e45e73c3c651642b07af612fc75bd9bf7`
- impl: `0x5273b493d81c1d2edff9093c8dc634637918317d`
- domain: Mint_Burn / **target function: `freeMint`**

### Definitions of function `freeMint` (1 contracts)

**NFTSale** (contract, `contracts/NFTSale.sol`)  ← LEAF

```solidity
function freeMint() external 
```

modifier: `[]`

body:
```solidity
{ require(_canMintFree(_msgSender()), "mint limited"); NFT_CONTRACT.mint(_msgSender()); _wlBought[_msgSender()] = _wlBought[_msgSender()] + 1; emit FreeNFTMinted(_msgSender(), 1); }
```

Body checks:
```solidity
require(_canMintFree(_msgSender()), "mint limited");
```


---

## F047

- proxy: `0xb48c6b24f36307c7a1f2a9281e978a9ef2902ba5`
- impl: `0x39eacef0ee562109df742c989e9d5227d4c17d2e`
- domain: Mint_Burn / **target function: `burnFrom`**

### Definitions of function `burnFrom` (1 contracts)

**ERC20BurnableUpgradeable** (contract, `lib/openzeppelin-contracts-upgradeable/contracts/token/ERC20/extensions/ERC20BurnableUpgradeable.sol`)

```solidity
function burnFrom(address account, uint256 value) public virtual 
```

modifier: `[]`

body:
```solidity
{ _spendAllowance(account, _msgSender(), value); _burn(account, value); }
```


---

## F048

- proxy: `0xe0e0b996e793b9305a22cbcd58cea55b821e0d54`
- impl: `0x727a07b3febeab40af4320a3da307c226d10b3c0`
- domain: Treasury / **target function: `withdraw`**

### Definitions of function `withdraw` (1 contracts)

**stakingManagerV1** (contract, `contracts/stakingManagerV1.sol`)  ← LEAF

```solidity
function withdraw() external 
```

modifier: `[]`

body:
```solidity
{ require(!isBlacklisted[_msgSender()], 'This Address is Blacklisted'); require(!withdrawLocked, 'Withdraw are Locked'); PoolStaker memory staker = poolStakers[msg.sender]; uint256 amount = staker.amount; require(amount > 0, "Withdraw amount can't be zero"); require(withdrawLockedTime + claimStart <= block.timestamp && staker.withdrawalTime <= block.timestamp, 'Withdrawals are locked for locked time'); // claim pending rewards _harvestRewards(msg.sender); // Unstaked tokens emit Unstaked(msg.sen
```

Body checks:
```solidity
require(!isBlacklisted[_msgSender()], 'This Address is Blacklisted');
require(!withdrawLocked, 'Withdraw are Locked');
require(amount > 0, "Withdraw amount can't be zero");
require(withdrawLockedTime + claimStart <= block.timestamp && staker.withdrawalTime <= block.timestamp, 'Withdrawals are locked for locked time');
```


---

## F049

- proxy: `0x5c28366e45e73c3c651642b07af612fc75bd9bf7`
- impl: `0x5273b493d81c1d2edff9093c8dc634637918317d`
- domain: Mint_Burn / **target function: `mint`**

### Definitions of function `mint` (2 contracts)

**NFTSale** (contract, `contracts/NFTSale.sol`)  ← LEAF

```solidity
function mint() external payable 
```

modifier: `[]`

body:
```solidity
{ require(msg.value >= _salePrice, "insufficient balance"); NFT_CONTRACT.mint(_msgSender()); // refund if (msg.value > _salePrice) { payable(_msgSender()).transfer(msg.value - _salePrice); } emit NFTMinted(_msgSender(), 1); }
```

Body checks:
```solidity
require(msg.value >= _salePrice, "insufficient balance");
```

**INFTMintable** (interface, `contracts/interfaces/INFTMintable.sol`)  ← LEAF

```solidity
function mint(address _recipient) external;
```

(declaration only)


---

## F050

- proxy: `0x871770e3e03bfaefa3597056e540a1a9c9ac7f6b`
- impl: `0x851bf5940ff334e9e5e6e240ca3f78057e287377`
- domain: Mint_Burn / **target function: `BurnRootx_mintSrootx`**

### Definitions of function `BurnRootx_mintSrootx` (1 contracts)

**BearXNFTStaking** (contract, `<single-file>`)  ← LEAF

```solidity
function BurnRootx_mintSrootx (uint256 _amount) public 
```

modifier: `[]`

body:
```solidity
{ require(IERC20Upgradeable(ROOTxTokenAddress).allowance(msg.sender, 0x871770E3e03bFAEFa3597056e540A1A9c9aC7f6b) >= _amount, "You have to approve rootx to staking contract"); IERC20Upgradeable(ROOTxTokenAddress).transferFrom(msg.sender, 0x871770E3e03bFAEFa3597056e540A1A9c9aC7f6b, _amount); ERC20Upgradeable(ROOTxTokenAddress)._burn(_amount); IERC20Upgradeable(SROOTxTokenAddress).mintToken(msg.sender, _amount.mul(5)); }
```


---
