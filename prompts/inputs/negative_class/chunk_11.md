# PBS False-Negative Audit - Chunk 11 / 20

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


## F051

- proxy: `0x6e8c260cb878489c8066dd75536e5e9b5ca4c288`
- impl: `0xca6f24a651bc4ab545661a41a81ef387086a34c2`
- domain: Mint_Burn / **target function: `mintMembership`**

### Definitions of function `mintMembership` (1 contracts)

**BAGMembership** (contract, `contracts/BAGMembership.sol`)  ← LEAF

```solidity
function mintMembership(address to) external payable returns (uint256) 
```

modifier: `[]`

body:
```solidity
{ require(mintPrice <= msg.value, "Not enough funds sent"); _tokenIds.increment(); uint256 newItemId = _tokenIds.current(); _mint(to, newItemId, 1, ""); expirationTimestamps[newItemId] = block.timestamp + expirationTimeframe; emit MemberJoined(to, newItemId); return newItemId; }
```

Body checks:
```solidity
require(mintPrice <= msg.value, "Not enough funds sent");
```


---

## F052

- proxy: `0xeb99c8c87c5e0c2dcb01e2a1e35aa01f5889f677`
- impl: `0x7c82666ce6c2dcfd8458148c98c8b156d6bc0d80`
- domain: Mint_Burn / **target function: `setBurnAmount`**

### Definitions of function `setBurnAmount` (2 contracts)

**L1OpEURCBridgeAdapter** (contract, `src/contracts/L1OpEURCBridgeAdapter.sol`)  ← LEAF

```solidity
function setBurnAmount(uint256 _amount) external onlyLinkedAdapter 
```

modifier: `['onlyLinkedAdapter']`

body:
```solidity
{ if (messengerStatus != Status.Upgrading) revert IOpEURCBridgeAdapter_NotUpgrading(); burnAmount = _amount; messengerStatus = Status.Deprecated; emit BurnAmountSet(_amount); }
```

**modifier `onlyLinkedAdapter`:**
```solidity
{ if (msg.sender != MESSENGER || ICrossDomainMessenger(MESSENGER).xDomainMessageSender() != LINKED_ADAPTER) { revert IOpEURCBridgeAdapter_InvalidSender(); } _; }
```

Body checks:
```solidity
revert IOpEURCBridgeAdapter_NotUpgrading();
```

**IL1OpEURCBridgeAdapter** (interface, `src/interfaces/IL1OpEURCBridgeAdapter.sol`)

```solidity
function setBurnAmount(uint256 _amount) external;
```

(declaration only)


---

## F053

- proxy: `0xd0a12bc603da38c3f777a7ef8a6a070b59fb7b65`
- impl: `0x7afa57a10293afcbc20ca2272b5c7945b2e4f4a8`
- domain: Mint_Burn / **target function: `mint`**

### Definitions of function `mint` (4 contracts)

**ICompoundV2** (interface, `contracts/DepositWithdrawInterface.sol`)  ← LEAF

```solidity
function mint(uint mintAmount) external returns (uint);
```

(declaration only)

**DepErc20Interface** (contract, `contracts/DepTokenInterfaces.sol`)  ← LEAF

```solidity
function mint(uint mintAmount) virtual external returns (uint);
```

(declaration only)

**LevErc20** (contract, `contracts/LevErc20.sol`)  ← LEAF

```solidity
function mint(uint mintAmount) override external returns (uint) 
```

modifier: `[]`

body:
```solidity
{ require(mintAmount > 0, "cannot mint <= 0"); mintInternal(mintAmount); return NO_ERROR; }
```

Body checks:
```solidity
require(mintAmount > 0, "cannot mint <= 0");
```

**LevErc20Interface** (contract, `contracts/LevTokenInterfaces.sol`)

```solidity
function mint(uint mintAmount) virtual external returns (uint);
```

(declaration only)


---

## F054

- proxy: `0x65beec116a625e2f68b6c04313105fe10f510135`
- impl: `0xec077f77af3e23aed87bb57b397f6e807e22cc77`
- domain: Mint_Burn / **target function: `mintAllowlist`**

### Definitions of function `mintAllowlist` (1 contracts)

**ABDrop6** (contract, `contracts/drops/ABDrop6.sol`)  ← LEAF

```solidity
function mintAllowlist( address _to, uint256 _quantity, bytes32[] memory _proof ) external payable verifyEligibility(_quantity, msg.value) 
```

modifier: `[]`

body:
```solidity
{ Phase memory phase = phasesPerDrop[1]; // Check that the phase has started (revert otherwise) if (block.timestamp < phase.phaseStart) revert SaleNotStarted(); bool isWhitelisted = MerkleProof.verify( _proof, phase.merkle, keccak256(abi.encodePacked(_to)) ); if (!isWhitelisted) { revert NotEligible(); } // Determine the maximum amount that can be minted by the user uint256 userPfpBalance = AB_PFP.balanceOf(_to); uint256 maxMint = phase.maxMint; if (userPfpBalance > 0) { maxMint = phase.maxMint 
```

Body checks:
```solidity
revert otherwise) if (block.timestamp < phase.phaseStart) revert SaleNotStarted();
revert NotEligible();
revert MaxMintPerAddress();
```


---

## F055

- proxy: `0x3b3ee1931dc30c1957379fac9aba94d1c48a5405`
- impl: `0xe7c29cba93ef8017c7824dd0f25923c38d08065c`
- domain: Mint_Burn / **target function: `mintWithCreatorPaymentAddress`**

### Definitions of function `mintWithCreatorPaymentAddress` (1 contracts)

**NFT721Mint** (contract, `contracts/mixins/NFT721Mint.sol`)

```solidity
function mintWithCreatorPaymentAddress(string memory tokenIPFSPath, address payable tokenCreatorPaymentAddress) public returns (uint256 tokenId) 
```

modifier: `[]`

body:
```solidity
{ require(tokenCreatorPaymentAddress != address(0), "NFT721Mint: tokenCreatorPaymentAddress is required"); tokenId = mint(tokenIPFSPath); _setTokenCreatorPaymentAddress(tokenId, tokenCreatorPaymentAddress); }
```

Body checks:
```solidity
require(tokenCreatorPaymentAddress != address(0), "NFT721Mint: tokenCreatorPaymentAddress is required");
```


---
