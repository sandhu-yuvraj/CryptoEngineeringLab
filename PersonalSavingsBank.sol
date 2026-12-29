// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/**
 * @title PersonalSavingsBank
 * @notice Task 2 (Part A) - Kharagpur Blockchain Society Core Team Selection
 * @dev Allows anyone to deposit ETH, check the contract balance, and allows
 *      only the contract deployer (owner) to withdraw ETH with balance checks.
 */
contract PersonalSavingsBank {
    address public owner;

    event Deposited(address indexed sender, uint256 amount);
    event Withdrawn(address indexed owner, uint256 amount);

    modifier onlyOwner() {
        require(msg.sender == owner, "Only the contract owner can withdraw");
        _;
    }

    constructor() {
        owner = msg.sender;
    }

    /**
     * @notice Deposit ETH into the savings bank.
     */
    function deposit() external payable {
        require(msg.value > 0, "Deposit amount must be greater than 0");
        emit Deposited(msg.sender, msg.value);
    }

    /**
     * @notice Return the current ETH balance of the contract (in wei).
     */
    function getBalance() external view returns (uint256) {
        return address(this).balance;
    }

    /**
     * @notice Withdraw a specified amount of ETH (in wei). Restricted to owner.
     * @param amount The amount of wei to withdraw.
     */
    function withdraw(uint256 amount) external onlyOwner {
        require(amount > 0, "Withdrawal amount must be greater than 0");
        require(amount <= address(this).balance, "Insufficient contract balance");

        (bool success, ) = payable(owner).call{value: amount}("");
        require(success, "ETH transfer failed");

        emit Withdrawn(owner, amount);
    }

    /**
     * @notice Allow direct ETH transfers to the contract address.
     */
    receive() external payable {
        emit Deposited(msg.sender, msg.value);
    }
}