"""
Standalone Deployment Script for FinGuard DocumentIntegrity Smart Contract to Ganache.
"""

import os
import sys
from dotenv import load_dotenv

# Ensure backend root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from app import create_app
from app.services.blockchain_service import BlockchainService

def main():
    app = create_app('development')
    with app.app_context():
        print("Connecting to Ganache Ethereum node...")
        w3, is_connected = BlockchainService.get_web3_instance()
        if not is_connected:
            print("ERROR: Cannot connect to Ganache at configured RPC URL.")
            print(f"RPC URL: {app.config.get('BLOCKCHAIN_RPC_URL')}")
            sys.exit(1)

        print("Deploying DocumentIntegrity smart contract...")
        address = BlockchainService.deploy_contract(w3)
        print(f"SUCCESS: Smart Contract Deployed!")
        print(f"Contract Address: {address}")
        print("\nPlease update your .env file with:")
        print(f"BLOCKCHAIN_CONTRACT_ADDRESS={address}")

if __name__ == '__main__':
    main()
