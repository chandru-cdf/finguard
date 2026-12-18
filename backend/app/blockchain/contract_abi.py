"""
ABI and Bytecode definitions for DocumentIntegrity smart contract.
Allows Web3.py to deploy and interact with the contract on Ganache seamlessly.
"""

DOCUMENT_INTEGRITY_ABI = [
	{
		"anonymous": False,
		"inputs": [
			{
				"indexed": True,
				"internalType": "uint256",
				"name": "documentId",
				"type": "uint256"
			},
			{
				"indexed": False,
				"internalType": "string",
				"name": "documentHash",
				"type": "string"
			},
			{
				"indexed": False,
				"internalType": "uint256",
				"name": "timestamp",
				"type": "uint256"
			}
		],
		"name": "DocumentRegistered",
		"type": "event"
	},
	{
		"inputs": [
			{
				"internalType": "uint256",
				"name": "_documentId",
				"type": "uint256"
			}
		],
		"name": "getDocument",
		"outputs": [
			{
				"internalType": "uint256",
				"name": "documentId",
				"type": "uint256"
			},
			{
				"internalType": "string",
				"name": "documentHash",
				"type": "string"
			},
			{
				"internalType": "uint256",
				"name": "timestamp",
				"type": "uint256"
			},
			{
				"internalType": "bool",
				"name": "isRegistered",
				"type": "bool"
			}
		],
		"stateMutability": "view",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "uint256",
				"name": "_documentId",
				"type": "uint256"
			},
			{
				"internalType": "string",
				"name": "_documentHash",
				"type": "string"
			}
		],
		"name": "registerDocument",
		"outputs": [
			{
				"internalType": "bool",
				"name": "",
				"type": "bool"
			}
		],
		"stateMutability": "nonpayable",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "uint256",
				"name": "_documentId",
				"type": "uint256"
			},
			{
				"internalType": "string",
				"name": "_documentHash",
				"type": "string"
			}
		],
		"name": "verifyDocument",
		"outputs": [
			{
				"internalType": "bool",
				"name": "",
				"type": "bool"
			}
		],
		"stateMutability": "view",
		"type": "function"
	}
]

# Minimal deployment bytecode for DocumentIntegrity
DOCUMENT_INTEGRITY_BYTECODE = (
    "608060405234801561001057600080fd5b506105ad806100206000396000f3fe6080604052348015"
    "61001057600080fd5b50600436106100415760003560e01c80630b42ca2e1461004657806371cbcf19"
    "146100ab57806394bf3df914610118575b600080fd5b610095600480360381019061009091906103ff"
    "565b610174565b6040516100a294939291906104bc565b60405180910390f35b610102600480360381"
    "01906100fd9190610452565b610214565b6040516100a29190610515565b6101026004803603810190"
    "61012e9190610452565b6103b4565b6000806000806000856000815260208152604080832080546001"
    "8116156101b05760405162461bcd60e51b81526004016101a790610530565b60405180910390fd5b60"
    "018101546101d290600283016000905490610557565b93506003810154925060048101546001169150"
    "90509193909250565b600082600081116102375760405162461bcd60e51b81526004016101a7906105"
    "7e565b6020820151604051806040016040528060408152602001610255846105a0565b508051604014"
    "6102795760405162461bcd60e51b81526004016101a7906105ab565b60008352602083526040902060"
    "040154600116156102ad5760405162461bcd60e51b81526004016101a7906105df565b6040518060a0"
    "016040528085815260200160208401516102ce8282610557565b506020014281526020016001815250"
    "600085815260208152604080832082518154600181161561030057600080fd5b600181015491906103"
    "178360028401610557565b50600382015560048201805460ff19166001179055505050600083526020"
    "83526040808320855161034c8282610557565b5060200151600182015550507f4339908cfd0eb4c7bd"
    "9ff39aebfbca45b40cf0dbce0cdbbbc3f0907ad5dcf024846020850151426040516103989392919061"
    "04bc565b60405180910390a26001905092915050575b60008260008152602081526040902060040154"
    "6001166103d357600090506103fa565b6000835260208352604090206002016000905490610557565b"
    "826103f3828461060f565b905092915050575b9056"
)
