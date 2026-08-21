# PBS False-Negative Audit - Chunk 08 / 20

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


## F036

- proxy: `0xe107b144728dcac0250a6ee7ba09512ff8f8059f`
- impl: `0x0253179c8a6a564624ac1ee462119133345d6cbe`
- domain: Mint_Burn / **target function: `burn`**

### Definitions of function `burn` (1 contracts)

**ERC721BurnableUpgradeable** (contract, `@openzeppelin/contracts-upgradeable/token/ERC721/extensions/ERC721BurnableUpgradeable.sol`)

```solidity
function burn(uint256 tokenId) public virtual 
```

modifier: `[]`

body:
```solidity
{ //solhint-disable-next-line max-line-length require(_isApprovedOrOwner(_msgSender(), tokenId), "ERC721: caller is not token owner or approved"); _burn(tokenId); }
```

Body checks:
```solidity
require(_isApprovedOrOwner(_msgSender(), tokenId), "ERC721: caller is not token owner or approved");
```


---

## F037

- proxy: `0xf933f97d4d1f3a245401d0f70769ead59d34b047`
- impl: `0x32ef5e7e1b7c917998033b3368d5001e4a6d7525`
- domain: Mint_Burn / **target function: `swordMint`**

### Definitions of function `swordMint` (1 contracts)

**MountainNFT** (contract, `contracts/dodofrens/myfrens/MountainNFT.sol`)  ← LEAF

```solidity
function swordMint(uint32 swordId, uint32 qty) public nonReentrant 
```

modifier: `[]`

body:
```solidity
{ require(totalSupply() + qty <= MAX_SUPPLY, 'Cannot exceed total supply'); require(__whitelistSaleActive, 'Whitelist Sale has not started'); require(__swordContract.balanceOf(_msgSender(), swordId) >= qty, 'Not enough swords to redeem'); __swordContract.burn(_msgSender(), swordId, qty); // Mint NFTs uint256 _tokenId = totalSupply(); _safeMint(_msgSender(), qty); // set Gen0 for game for (uint32 i = 0; i < qty; i++) { __upgraded.set(_tokenId + i); } if (swordId < 3) { // Common/Uncommon/Rare, do
```

Body checks:
```solidity
require(totalSupply() + qty <= MAX_SUPPLY, 'Cannot exceed total supply');
require(__whitelistSaleActive, 'Whitelist Sale has not started');
require(__swordContract.balanceOf(_msgSender(), swordId) >= qty, 'Not enough swords to redeem');
```


---

## F038

- proxy: `0x86d1b857b2165592a946eec7e53cc1596ecedf09`
- impl: `0x517213b0d4f3b356ef087b1dc4250a8f088f9105`
- domain: Treasury / **target function: `withdraw`**

### Definitions of function `withdraw` (1 contracts)

**MultiReward** (contract, `<single-file>`)  ← LEAF

```solidity
function withdraw(uint amount) public 
```

modifier: `[]`

body:
```solidity
{ // update index for (uint i = 1; i <= rewardsId; i++) { updateRewardIndex(i); distributeReward(i, msg.sender); } if (amount > userStaked[msg.sender]) { amount = userStaked[msg.sender]; } uint balance = stakeToken.balanceOf(address(this)); require(balance >= amount, "Insufficient balance"); // update state userStaked[msg.sender] -= amount; totalStaked -= amount; // transfer asset stakeToken.safeTransfer(msg.sender, amount); emit Withdraw(msg.sender, amount, block.number); }
```

Body checks:
```solidity
require(balance >= amount, "Insufficient balance");
```


---

## F039

- proxy: `0xfe8de16f2663c61187c1e15fb04d773e6ac668cc`
- impl: `0xd0402b29d7bbafebbcee32970cac3a5234b8515d`
- domain: Treasury / **target function: `withdrawToken`**

### Definitions of function `withdrawToken` (2 contracts)

**ManageableVault** (contract, `contracts/abstract/ManageableVault.sol`)

```solidity
function withdrawToken( address token, uint256 amount, address withdrawTo ) external onlyVaultAdmin 
```

modifier: `['onlyVaultAdmin']`

body:
```solidity
{ IERC20(token).safeTransfer(withdrawTo, amount); emit WithdrawToken(msg.sender, token, withdrawTo, amount); }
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
function withdrawToken( address token, uint256 amount, address withdrawTo ) external;
```

(declaration only)


---

## F040

- proxy: `0xc5b07a55501014f36ec5d39d950a321439f6dd76`
- impl: `0x00463e35640fdec2b4ea7175bb882bb766b95c39`
- domain: Mint_Burn / **target function: `burn`**

### Definitions of function `burn` (1 contracts)

**MetaMoja** (contract, `contracts/MetaMoja.sol`)  ← LEAF

```solidity
function burn(uint256 _tokenId) public nonReentrant 
```

modifier: `[]`

body:
```solidity
{ require(_msgSender() == ownerOf(_tokenId), "Invalid owner"); _burn(_tokenId); }
```

Body checks:
```solidity
require(_msgSender() == ownerOf(_tokenId), "Invalid owner");
```


---
