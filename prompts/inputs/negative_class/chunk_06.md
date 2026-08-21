# PBS False-Negative Audit - Chunk 06 / 20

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


## F026

- proxy: `0xd50c71394cd6c27918d77cfcf1945b9ab588650e`
- impl: `0x28a8a1f917a9f8895874e8138cb52d9dc3497081`
- domain: Mint_Burn / **target function: `mint`**

### Definitions of function `mint` (3 contracts)

**AllocatorVaultV3_3** (contract, `src/allocator-vaults/AllocatorVaultV3_3.sol`)  ← LEAF

```solidity
function mint(uint256 shares, address receiver) public override notPaused nonReentrant returns (uint256) 
```

modifier: `[]`

body:
```solidity
{ uint256 maxShares = maxMint(receiver); require(shares > 0, "Cannot mint 0"); require(shares <= maxShares, "Exceeded max mint"); uint256 _underlying = previewMint(shares); _harvest(); IERC20(underlying).safeTransferFrom(msg.sender, address(this), _underlying); IERC20(underlying).forceApprove(address(strategy), _underlying); strategy.deposit(_underlying, address(this)); uint256 newShares = (shares * MAX_BPS) / (MAX_BPS - config.depositFee); uint256 feeShares = newShares - shares; totalUnderlying
```

Body checks:
```solidity
require(shares > 0, "Cannot mint 0");
require(shares <= maxShares, "Exceeded max mint");
```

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

**IERC4626** (interface, `lib/openzeppelin-contracts/contracts/interfaces/IERC4626.sol`)

```solidity
function mint(uint256 shares, address receiver) external returns (uint256 assets);
```

(declaration only)


---

## F027

- proxy: `0xa4966da44b03b43a71826025f39d880de1f9cbeb`
- impl: `0x228818e932952144d8c6c674ce8bbc3dd8681ca8`
- domain: Mint_Burn / **target function: `mintWithProof`**

### Definitions of function `mintWithProof` (1 contracts)

**ArtTokenUpgradeable** (contract, `/contracts/ERC721A/ArtTokenUpgradeable.sol`)  ← LEAF

```solidity
function mintWithProof( uint256 _quantity, uint256 _max, bytes32[] memory _proof ) external payable nonReentrant whenNotPaused 
```

modifier: `[]`

body:
```solidity
{ require(isAllowlistEnabled, "whitelist disabled"); isWhitelisted(_proof, _max); _beforeMint(_quantity, _max); _safeMint(msg.sender, _quantity); _afterMint(_quantity); }
```

Body checks:
```solidity
require(isAllowlistEnabled, "whitelist disabled");
```


---

## F028

- proxy: `0x495b01c1bc3b9203fde4362d9913c692fb661f3f`
- impl: `0xa378b259d98cacf287f61c8867cb9e22c4b54f54`
- domain: Mint_Burn / **target function: `returnAndMint`**

### Definitions of function `returnAndMint` (1 contracts)

**YureiPass** (contract, `src/contracts/YureiPass.sol`)  ← LEAF

```solidity
function returnAndMint(uint256 tokenId) external payable nonReentrant whenNotPaused 
```

modifier: `[]`

body:
```solidity
{ require(ownerOf(tokenId) == msg.sender, "you are not the owner"); require(msg.value >= priceWithDiscount, "not enough funds"); require(privateSupply + 1 <= privateSupplyLimit, "supply limit reached"); require(!privateMintingLedger[msg.sender], "already minted privately"); safeTransferFrom(msg.sender, spectreReceiver, tokenId); _safeMint(msg.sender, ++privateSupply); }
```

Body checks:
```solidity
require(ownerOf(tokenId) == msg.sender, "you are not the owner");
require(msg.value >= priceWithDiscount, "not enough funds");
require(privateSupply + 1 <= privateSupplyLimit, "supply limit reached");
require(!privateMintingLedger[msg.sender], "already minted privately");
```


---

## F029

- proxy: `0x294258fa3e2905f38c7a605fd37ff18985a89d4a`
- impl: `0x322d01a9c7d89df29d1d9adcdc7f56fe92ba4115`
- domain: Bridge_Message / **target function: `bridgeOFT`**

### Definitions of function `bridgeOFT` (1 contracts)

**AgentVaultManagerOFT** (contract, `src/AgentVaultManagerOFT.sol`)  ← LEAF

```solidity
function bridgeOFT( address _oftToken, uint256 _amount, uint32 _dstEid, bytes calldata _extraOptions, uint256 _nativeFee ) external payable 
```

modifier: `[]`

body:
```solidity
{ if (msg.sender != address(this)) revert CallerNotSelf(); address oftAdapter = trustedOFTs[_oftToken]; if (oftAdapter == address(0)) revert InvalidTrustedOFT(); // Update bridge assets tracking (increase for outgoing bridge) int256 previousBridgeAssets = bridgeAssets[_oftToken]; bridgeAssets[_oftToken] += _amount.toInt256(); emit BridgeAssetsUpdated( _oftToken, previousBridgeAssets, bridgeAssets[_oftToken] ); // Prepare LayerZero send parameters SendParam memory sendParam = SendParam({ dstEid: 
```

Body checks:
```solidity
revert CallerNotSelf();
revert InvalidTrustedOFT();
revert OFTBridgeFailed();
```


---

## F030

- proxy: `0x75571a52de30e2d7160af134798acfb80cc9c0be`
- impl: `0x2e5c2246531dc4b2f7637ddd92da2798ee0c9faa`
- domain: Mint_Burn / **target function: `burnFrom`**

### Definitions of function `burnFrom` (1 contracts)

**ERC20BurnableUpgradeable** (contract, `<single-file>`)

```solidity
function burnFrom(address account, uint256 amount) public virtual 
```

modifier: `[]`

body:
```solidity
{ uint256 decreasedAllowance = allowance(account, _msgSender()).sub(amount, "ERC20: burn amount exceeds allowance"); _approve(account, _msgSender(), decreasedAllowance); _burn(account, amount); }
```


---
