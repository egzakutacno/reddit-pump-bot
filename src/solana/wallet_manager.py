"""
Solana wallet management system
"""
import os
import json
import asyncio
import time
from typing import List, Dict, Optional, Tuple
from solana.keypair import Keypair
from solana.publickey import PublicKey
from solana.rpc.async_api import AsyncClient
from solana.rpc.types import TxOpts
from solana.transaction import Transaction
from solana.system_program import transfer, TransferParams
import logging
from config.settings import config

logger = logging.getLogger(__name__)

class WalletManager:
    """Manages Solana wallets for the bot"""
    
    def __init__(self):
        """Initialize wallet manager"""
        self.wallet_dir = config.WALLET_DIRECTORY
        self.batch_size = config.WALLET_BATCH_SIZE
        self.main_wallet_address = config.MAIN_WALLET_ADDRESS
        
        # Ensure wallet directory exists
        os.makedirs(self.wallet_dir, exist_ok=True)
        
        # Pre-generated wallet pool
        self.wallet_pool: List[Keypair] = []
        self.used_wallets: set = set()
        
        logger.info(f"Wallet manager initialized. Directory: {self.wallet_dir}")
    
    def generate_wallet(self) -> Keypair:
        """Generate a new Solana wallet"""
        return Keypair()
    
    def save_wallet(self, wallet: Keypair, filename: Optional[str] = None) -> str:
        """Save wallet to file"""
        if not filename:
            timestamp = int(time.time() * 1000)
            filename = f"wallet-{timestamp}.json"
        
        filepath = os.path.join(self.wallet_dir, filename)
        
        import base58
        wallet_data = {
            'publicKey': str(wallet.public_key),
            'secretKey': wallet.secret_key.tolist(),
            'secretKeyBase58': base58.b58encode(wallet.secret_key).decode()
        }
        
        with open(filepath, 'w') as f:
            json.dump(wallet_data, f, indent=2)
        
        logger.debug(f"Saved wallet: {filename}")
        return filepath
    
    def load_wallet(self, filepath: str) -> Keypair:
        """Load wallet from file"""
        with open(filepath, 'r') as f:
            wallet_data = json.load(f)
        
        # Try to load from secretKey array first
        if 'secretKey' in wallet_data and isinstance(wallet_data['secretKey'], list):
            secret_key = bytes(wallet_data['secretKey'])
        elif 'secretKeyBase58' in wallet_data:
            import base58
            secret_key = base58.b58decode(wallet_data['secretKeyBase58'])
        else:
            raise ValueError("Invalid wallet format")
        
        return Keypair.from_secret_key(secret_key)
    
    def get_wallet_balance(self, client: AsyncClient, wallet: Keypair) -> float:
        """Get wallet SOL balance"""
        try:
            balance = await client.get_balance(wallet.public_key)
            return balance.value / 1e9  # Convert lamports to SOL
        except Exception as e:
            logger.error(f"Error getting wallet balance: {e}")
            return 0.0
    
    async def pre_generate_wallets(self, count: int = None) -> List[Keypair]:
        """Pre-generate a batch of wallets for speed"""
        if count is None:
            count = self.batch_size
        
        wallets = []
        for i in range(count):
            wallet = self.generate_wallet()
            wallets.append(wallet)
            
            # Save wallet
            self.save_wallet(wallet)
        
        self.wallet_pool.extend(wallets)
        logger.info(f"Pre-generated {count} wallets")
        return wallets
    
    def get_available_wallet(self) -> Optional[Keypair]:
        """Get an available wallet from the pool"""
        for wallet in self.wallet_pool:
            wallet_id = str(wallet.public_key)
            if wallet_id not in self.used_wallets:
                self.used_wallets.add(wallet_id)
                return wallet
        
        # If no wallets available, generate a new one
        wallet = self.generate_wallet()
        self.save_wallet(wallet)
        self.used_wallets.add(str(wallet.public_key))
        return wallet
    
    def return_wallet(self, wallet: Keypair):
        """Return a wallet to the pool (if not used)"""
        wallet_id = str(wallet.public_key)
        if wallet_id in self.used_wallets:
            self.used_wallets.remove(wallet_id)
    
    async def transfer_sol(self, client: AsyncClient, from_wallet: Keypair, to_wallet: Keypair, amount_sol: float) -> str:
        """Transfer SOL between wallets"""
        try:
            # Get recent blockhash
            recent_blockhash = await client.get_latest_blockhash()
            
            # Create transfer transaction
            transaction = Transaction()
            transaction.add(
                transfer(
                    TransferParams(
                        from_pubkey=from_wallet.public_key,
                        to_pubkey=to_wallet.public_key,
                        lamports=int(amount_sol * 1e9)  # Convert SOL to lamports
                    )
                )
            )
            
            # Set recent blockhash
            transaction.recent_blockhash = recent_blockhash.value.blockhash
            transaction.fee_payer = from_wallet.public_key
            
            # Sign transaction
            transaction.sign(from_wallet)
            
            # Send transaction
            signature = await client.send_transaction(transaction)
            
            # Wait for confirmation
            await client.confirm_transaction(signature.value)
            
            logger.info(f"Transferred {amount_sol} SOL. Signature: {signature.value}")
            return signature.value
            
        except Exception as e:
            logger.error(f"Error transferring SOL: {e}")
            raise
    
    async def fund_wallet(self, client: AsyncClient, wallet: Keypair, amount_sol: float) -> bool:
        """Fund a wallet with SOL from main wallet"""
        try:
            # This would need to be implemented based on your main wallet setup
            # For now, we'll assume the wallet is already funded
            logger.warning("Wallet funding not implemented - assuming wallet is pre-funded")
            return True
            
        except Exception as e:
            logger.error(f"Error funding wallet: {e}")
            return False
    
    def get_wallet_files(self) -> List[str]:
        """Get list of wallet files"""
        if not os.path.exists(self.wallet_dir):
            return []
        
        wallet_files = []
        for filename in os.listdir(self.wallet_dir):
            if filename.endswith('.json'):
                wallet_files.append(os.path.join(self.wallet_dir, filename))
        
        return wallet_files
    
    async def consolidate_wallets(self, client: AsyncClient) -> Dict[str, Any]:
        """Consolidate SOL from all wallets to main wallet"""
        try:
            main_wallet_pubkey = PublicKey(self.main_wallet_address)
            wallet_files = self.get_wallet_files()
            
            total_consolidated = 0
            successful_transfers = 0
            failed_transfers = 0
            
            for wallet_file in wallet_files:
                try:
                    wallet = self.load_wallet(wallet_file)
                    balance = await self.get_wallet_balance(client, wallet)
                    
                    if balance > 0.001:  # Only transfer if balance > 0.001 SOL
                        # Transfer all SOL (minus fee)
                        transfer_amount = balance - 0.000005  # Small fee buffer
                        
                        if transfer_amount > 0:
                            await self.transfer_sol(client, wallet, main_wallet_pubkey, transfer_amount)
                            total_consolidated += transfer_amount
                            successful_transfers += 1
                            
                except Exception as e:
                    logger.error(f"Error consolidating wallet {wallet_file}: {e}")
                    failed_transfers += 1
            
            result = {
                'total_consolidated': total_consolidated,
                'successful_transfers': successful_transfers,
                'failed_transfers': failed_transfers,
                'main_wallet': self.main_wallet_address
            }
            
            logger.info(f"Wallet consolidation complete: {result}")
            return result
            
        except Exception as e:
            logger.error(f"Error in wallet consolidation: {e}")
            return {
                'total_consolidated': 0,
                'successful_transfers': 0,
                'failed_transfers': 0,
                'error': str(e)
            }

# Global wallet manager instance
wallet_manager = WalletManager()
