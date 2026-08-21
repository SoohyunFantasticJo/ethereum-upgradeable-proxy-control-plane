# PBS False-Negative Audit - Chunk 09 / 20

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


## F041

- proxy: `0xd0bbc3a811e3a3502a07b130346dcc4cc9355c95`
- impl: `0xb9e65b8319233351acc93a1bd0bc0b4220fb6bc4`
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

## F042

- proxy: `0x68592c5c98c4f4a8a4bc6da2121e65da3d1c0917`
- impl: `0x4b2bb29d769b0d2150ea65c6286ee421b338c28e`
- domain: Mint_Burn / **target function: `burn`**

### Definitions of function `burn` (1 contracts)

**FiatTokenV1** (contract, `src/v1/FiatTokenV1.sol`)

```solidity
function burn( uint256 _amount ) external whenNotPaused onlyMinters notBlacklisted(msg.sender) 
```

modifier: `['onlyMinters']`

body:
```solidity
{ uint256 balance = balances[msg.sender]; require(_amount > 0, "FiatToken: burn amount not greater than 0"); require(balance >= _amount, "FiatToken: burn amount exceeds balance"); totalSupply_ = totalSupply_ - _amount; balances[msg.sender] = balance - _amount; emit Burn(msg.sender, _amount); emit Transfer(msg.sender, address(0), _amount); }
```

**modifier `onlyMinters`:**
```solidity
{ require(minters[msg.sender], "FiatToken: caller is not a minter"); _; }
```

Body checks:
```solidity
require(_amount > 0, "FiatToken: burn amount not greater than 0");
require(balance >= _amount, "FiatToken: burn amount exceeds balance");
```


---

## F043

- proxy: `0x20577896ea6113ed8c94b2f08f3893bdc08eba22`
- impl: `0xc49ded6895748db92ee108640b09ce6b42685786`
- domain: Mint_Burn / **target function: `whitelistMint`**

### Definitions of function `whitelistMint` (1 contracts)

**MerkleWhitelistMintBase** (contract, `contracts/02_Worlds.sol`)

```solidity
function whitelistMint(uint256 quantity, bytes32[] calldata merkleProof_) external 
```

modifier: `[]`

body:
```solidity
{ _requireClaimsOpen(); bytes32 merkleRootCache = _merkleRoot; if(merkleRootCache == bytes32(0)) { revert MerkleWhitelistMint__MerkleRootHasNotBeenInitialized(); } if(whitelistClaimed[_msgSender()]) { revert MerkleWhitelistMint__AddressHasAlreadyClaimed(); } uint256 supplyAfterMint = mintedSupply() + quantity; if(quantity > _remainingMerkleMints) { revert MerkleWhitelistMint__CannotClaimMoreThanMaximumAmountOfMerkleMints(); } _requireLessThanMaxSupply(supplyAfterMint); // if(!MerkleProof.verify(
```

Body checks:
```solidity
revert MerkleWhitelistMint__MerkleRootHasNotBeenInitialized();
revert MerkleWhitelistMint__AddressHasAlreadyClaimed();
revert MerkleWhitelistMint__CannotClaimMoreThanMaximumAmountOfMerkleMints();
revert MerkleWhitelistMint__InvalidProof();
```


---

## F044

- proxy: `0x58e8dcc13be9780fc42e8723d8ead4cf46943df2`
- impl: `0x84b0c75c1f6211450fec7289c32d717adadd702a`
- domain: Mint_Burn / **target function: `burn`**

### Definitions of function `burn` (2 contracts)

**ERC20Burnable** (contract, `@openzeppelin/contracts/token/ERC20/ERC20Burnable.sol`)

```solidity
function burn(uint256 amount) public virtual 
```

modifier: `[]`

body:
```solidity
{ _burn(_msgSender(), amount); }
```

**RelayerRegistry** (contract, `contracts/RelayerRegistry.sol`)  ← LEAF

```solidity
function burn(address sender, address relayer, ITornadoInstance pool) external onlyTornadoRouter 
```

modifier: `['onlyTornadoRouter']`

body:
```solidity
{ address masterAddress = workers[sender]; if (masterAddress == address(0)) { require(workers[relayer] == address(0), "Only custom relayer"); return; } require(masterAddress == relayer, "only relayer"); uint256 toBurn = feeManager.instanceFeeWithUpdate(pool); relayers[relayer].balance = relayers[relayer].balance.sub(toBurn); staking.addBurnRewards(toBurn); emit StakeBurned(relayer, toBurn); }
```

**modifier `onlyTornadoRouter`:**
```solidity
{ require(msg.sender == tornadoRouter, "only proxy"); _; }
```

Body checks:
```solidity
require(workers[relayer] == address(0), "Only custom relayer");
require(masterAddress == relayer, "only relayer");
```


---

## F045

- proxy: `0x16631e53c20fd2670027c6d53efe2642929b285c`
- impl: `0xaec4a55077cd69e93c27567e40da6755983bb34c`
- domain: Ownership_Role / **target function: `setAdminOperator`**

### Definitions of function `setAdminOperator` (1 contracts)

**ERC777WithAdminOperatorUpgreadable** (contract, `<single-file>`)

```solidity
function setAdminOperator(address adminOperator_) public 
```

modifier: `[]`

body:
```solidity
{ require(_msgSender() == adminOperator, "Only the actual admin operator can change the address"); emit AdminOperatorChange(adminOperator, adminOperator_); adminOperator = adminOperator_; }
```

Body checks:
```solidity
require(_msgSender() == adminOperator, "Only the actual admin operator can change the address");
```


---
