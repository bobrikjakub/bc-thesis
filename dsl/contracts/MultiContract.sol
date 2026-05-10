// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract SimpleERC20 {
    string public name;
    string public symbol;
    uint8 public immutable decimals = 18;

    uint256 public totalSupply;

    mapping(address => uint256) public balanceOf;
    mapping(address => mapping(address => uint256)) public allowance;

    event Transfer(address indexed from, address indexed to, uint256 value);
    event Approval(
        address indexed owner,
        address indexed spender,
        uint256 value
    );

    constructor(string memory n, string memory s) {
        name = n;
        symbol = s;
    }

    function _transfer(address from, address to, uint256 amount) internal {
        require(to != address(0), "to=0");
        uint256 bal = balanceOf[from];
        require(bal >= amount, "insufficient");
        unchecked {
            balanceOf[from] = bal - amount;
            balanceOf[to] += amount;
        }
        emit Transfer(from, to, amount);
    }

    function transfer(address to, uint256 amount) external returns (bool) {
        _transfer(msg.sender, to, amount);
        return true;
    }

    function approve(address spender, uint256 amount) external returns (bool) {
        allowance[msg.sender][spender] = amount;
        emit Approval(msg.sender, spender, amount);
        return true;
    }

    function transferFrom(
        address from,
        address to,
        uint256 amount
    ) external returns (bool) {
        uint256 allowed = allowance[from][msg.sender];
        require(allowed >= amount, "allowance");
        if (allowed != type(uint256).max) {
            allowance[from][msg.sender] = allowed - amount;
        }
        _transfer(from, to, amount);
        return true;
    }

    function mint(address to, uint256 amount) external {
        require(to != address(0), "to=0");
        totalSupply += amount;
        balanceOf[to] += amount;
        emit Transfer(address(0), to, amount);
    }

    function burn(address from, uint256 amount) external {
        uint256 bal = balanceOf[from];
        require(bal >= amount, "insufficient");
        unchecked {
            balanceOf[from] = bal - amount;
            totalSupply -= amount;
        }
        emit Transfer(from, address(0), amount);
    }
}

interface IERC20Like {
    function transfer(address to, uint256 amount) external returns (bool);
    function transferFrom(
        address from,
        address to,
        uint256 amount
    ) external returns (bool);
    function balanceOf(address who) external view returns (uint256);
}

contract Strategy {
    IERC20Like public immutable asset;
    address public immutable vault;

    event Invested(uint256 amount);
    event Returned(uint256 amount);

    modifier onlyVault() {
        require(msg.sender == vault, "only vault");
        _;
    }

    constructor(IERC20Like _asset, address _vault) {
        asset = _asset;
        vault = _vault;
    }

    function onInvest(uint256 amount) external onlyVault {
        emit Invested(amount);
    }

    function returnToVault(uint256 amount) external onlyVault {
        require(asset.transfer(vault, amount), "transfer failed");
        emit Returned(amount);
    }

    function totalHeld() external view returns (uint256) {
        return asset.balanceOf(address(this));
    }
}

contract Vault {
    IERC20Like public immutable asset;
    Strategy public strategy;
    address public owner;

    string public name;
    string public symbol;
    uint8 public immutable decimals = 18;

    uint256 public totalShares;
    mapping(address => uint256) public shareBalance;

    event Deposit(address indexed user, uint256 assetsIn, uint256 sharesOut);
    event Redeem(address indexed user, uint256 sharesIn, uint256 assetsOut);
    event StrategySet(address indexed strategy);
    event Invested(uint256 amount);
    event Divested(uint256 amount);

    modifier onlyOwner() {
        require(msg.sender == owner, "only owner");
        _;
    }

    constructor(
        IERC20Like _asset,
        string memory _name,
        string memory _symbol,
        address _owner
    ) {
        asset = _asset;
        name = _name;
        symbol = _symbol;
        owner = _owner;
    }

    function setStrategy(Strategy s) external onlyOwner {
        require(address(s) != address(0), "strategy=0");
        require(address(s.asset()) == address(asset), "wrong asset");
        require(s.vault() == address(this), "wrong vault");
        strategy = s;
        emit StrategySet(address(s));
    }

    function totalAssets() public view returns (uint256) {
        uint256 inVault = asset.balanceOf(address(this));
        uint256 inStrat = address(strategy) == address(0)
            ? 0
            : asset.balanceOf(address(strategy));
        return inVault + inStrat;
    }

    function deposit(uint256 assetsIn) external returns (uint256 sharesOut) {
        require(assetsIn > 0, "assetsIn=0");
        uint256 assetsBefore = totalAssets();

        require(
            asset.transferFrom(msg.sender, address(this), assetsIn),
            "transferFrom failed"
        );

        if (totalShares == 0) {
            sharesOut = assetsIn;
        } else {
            sharesOut = (assetsIn * totalShares) / assetsBefore;
        }

        require(sharesOut > 0, "sharesOut=0");

        totalShares += sharesOut;
        shareBalance[msg.sender] += sharesOut;

        emit Deposit(msg.sender, assetsIn, sharesOut);
    }

    function redeem(uint256 sharesIn) external returns (uint256 assetsOut) {
        require(sharesIn > 0, "sharesIn=0");
        uint256 userShares = shareBalance[msg.sender];
        require(userShares >= sharesIn, "not enough shares");

        uint256 assetsBefore = totalAssets();
        assetsOut = (sharesIn * assetsBefore) / totalShares;
        require(assetsOut > 0, "assetsOut=0");

        shareBalance[msg.sender] = userShares - sharesIn;
        totalShares -= sharesIn;

        uint256 inVault = asset.balanceOf(address(this));
        if (inVault < assetsOut) {
            require(address(strategy) != address(0), "no strategy");
            uint256 needed = assetsOut - inVault;
            strategy.returnToVault(needed);
        }

        require(asset.transfer(msg.sender, assetsOut), "transfer failed");
        emit Redeem(msg.sender, sharesIn, assetsOut);
    }

    function invest(uint256 amount) external onlyOwner {
        require(address(strategy) != address(0), "no strategy");
        require(amount > 0, "amount=0");
        require(asset.transfer(address(strategy), amount), "transfer failed");
        strategy.onInvest(amount);
        emit Invested(amount);
    }

    function divest(uint256 amount) external onlyOwner {
        require(address(strategy) != address(0), "no strategy");
        require(amount > 0, "amount=0");
        strategy.returnToVault(amount);
        emit Divested(amount);
    }
}

contract VaultFactory {
    event VaultCreated(address indexed asset, address vault, address strategy);

    function createVault(
        IERC20Like asset,
        string calldata name,
        string calldata symbol
    ) external returns (Vault vault, Strategy strategy) {
        vault = new Vault(asset, name, symbol, msg.sender);
        strategy = new Strategy(asset, address(vault));
        vault.setStrategy(strategy);

        emit VaultCreated(address(asset), address(vault), address(strategy));
    }
}
