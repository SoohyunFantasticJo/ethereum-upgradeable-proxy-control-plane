# PBS False-Negative Audit - Chunk 07 / 20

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


## F031

- proxy: `0xef2a435e5ee44b2041100ef8cbc8ae035166606c`
- impl: `0x4a5d61aba7d845bc71d4e2f2dd7c35d9c5fb55b8`
- domain: Treasury / **target function: `withdraw`**

### Definitions of function `withdraw` (2 contracts)

**AlignedLayerServiceManager** (contract, `src/core/AlignedLayerServiceManager.sol`)  ← LEAF

```solidity
function withdraw(uint256 amount) external onlyWhenNotPaused(3) 
```

modifier: `['onlyWhenNotPaused']`

body:
```solidity
{ if (batchersBalances[msg.sender] < amount) { revert InsufficientFunds( msg.sender, amount, batchersBalances[msg.sender] ); } batchersBalances[msg.sender] -= amount; emit BatcherBalanceUpdated(msg.sender, batchersBalances[msg.sender]); payable(msg.sender).transfer(amount); }
```

**modifier `onlyWhenNotPaused`:**
```solidity
{ require(!paused(index), "Pausable: index is paused"); _; }
```

→ `paused()`:
```solidity
{ return _paused; }
```

**IStrategy** (interface, `lib/eigenlayer-middleware/lib/eigenlayer-contracts/src/contracts/interfaces/IStrategy.sol`)  ← LEAF

```solidity
function withdraw(address recipient, IERC20 token, uint256 amountShares) external;
```

(declaration only)


---

## F032

- proxy: `0x4298449e248acdcb9da49bd452624b596ed56097`
- impl: `0xf04c3d441f3bb880adc5a73cb4c1b4a4048cbfa1`
- domain: Mint_Burn / **target function: `presaleMintStep`**

### Definitions of function `presaleMintStep` (1 contracts)

**Grumpies** (contract, `contracts/Grumpies.sol`)  ← LEAF

```solidity
function presaleMintStep( bytes32[] calldata proof, uint256 tokenId, bytes calldata signature ) external payable 
```

modifier: `[]`

body:
```solidity
{ require( totalCommit + TEAM_RESERVES + 1 <= MAX_SUPPLY, "supply not enough" ); require(msg.value >= price, "G: Price incorrect"); bool eligible = true; if (saleState == SaleState.Presale) { require(commit[_msgSender()] == 0, "already commit"); require(minted[_msgSender()] == 0, "G: Max minted WL"); eligible = _isWhitelisted(proof, _msgSender()); } else { revert SaleNotActive(); } if (eligible) { totalCommit++; minted[_msgSender()]++; totalSupply_++; _useAllowance(_msgSender(), tokenId, signatu
```

Body checks:
```solidity
require( totalCommit + TEAM_RESERVES + 1 <= MAX_SUPPLY, "supply not enough" );
require(msg.value >= price, "G: Price incorrect");
require(commit[_msgSender()] == 0, "already commit");
require(minted[_msgSender()] == 0, "G: Max minted WL");
```


---

## F033

- proxy: `0x6828b40960a7ef5ac8efc0e9a139ceeb91dc9ebf`
- impl: `0x6bdb94790bc8c1eef0b18db29966e624cf372615`
- domain: Mint_Burn / **target function: `mint`**

### Definitions of function `mint` (1 contracts)

**Raccoons** (contract, `contracts/Raccoons.sol`)  ← LEAF

```solidity
function mint(uint256 count, uint256 quota, bytes32[] calldata proof) external payable onlyRemaining(count + limit) withPayment(count * price, payable(owner())) onlyWhitelisted(keccak256(abi.encodePacked(_msgSender(), quota)), proof) 
```

modifier: `['onlyRemaining', 'onlyWhitelisted']`

body:
```solidity
{ if (quota > 0) { uint256 amount = minted[getWhitelist()][_msgSender()] += count; require(amount <= quota, 'Whitelist quota reached'); } for (uint256 i = 0; i < count; ++i) { _mint(_msgSender()); } }
```

**modifier `onlyRemaining`:**
```solidity
{ require (remaining() >= count, 'Not enough tokens remaining'); _; }
```

→ `remaining()`:
```solidity
{ return _manifest.remaining(); }
```

**modifier `onlyWhitelisted`:**
```solidity
{ require(_whitelistRoot == bytes32(0) || MerkleProof.verify(proof, _whitelistRoot, leaf), "proof is not valid"); _; }
```

→ `verify()`:
```solidity
{ bytes32 computedHash = leaf; for (uint256 i = 0; i < proof.length; i++) { bytes32 proofElement = proof[i]; if (computedHash <= proofElement) { // Hash(current computed hash + current element of the 
```

Body checks:
```solidity
require(amount <= quota, 'Whitelist quota reached');
```


---

## F034

- proxy: `0x2f40a0dbd2160db9c582c608b710247fafe58c4c`
- impl: `0x0ce62a94dbc2335b227496b61e853880c5dbcd67`
- domain: Treasury / **target function: `withdraw`**

### Definitions of function `withdraw` (1 contracts)

**stakingManagerV1** (contract, `contracts/stakingManager.sol`)  ← LEAF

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

## F035

- proxy: `0x89a8fe072c1193a1c4cfbe4f3787f5681babf9ae`
- impl: `0x5ab4a3008e33d8b349ff7fd219f75c01d34ce0dc`
- domain: Mint_Burn / **target function: `preSaleMint`**

### Definitions of function `preSaleMint` (1 contracts)

**SamuRise** (contract, `contracts/Samurise.sol`)  ← LEAF

```solidity
function preSaleMint(bytes memory _signature, uint256 _nonce, bool _toStake) external payable callerIsUser validatePreSaleActive numberMintedUnderAllocation(numberPreSaleMinted[msg.sender], 1, MAX_PRESALE_MINT_PER_WALLET) correctAmountSent(1) 
```

modifier: `[]`

body:
```solidity
{ _samuriseMint(_signature, 1, _nonce, MintType.PRESALE_MINT, _toStake); numberPreSaleMinted[msg.sender] += 1; }
```


---
