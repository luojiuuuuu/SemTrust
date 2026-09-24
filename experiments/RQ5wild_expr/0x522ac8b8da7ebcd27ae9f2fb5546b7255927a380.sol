// SPDX-License-Identifier: MIT
pragma solidity ^0.8.7;

abstract contract GenArt721  {
  function purchaseTo(address _to, uint256 _projectId) public virtual payable returns (uint256 _tokenId);
  function projectTokenInfo(uint256 _projectId) public virtual view returns (address artistAddress, uint256 pricePerTokenInWei, uint256 invocations, uint256 maxInvocations, bool active, address additionalPayee, uint256 additionalPayeePercentage);
  function tokensOfOwner(address owner) external virtual view returns (uint256[] memory);
}

interface IDelegationRegistry {
    
  /// @notice Delegation type
  enum DelegationType {
		       NONE,
		       ALL,
		       CONTRACT,
		       TOKEN
  }

  /// @notice Info about a single delegation, used for onchain enumeration
  struct DelegationInfo {
    DelegationType type_;
    address vault;
    address delegate;
    address contract_;
    uint256 tokenId;
  }
  function getDelegationsByDelegate(address delegate) external view returns (DelegationInfo[] memory);
}

contract Relic {
  uint256 public num = 0; 
  uint256 public cost = 1; // 1 wei to inscribe address
  bool public is_sealed = false;
  address public admin_address;
  address public admin_address2;
  string public message;
  bytes32 public squiggle_mint_tx;
  bytes32 public snapshot_hash;

  bool public paused;

  uint256 last_catchup = 0;
  
  address constant delegatecash_address = 0x00000000000076A84feF008CDAbe6409d2FE638B;
  address constant snowfro_address = 0xf3860788D1597cecF938424bAABe976FaC87dC26; 
  address constant lacma_address = 0x2360A52d6F0eA089307b405d4be40D523D578594; //TODO, confirm this is the LACMA wallet

  GenArt721 public squiggle;
  IDelegationRegistry public delegatecash;  
  
  mapping (address => bool) public has_inscribed;
  mapping (uint256 => address) public inscriptions;
  mapping (address => uint256) public num_squiggles; //number of squiggles owned at time of inscribing

  event eInscribe(address a);
    
  modifier requireAdmin() {
    require(msg.sender==admin_address ||
	    msg.sender==admin_address2, "Requires admin privileges");
    _;
  }

  modifier notSealed() {
    require(is_sealed == false, "Contract has been sealed");
    _;
  }

  constructor() {
    admin_address = snowfro_address;
    admin_address2 = msg.sender; //TODO change this to snowfro.eth
    address _squiggle_contract_address = 0x059EDD72Cd353dF5106D2B9cC5ab83a52287aC3a;
    squiggle = GenArt721(_squiggle_contract_address);
    delegatecash = IDelegationRegistry(delegatecash_address);
    paused = true;    
  }

  receive() external payable  {
    inscribeAddress();
  }

  function seal() public requireAdmin notSealed {
    is_sealed = true;
  }

  function setPaused(bool p) public requireAdmin notSealed {
    paused = p;
  }
  
  //mint the last squiggle
  function mint10000th() public requireAdmin notSealed {
    require(msg.sender == snowfro_address,"Must be initiated by Snowfro");
    uint256 invocations;    
    (,,invocations,,,,) = squiggle.projectTokenInfo(0);
    require(invocations == 9999, "Invocations must be 9999");
    squiggle.purchaseTo(lacma_address,0);
  }
  
  //set administrator, revoking previous
  function setAdmin(address a) public requireAdmin notSealed {
    admin_address = a;
  }

  // set 2nd administrator, revoking previous
  function setAdmin2(address a) public requireAdmin notSealed {
    admin_address2 = a;
  }
  
  //set the transaction hash of the final squiggle mint
  function setMintTX(bytes32 t) public requireAdmin notSealed {
    squiggle_mint_tx = t;
  }

  //keccak-256 hash of the squiggle owner data at time of snapshot
  // In following format, using UTF-8
    
  // 0 0x059EDD72Cd353dF5106D2B9cC5ab83a52287aC3a
  // 1 0x059EDD72Cd353dF5106D2B9cC5ab83a52287aC3a
  // 2 0x059EDD72Cd353dF5106D2B9cC5ab83a52287aC3a
  // 3 0x059EDD72Cd353dF5106D2B9cC5ab83a52287aC3a
  // ...
  // 9996 0x059EDD72Cd353dF5106D2B9cC5ab83a52287aC3a
  // 9997 0x059EDD72Cd353dF5106D2B9cC5ab83a52287aC3a
  
  function setSnapshotHash(bytes32 t) public requireAdmin notSealed {    
    snapshot_hash = t;
  }
    
  // snowfro can add a message
  function addMessage(string memory s) public requireAdmin notSealed {
    require(msg.sender == snowfro_address,"Must be initiated by Snowfro");
    message = s;
  }

  // set squiggle counts
  function setCounts(address[] memory a, uint256[] memory c) public requireAdmin notSealed {
    for (uint i=0;i<a.length;i++) {
      num_squiggles[a[i]] = c[i];
    }
  }
  
  // iterate through all delegate.cash registered vaults for this address and pick the one
  // with the most squiggles.
  
  function vault_with_most_squiggles(address a) public view returns (address mAddress) {
    mAddress = a;
    uint256 mCount = num_squiggles[mAddress];

    IDelegationRegistry.DelegationInfo[] memory dList;
    dList = delegatecash.getDelegationsByDelegate(a);
    
    for (uint256 i=0;i<dList.length;i++) {
      address b = dList[i].vault;
      uint256 n = num_squiggles[b];
      
      if (num_squiggles[b] > mCount) {
	mCount = n;
	mAddress = b;
      }
    }
  }

  function inscribeAddress() public payable notSealed {
    require(msg.value >= cost,"Must send minimum cost (will be refunded)");
    require(!paused, "Contract is paused");
    
    // between msg.sender and all delegated vault addresses, choose
    // the address with the most squiggles

    address a = vault_with_most_squiggles(msg.sender);

    require(has_inscribed[a]==false, "Already inscribed");
    has_inscribed[a] = true;
    inscriptions[num] = a;
    num++;
    emit eInscribe(a);
  
    //refund any amount sent
    if (msg.value > 0) {
      payable(msg.sender).transfer(msg.value);
    }
  }
  
}