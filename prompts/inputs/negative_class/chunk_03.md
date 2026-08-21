# PBS False-Negative Audit - Chunk 03 / 20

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


## F011

- proxy: `0x2bdbdb994fb7e7772eaa16ccc41430e095d0706a`
- impl: `0xe02a2ccadab3e071ec43c3ee350a79b7a09d8155`
- domain: Mint_Burn / **target function: `burnBatch`**

### Definitions of function `burnBatch` (1 contracts)

**SimpleSmartTrendVault** (contract, `contracts/vaults/SimpleSmartTrendVault.sol`)  ← LEAF

```solidity
function burnBatch(Product[] calldata products) external 
```

modifier: `[]`

body:
```solidity
{ uint256 totalPayoff = _burnBatch(products); if (totalPayoff > 0) { collateral.safeTransfer(_msgSender(), totalPayoff); } }
```


---

## F012

- proxy: `0xc9a0b20d522aeeac5d8d6ba13146a073a97b326a`
- impl: `0x423c8b7d2eb692d1a234d697e529ca670c7105f1`
- domain: Mint_Burn / **target function: `burn`**

### Definitions of function `burn` (2 contracts)

**DeNFT** (contract, `contracts/NFT/DeNFT.sol`)  ← LEAF

```solidity
function burn(uint256 _tokenId) public virtual override onlyMinter 
```

modifier: `['onlyMinter']`

body:
```solidity
{ // code ported from @openzeppelin/contracts-upgradeable/token/ERC721/extensions/ERC721BurnableUpgradeable.sol require( _isApprovedOrOwner(_msgSender(), _tokenId), "ERC721Burnable: caller is not owner nor approved" ); _burn(_tokenId); // code ported from @openzeppelin/contracts-upgradeable/token/ERC721/extensions/ERC721URIStorageUpgradeable.sol if (bytes(_tokenURIs[_tokenId]).length != 0) { delete _tokenURIs[_tokenId]; } }
```

**modifier `onlyMinter`:**
```solidity
{ if (!hasMinterAccess(msg.sender)) revert AdminBadRole(); _; }
```

→ `hasMinterAccess()`:
```solidity
{ for (uint256 i = 0; i < minters.length; ++i) { if (minters[i] == sender) { return true; } } return false; }
```

Body checks:
```solidity
require( _isApprovedOrOwner(_msgSender(), _tokenId), "ERC721Burnable: caller is not owner nor approved" );
```

**IDeNFT** (interface, `contracts/NFT/interfaces/IDeNFT.sol`)

```solidity
function burn(uint256 _tokenId) external;
```

(declaration only)


---

## F013

- proxy: `0x80314d77e86d70a67126da86ec823f5fc018c010`
- impl: `0x58b8c376cbd6d57df0a5d495079f57b90fc82865`
- domain: Oracle / **target function: `isOracleApprovedAllowEOA`**

### Definitions of function `isOracleApprovedAllowEOA` (2 contracts)

**IOracleProtectionManager** (interface, `contracts/interfaces/oracleprotection/IOracleProtectionManager.sol`)

```solidity
function isOracleApprovedAllowEOA(address _msgSender) external returns (bool);
```

(declaration only)

**OracleProtectionManager** (contract, `contracts/oracleprotection/OracleProtectionManager.sol`)  ← LEAF

```solidity
function isOracleApprovedAllowEOA(address _sender) public returns (bool)
```

modifier: `[]`

body:
```solidity
{ address oracleAddress = _hypernativeOracle(); //without an oracle address set, allow all through if (oracleAddress == address(0)) { return true; } // any accounts are blocked if blacklisted IHypernativeOracle oracle = IHypernativeOracle(oracleAddress); if (oracle.isBlacklistedContext( tx.origin,_sender) ){ return false; } //smart contracts (delegate calls) are blocked if they havent registered and waited if ( _sender != tx.origin && msg.sender.code.length != 0 && !oracle.isTimeExceeded(_sender
```


---

## F014

- proxy: `0x1fbb6c6251f22f5e852aeae965f5efd8a8eb12cd`
- impl: `0xd57dcd612c5f04797fccc24f22a43f42602bd8f2`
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

## F015

- proxy: `0xef2a435e5ee44b2041100ef8cbc8ae035166606c`
- impl: `0x4a5d61aba7d845bc71d4e2f2dd7c35d9c5fb55b8`
- domain: Pause / **target function: `pause`**

### Definitions of function `pause` (2 contracts)

**Pausable** (contract, `lib/eigenlayer-middleware/lib/eigenlayer-contracts/src/contracts/permissions/Pausable.sol`)

```solidity
function pause(uint256 newPausedStatus) external onlyPauser 
```

modifier: `['onlyPauser']`

body:
```solidity
{ // verify that the `newPausedStatus` does not *unflip* any bits (i.e. doesn't unpause anything, all 1 bits remain) require((_paused & newPausedStatus) == _paused, "Pausable.pause: invalid attempt to unpause functionality"); _paused = newPausedStatus; emit Paused(msg.sender, newPausedStatus); }
```

**modifier `onlyPauser`:**
```solidity
{ require(pauserRegistry.isPauser(msg.sender), "msg.sender is not permissioned as pauser"); _; }
```

Body checks:
```solidity
require((_paused & newPausedStatus) == _paused, "Pausable.pause: invalid attempt to unpause functionality");
```

**IPausable** (interface, `lib/eigenlayer-middleware/lib/eigenlayer-contracts/src/contracts/interfaces/IPausable.sol`)

```solidity
function pause(uint256 newPausedStatus) external;
```

(declaration only)


---
