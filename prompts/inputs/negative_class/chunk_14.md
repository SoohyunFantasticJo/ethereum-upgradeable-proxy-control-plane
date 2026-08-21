# PBS False-Negative Audit - Chunk 14 / 20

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


## F066

- proxy: `0xa9ad6830180f9c150349f2cecadd710586e35cb7`
- impl: `0x0a3a72b35bb62b12ca1d1610616f48aa6effda8b`
- domain: Mint_Burn / **target function: `mint`**

### Definitions of function `mint` (2 contracts)

**FractionalToken** (contract, `contracts/FractionalToken.sol`)  ← LEAF

```solidity
function mint(address _to, uint256 _amount) external override onlyTreasury 
```

modifier: `['onlyTreasury']`

body:
```solidity
{ _mint(_to, _amount); }
```

**modifier `onlyTreasury`:**
```solidity
{ require(msg.sender == treasury, "Only treasury"); _; }
```

**IFractionalToken** (interface, `contracts/interfaces/IFractionalToken.sol`)

```solidity
function mint(address to, uint256 amount) external;
```

(declaration only)


---

## F067

- proxy: `0xc9a0b20d522aeeac5d8d6ba13146a073a97b326a`
- impl: `0x423c8b7d2eb692d1a234d697e529ca670c7105f1`
- domain: Mint_Burn / **target function: `mint`**

### Definitions of function `mint` (2 contracts)

**DeNFT** (contract, `contracts/NFT/DeNFT.sol`)  ← LEAF

```solidity
function mint( address _to, uint256 _tokenId, string memory _tokenUri ) external override onlyMinter 
```

modifier: `['onlyMinter']`

body:
```solidity
{ _tokenURIs[_tokenId] = _tokenUri; _safeMint(_to, _tokenId); }
```

**modifier `onlyMinter`:**
```solidity
{ if (!hasMinterAccess(msg.sender)) revert AdminBadRole(); _; }
```

→ `hasMinterAccess()`:
```solidity
{ for (uint256 i = 0; i < minters.length; ++i) { if (minters[i] == sender) { return true; } } return false; }
```

**IDeNFT** (interface, `contracts/NFT/interfaces/IDeNFT.sol`)

```solidity
function mint( address _to, uint256 _tokenId, string memory _tokenUri ) external;
```

(declaration only)


---

## F068

- proxy: `0x7154c18c6f37e8be33244a818034c326b5417c93`
- impl: `0xe31ecf67c4a2c27102a73c4c9e293766f865ad4e`
- domain: Mint_Burn / **target function: `transferFromOrMint`**

### Definitions of function `transferFromOrMint` (2 contracts)

**ERC721Mint** (contract, `@orderinbox/tokens/contracts/erc-721/ERC721Mint.sol`)

```solidity
function transferFromOrMint( LibERC721Mint.Mint721Data memory data, address from, address to ) override external 
```

modifier: `[]`

body:
```solidity
{ if (_exists(data.tokenId)) { safeTransferFrom(from, to, data.tokenId); } else { _mintAndTransfer(data, to); } }
```

**IERC721Mint** (interface, `@orderinbox/mint/contracts/erc-721/IERC721Mint.sol`)

```solidity
function transferFromOrMint( LibERC721Mint.Mint721Data memory data, address from, address to ) external;
```

(declaration only)


---

## F069

- proxy: `0x044e874f23f9a7e5dad696554a116c4bb62fecb7`
- impl: `0x6cf0f8a64ed69ed35761d7c4de091517bb2ed160`
- domain: Mint_Burn / **target function: `mint`**

### Definitions of function `mint` (1 contracts)

**GMIToken** (contract, `contracts/gmi-token/GMIToken.sol`)  ← LEAF

```solidity
function mint( address _account, uint256 _amount ) external onlyMintersOrOwner whenNotPaused nonReentrant returns (bool) 
```

modifier: `['onlyMintersOrOwner']`

body:
```solidity
{ require(totalSupply() + _amount <= maxSupply, "GMIToken: Cannot mint more tokens"); _mint(_account, _amount); return true; }
```

**modifier `onlyMintersOrOwner`:**
```solidity
{ require(minters[msg.sender] || msg.sender == owner(), "GMIToken: Only minter or owner is allowed"); _; }
```

→ `owner()`:
```solidity
{ return _owner; }
```

Body checks:
```solidity
require(totalSupply() + _amount <= maxSupply, "GMIToken: Cannot mint more tokens");
```


---

## F070

- proxy: `0x7492e30d60d96c58ed0f0dc2fe536098c620c4c0`
- impl: `0x7c74dfe39976dc395529c14e54a597809980e01c`
- domain: Mint_Burn / **target function: `adminMintAirdrop`**

### Definitions of function `adminMintAirdrop` (2 contracts)

**ERC721Drop** (contract, `src/ERC721Drop.sol`)  ← LEAF

```solidity
function adminMintAirdrop(address[] calldata recipients) external override onlyRoleOrAdmin(MINTER_ROLE) canMintTokens(recipients.length) returns (uint256) 
```

modifier: `['onlyRoleOrAdmin']`

body:
```solidity
{ uint256 atId = _currentIndex; uint256 startAt = atId; unchecked { for ( uint256 endAt = atId + recipients.length; atId < endAt; atId++ ) { _mintNFTs(recipients[atId - startAt], 1); } } return _lastMintedTokenId(); }
```

**modifier `onlyRoleOrAdmin`:**
```solidity
{ if ( !hasRole(DEFAULT_ADMIN_ROLE, _msgSender()) && !hasRole(role, _msgSender()) ) { revert Access_MissingRoleOrAdmin(role); } _; }
```

→ `hasRole()`:
```solidity
{ return _roles[role].members[account]; }
```

**IERC721Drop** (interface, `src/interfaces/IERC721Drop.sol`)

```solidity
function adminMintAirdrop(address[] memory to) external returns (uint256);
```

(declaration only)


---
