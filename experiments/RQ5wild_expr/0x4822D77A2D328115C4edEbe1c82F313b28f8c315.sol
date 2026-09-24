{{
  "language": "Solidity",
  "sources": {
    "src/v0.8/ConfirmedOwner.sol": {
      "content": "// SPDX-License-Identifier: MIT\npragma solidity ^0.8.0;\n\nimport \"./ConfirmedOwnerWithProposal.sol\";\n\n/**\n * @title The ConfirmedOwner contract\n * @notice A contract with helpers for basic contract ownership.\n */\ncontract ConfirmedOwner is ConfirmedOwnerWithProposal {\n  constructor(address newOwner) ConfirmedOwnerWithProposal(newOwner, address(0)) {}\n}\n"
    },
    "src/v0.8/ConfirmedOwnerWithProposal.sol": {
      "content": "// SPDX-License-Identifier: MIT\npragma solidity ^0.8.0;\n\nimport \"./interfaces/OwnableInterface.sol\";\n\n/**\n * @title The ConfirmedOwner contract\n * @notice A contract with helpers for basic contract ownership.\n */\ncontract ConfirmedOwnerWithProposal is OwnableInterface {\n  address private s_owner;\n  address private s_pendingOwner;\n\n  event OwnershipTransferRequested(address indexed from, address indexed to);\n  event OwnershipTransferred(address indexed from, address indexed to);\n\n  constructor(address newOwner, address pendingOwner) {\n    require(newOwner != address(0), \"Cannot set owner to zero\");\n\n    s_owner = newOwner;\n    if (pendingOwner != address(0)) {\n      _transferOwnership(pendingOwner);\n    }\n  }\n\n  /**\n   * @notice Allows an owner to begin transferring ownership to a new address,\n   * pending.\n   */\n  function transferOwnership(address to) public override onlyOwner {\n    _transferOwnership(to);\n  }\n\n  /**\n   * @notice Allows an ownership transfer to be completed by the recipient.\n   */\n  function acceptOwnership() external override {\n    require(msg.sender == s_pendingOwner, \"Must be proposed owner\");\n\n    address oldOwner = s_owner;\n    s_owner = msg.sender;\n    s_pendingOwner = address(0);\n\n    emit OwnershipTransferred(oldOwner, msg.sender);\n  }\n\n  /**\n   * @notice Get the current owner\n   */\n  function owner() public view override returns (address) {\n    return s_owner;\n  }\n\n  /**\n   * @notice validate, transfer ownership, and emit relevant events\n   */\n  function _transferOwnership(address to) private {\n    require(to != msg.sender, \"Cannot transfer to self\");\n\n    s_pendingOwner = to;\n\n    emit OwnershipTransferRequested(s_owner, to);\n  }\n\n  /**\n   * @notice validate access\n   */\n  function _validateOwnership() internal view {\n    require(msg.sender == s_owner, \"Only callable by owner\");\n  }\n\n  /**\n   * @notice Reverts if called by anyone other than the contract owner.\n   */\n  modifier onlyOwner() {\n    _validateOwnership();\n    _;\n  }\n}\n"
    },
    "src/v0.8/HeartbeatRequester.sol": {
      "content": "// SPDX-License-Identifier: MIT\npragma solidity 0.8.6;\n\nimport \"./interfaces/TypeAndVersionInterface.sol\";\nimport \"./ConfirmedOwner.sol\";\n\n// defines some interfaces for type safety and reduces encoding/decoding\n// does not use the full interfaces intentionally because the requester only uses a fraction of them\ninterface IAggregatorProxy {\n  function aggregator() external view returns (address);\n}\n\ninterface IOffchainAggregator {\n  function requestNewRound() external returns (uint80);\n}\n\n/**\n * @notice The heartbeat requester will maintain a mapping from allowed callers to corresponding proxies. When requested\n *         by eligible caller, it will call a proxy for an aggregator address and request a new round. The aggregator\n *         is gated by permissions and this requester address needs to be whitelisted.\n */\ncontract HeartbeatRequester is TypeAndVersionInterface, ConfirmedOwner {\n  event HeartbeatPermitted(address indexed permittedCaller, address newProxy, address oldProxy);\n  event HeartbeatRemoved(address indexed permittedCaller, address removedProxy);\n\n  error HeartbeatNotPermitted();\n\n  mapping(address => IAggregatorProxy) internal s_heartbeatList;\n\n  /**\n   * @notice versions:\n   * - HeartbeatRequester 1.0.0: The requester fetches the latest aggregator address from proxy, and request a new round\n   *                             using the aggregator address.\n   */\n  string public constant override typeAndVersion = \"HeartbeatRequester 1.0.0\";\n\n  constructor() ConfirmedOwner(msg.sender) {}\n\n  /**\n   * @notice adds a permitted caller and proxy combination.\n   * @param permittedCaller the permitted caller\n   * @param proxy the proxy corresponding to this caller\n   */\n  function permitHeartbeat(address permittedCaller, IAggregatorProxy proxy) external onlyOwner {\n    address oldProxy = address(s_heartbeatList[permittedCaller]);\n    s_heartbeatList[permittedCaller] = proxy;\n    emit HeartbeatPermitted(permittedCaller, address(proxy), oldProxy);\n  }\n\n  /**\n   * @notice removes a permitted caller and proxy combination.\n   * @param permittedCaller the permitted caller\n   */\n  function removeHeartbeat(address permittedCaller) external onlyOwner {\n    address removedProxy = address(s_heartbeatList[permittedCaller]);\n    delete s_heartbeatList[permittedCaller];\n    emit HeartbeatRemoved(permittedCaller, removedProxy);\n  }\n\n  /**\n   * @notice fetches aggregator address from proxy and requests a new round.\n   * @param proxy the proxy address\n   */\n  function getAggregatorAndRequestHeartbeat(address proxy) external {\n    IAggregatorProxy proxyInterface = s_heartbeatList[msg.sender];\n    if (address(proxyInterface) != proxy) revert HeartbeatNotPermitted();\n\n    IOffchainAggregator aggregator = IOffchainAggregator(proxyInterface.aggregator());\n    aggregator.requestNewRound();\n  }\n}\n"
    },
    "src/v0.8/interfaces/OwnableInterface.sol": {
      "content": "// SPDX-License-Identifier: MIT\npragma solidity ^0.8.0;\n\ninterface OwnableInterface {\n  function owner() external returns (address);\n\n  function transferOwnership(address recipient) external;\n\n  function acceptOwnership() external;\n}\n"
    },
    "src/v0.8/interfaces/TypeAndVersionInterface.sol": {
      "content": "// SPDX-License-Identifier: MIT\npragma solidity ^0.8.0;\n\nabstract contract TypeAndVersionInterface {\n  function typeAndVersion() external pure virtual returns (string memory);\n}\n"
    }
  },
  "settings": {
    "optimizer": {
      "enabled": true,
      "runs": 1000000
    },
    "metadata": {
      "bytecodeHash": "none"
    },
    "outputSelection": {
      "*": {
        "*": [
          "evm.bytecode",
          "evm.deployedBytecode",
          "devdoc",
          "userdoc",
          "metadata",
          "abi"
        ]
      }
    }
  }
}}