// SPDX-License-Identifier: AGPL-3.0
pragma solidity =0.8.18 >=0.8.18;

// lib/tokenized-strategy-periphery/src/ReportTrigger/CustomStrategyTriggerBase.sol

/**
 *   @title Custom Strategy Trigger Base.
 *   @author Yearn.finance
 */
abstract contract CustomStrategyTriggerBase {
    /**
     * @notice Returns if a strategy should report any accrued profits/losses.
     * @dev This can be used to implement a custom trigger if the default
     * flow is not desired by a strategies management.
     *
     * Should complete any needed checks and then return `true` if the strategy
     * should report and `false` if not.
     *
     * @param _strategy The address of the strategy to check.
     * @return . Bool representing if the strategy is ready to report.
     * @return . Bytes with either the calldata or reason why False.
     */
    function reportTrigger(
        address _strategy
    ) external view virtual returns (bool, bytes memory);
}

// src/periphery/Trigger.sol

interface IStrategy {
    function lastReport() external view returns (uint256);
    function report() external returns (uint256, uint256);
}

interface CommonTrigger {
    function isCurrentBaseFeeAcceptable() external view returns (bool);
}

contract FixedTrigger is CustomStrategyTriggerBase {

    uint256 public timeToTrigger = 7 days;

    address public immutable sms;

    CommonTrigger internal constant commonTrigger = CommonTrigger(0xD98C652f02E7B987e0C258a43BCa9999DF5078cF);

    constructor(address _sms) {
        sms = _sms;
    }

    function reportTrigger(
        address _strategy
    ) external view override returns (bool, bytes memory) {
        if (commonTrigger.isCurrentBaseFeeAcceptable()) {
            return (
                // Return true is the full profit unlock time has passed since the last report.
                block.timestamp - IStrategy(_strategy).lastReport() >
                    timeToTrigger,
                // Return the report function sig as the calldata.
                abi.encodeWithSelector(IStrategy.report.selector)
            );
        } else {
            return (false, bytes("Base Fee"));
        }
    }

    function setTimeToTrigger(uint256 _timeToTrigger) external {
        require(msg.sender == sms);
        require(_timeToTrigger != 0);
        timeToTrigger = _timeToTrigger;
    }
}