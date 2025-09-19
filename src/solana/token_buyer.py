"""
PumpFun token buying system
"""
import asyncio
from typing import Dict, Any, Optional, Tuple
from solana.keypair import Keypair
from solana.publickey import PublicKey
from solana.rpc.async_api import AsyncClient
from solana.transaction import Transaction
import logging
from config.settings import config

logger = logging.getLogger(__name__)

class TokenBuyer:
    """Handles PumpFun token buying"""
    
    def __init__(self, client: AsyncClient):
        """Initialize token buyer"""
        self.client = client
        self.buy_amount_sol = config.BUY_AMOUNT_SOL
        self.slippage_basis_points = config.SLIPPAGE_BASIS_POINTS
    
    async def buy_tokens(self, wallet: Keypair, mint_address: str, amount_sol: Optional[float] = None) -> str:
        """Buy tokens on PumpFun"""
        try:
            if amount_sol is None:
                amount_sol = self.buy_amount_sol
            
            logger.info(f"Buying {amount_sol} SOL worth of tokens for mint: {mint_address}")
            
            # Check if we have enough SOL
            balance = await self._get_wallet_balance(wallet)
            if balance < amount_sol:
                raise ValueError(f"Insufficient SOL balance: {balance} < {amount_sol}")
            
            # Create buy transaction
            transaction = await self._create_buy_transaction(wallet, mint_address, amount_sol)
            
            # Sign and send transaction
            transaction.sign(wallet)
            signature = await self.client.send_transaction(transaction)
            
            # Wait for confirmation
            await self.client.confirm_transaction(signature.value)
            
            logger.info(f"Token purchase successful! Signature: {signature.value}")
            return signature.value
            
        except Exception as e:
            logger.error(f"Error buying tokens: {e}")
            raise
    
    async def _create_buy_transaction(self, wallet: Keypair, mint_address: str, amount_sol: float) -> Transaction:
        """Create buy transaction for PumpFun"""
        try:
            # This is a simplified implementation
            # In a real implementation, you would use the PumpFun SDK
            
            mint = PublicKey(mint_address)
            
            # Create a mock transaction for now
            # In production, this would use the actual PumpFun buy instruction
            transaction = Transaction()
            
            # Add mock buy instruction
            # This would be replaced with actual PumpFun buy instruction
            logger.warning("Using mock buy transaction - implement actual PumpFun buy instruction")
            
            return transaction
            
        except Exception as e:
            logger.error(f"Error creating buy transaction: {e}")
            raise
    
    async def _get_wallet_balance(self, wallet: Keypair) -> float:
        """Get wallet SOL balance"""
        try:
            balance = await self.client.get_balance(wallet.public_key)
            return balance.value / 1e9  # Convert lamports to SOL
        except Exception as e:
            logger.error(f"Error getting wallet balance: {e}")
            return 0.0
    
    async def get_buy_price(self, mint_address: str, amount_sol: float) -> Dict[str, Any]:
        """Get estimated buy price for tokens"""
        try:
            # This would query the PumpFun bonding curve
            # For now, return mock data
            return {
                'mint': mint_address,
                'sol_amount': amount_sol,
                'estimated_tokens': amount_sol * 1000,  # Mock calculation
                'price_per_token': amount_sol / (amount_sol * 1000),
                'slippage': self.slippage_basis_points / 10000
            }
        except Exception as e:
            logger.error(f"Error getting buy price: {e}")
            return {}
    
    async def can_buy_tokens(self, wallet: Keypair, mint_address: str, amount_sol: float) -> bool:
        """Check if we can buy tokens"""
        try:
            # Check wallet balance
            balance = await self._get_wallet_balance(wallet)
            if balance < amount_sol:
                logger.warning(f"Insufficient balance: {balance} < {amount_sol}")
                return False
            
            # Check if token exists
            mint = PublicKey(mint_address)
            account_info = await self.client.get_account_info(mint)
            if not account_info.value:
                logger.warning(f"Token does not exist: {mint_address}")
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"Error checking if can buy tokens: {e}")
            return False
    
    async def get_token_price(self, mint_address: str) -> Optional[float]:
        """Get current token price"""
        try:
            # This would query the PumpFun bonding curve
            # For now, return mock price
            return 0.001  # Mock price
        except Exception as e:
            logger.error(f"Error getting token price: {e}")
            return None

# Global token buyer instance (will be initialized with client)
token_buyer = None

def initialize_token_buyer(client: AsyncClient):
    """Initialize global token buyer instance"""
    global token_buyer
    token_buyer = TokenBuyer(client)
    return token_buyer
