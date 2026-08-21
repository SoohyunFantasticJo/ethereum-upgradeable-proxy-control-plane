# PBS False-Negative Audit - Chunk 13 / 20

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


## F061

- proxy: `0x2fb6256b066f4631580fbd25dde42f49dbae674c`
- impl: `0x0000cac5cd8e6c712ee5e2e128ade3587268a0a2`
- domain: Mint_Burn / **target function: `lazyMint`**

### Definitions of function `lazyMint` (2 contracts)

**ERC721Base** (contract, `contracts/test/token/erc721/recomet-erc721/ERC721Base.sol`)

```solidity
function lazyMint( MintERC721Lib.MintERC721Data memory mintERC721Data, SignatureLib.SignatureData memory signatureData ) external override 
```

modifier: `[]`

body:
```solidity
{ bytes32 mintERC721Hash = MintERC721Lib.hash(mintERC721Data); ( bool isSignatureValid, string memory signatureErrorMessage ) = _validateTx(mintERC721Data.minter, mintERC721Hash, signatureData); require(isSignatureValid, signatureErrorMessage); _revokeHash(mintERC721Hash); _lazyMint(mintERC721Data); if (mintERC721Data.data.length > 0) { ( string memory tokenStaticURI, bool tokenStaticURIFreezing, PartLib.PartData[] memory tokenCreators, bool tokenCreatorsFreezing, PartLib.PartData[] memory token
```

Body checks:
```solidity
require(isSignatureValid, signatureErrorMessage);
```

**IERC721LazyMint** (interface, `contracts/test/token/erc721/recomet-erc721/interfaces/IERC721LazyMint.sol`)

```solidity
function lazyMint( MintERC721Lib.MintERC721Data memory mintERC721Data, SignatureLib.SignatureData memory signatureData ) external;
```

(declaration only)


---

## F062

- proxy: `0x7154c18c6f37e8be33244a818034c326b5417c93`
- impl: `0xe31ecf67c4a2c27102a73c4c9e293766f865ad4e`
- domain: Mint_Burn / **target function: `mintAndTransfer`**

### Definitions of function `mintAndTransfer` (1 contracts)

**ERC721Orderinbox** (contract, `@orderinbox/tokens/contracts/erc-721/ERC721Orderinbox.sol`)  ← LEAF

```solidity
function mintAndTransfer(Mint721AutoIdData memory data, address to) public virtual 
```

modifier: `[]`

body:
```solidity
{ if (isPrivate){ require(owner() == data.creators[0].account, "minter is not the owner"); } _mintAndTransfer(data, to); }
```

Body checks:
```solidity
require(owner() == data.creators[0].account, "minter is not the owner");
```


---

## F063

- proxy: `0x28b5a0e9c621a5badaa536219b3a228c8168cf5d`
- impl: `0x555e272506c06e7e559d57418563742afe363ec8`
- domain: Mint_Burn / **target function: `depositForBurn`**

### Definitions of function `depositForBurn` (1 contracts)

**TokenMessengerV2** (contract, `src/v2/TokenMessengerV2.sol`)  ← LEAF

```solidity
function depositForBurn( uint256 amount, uint32 destinationDomain, bytes32 mintRecipient, address burnToken, bytes32 destinationCaller, uint256 maxFee, uint32 minFinalityThreshold ) external notDenylistedCallers 
```

modifier: `[]`

body:
```solidity
{ bytes calldata _emptyHookData = msg.data[0:0]; _depositForBurn( amount, destinationDomain, mintRecipient, burnToken, destinationCaller, maxFee, minFinalityThreshold, _emptyHookData ); }
```


---

## F064

- proxy: `0xc5b07a55501014f36ec5d39d950a321439f6dd76`
- impl: `0x00463e35640fdec2b4ea7175bb882bb766b95c39`
- domain: Mint_Burn / **target function: `publicMint`**

### Definitions of function `publicMint` (1 contracts)

**MetaMoja** (contract, `contracts/MetaMoja.sol`)  ← LEAF

```solidity
function publicMint( address _to, uint256 _mintAmount ) external payable mintCompliance(_mintAmount) saleCompliance(_to, _mintAmount, isPublicActive) nonReentrant 
```

modifier: `[]`

body:
```solidity
{ _safeMint(_to, _mintAmount); emit PublicMint(totalMinted(), _to); }
```


---

## F065

- proxy: `0xf991405e647ec2ad874e6fdf645ddfa8ad9ad227`
- impl: `0x77a0e26028b5faa276be774f915cbf942dbba325`
- domain: Mint_Burn / **target function: `mintFor`**

### Definitions of function `mintFor` (1 contracts)

**GarageToken** (contract, `contracts/GarageToken.sol`)  ← LEAF

```solidity
function mintFor( address owner, uint256 size, uint16 category ) public onlyFactory 
```

modifier: `['onlyFactory']`

body:
```solidity
{ IGarageFactory f = IGarageFactory(factory); (, , uint256 dailyLimit, , uint256 currentDayTotal) = f.categoryData( category ); if (currentDayTotal == 0) { // This is a bug, so we must save the size // variable as an offset categoryOffset[category] = size; // We'll check the daily limit on the next line with the offset } require( currentDayTotal + categoryOffset[category] <= dailyLimit, "limit exceeded" ); for (uint256 i = 0; i < size; i++) { counter++; uint256 tokenId = counter; _mint(owner, to
```

**modifier `onlyFactory`:**
```solidity
{ require(msg.sender == factory, "Not authorized"); _; }
```

Body checks:
```solidity
require( currentDayTotal + categoryOffset[category] <= dailyLimit, "limit exceeded" );
```


---
