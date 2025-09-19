"""
PumpFun token creation and management
"""
import asyncio
import json
import time
from typing import Dict, Any, Optional, Tuple
from solana.keypair import Keypair
from solana.publickey import PublicKey
from solana.rpc.async_api import AsyncClient
from solana.transaction import Transaction
import logging
from config.settings import config

# Import PumpFun SDK
try:
    from pump_sdk import PumpSdk
    PUMP_SDK_AVAILABLE = True
except ImportError:
    PUMP_SDK_AVAILABLE = False
    logger.warning("PumpFun SDK not available - using mock implementation")

logger = logging.getLogger(__name__)

class TokenCreator:
    """Handles PumpFun token creation and management"""
    
    def __init__(self, client: AsyncClient):
        """Initialize token creator"""
        self.client = client
        self.pump_sdk = None
        
        if PUMP_SDK_AVAILABLE:
            try:
                self.pump_sdk = PumpSdk(client)
                logger.info("PumpFun SDK initialized")
            except Exception as e:
                logger.error(f"Error initializing PumpFun SDK: {e}")
                self.pump_sdk = None
        else:
            logger.warning("PumpFun SDK not available - using mock implementation")
    
    async def create_token(self, wallet: Keypair, metadata: Dict[str, Any]) -> Tuple[str, str]:
        """Create a new token on PumpFun"""
        try:
            if not self.pump_sdk:
                # Mock implementation for testing
                return await self._mock_create_token(wallet, metadata)
            
            # Generate new mint keypair
            mint = Keypair()
            
            # Prepare token parameters
            name = metadata['name']
            symbol = metadata['symbol']
            description = metadata['description']
            image_url = metadata['image']
            
            # Create token metadata URI (this would be uploaded to IPFS)
            metadata_uri = await self._upload_metadata_to_ipfs(metadata)
            
            # Create token using PumpFun SDK
            transaction = await self.pump_sdk.create_token(
                mint=mint,
                name=name,
                symbol=symbol,
                description=description,
                image_url=image_url,
                metadata_uri=metadata_uri,
                creator=wallet.public_key
            )
            
            # Sign and send transaction
            transaction.sign(wallet, mint)
            signature = await self.client.send_transaction(transaction)
            
            # Wait for confirmation
            await self.client.confirm_transaction(signature.value)
            
            logger.info(f"Token created successfully: {mint.public_key}")
            logger.info(f"Transaction signature: {signature.value}")
            
            return str(mint.public_key), signature.value
            
        except Exception as e:
            logger.error(f"Error creating token: {e}")
            raise
    
    async def _mock_create_token(self, wallet: Keypair, metadata: Dict[str, Any]) -> Tuple[str, str]:
        """Mock token creation for testing"""
        import time
        import hashlib
        
        # Generate mock mint address
        mock_data = f"{wallet.public_key}{time.time()}{metadata['name']}"
        mock_hash = hashlib.sha256(mock_data.encode()).hexdigest()[:32]
        mock_mint = PublicKey(mock_hash)
        
        # Generate mock signature
        mock_sig = hashlib.sha256(f"{mock_mint}{time.time()}".encode()).hexdigest()
        
        logger.info(f"Mock token created: {mock_mint}")
        logger.info(f"Mock signature: {mock_sig}")
        
        return str(mock_mint), mock_sig
    
    async def _upload_metadata_to_ipfs(self, metadata: Dict[str, Any]) -> str:
        """Upload metadata to IPFS (mock implementation)"""
        # In a real implementation, this would upload to IPFS
        # For now, we'll return a mock URI
        import hashlib
        import time
        
        metadata_str = json.dumps(metadata, sort_keys=True)
        metadata_hash = hashlib.sha256(metadata_str.encode()).hexdigest()
        
        mock_uri = f"https://ipfs.io/ipfs/{metadata_hash}"
        logger.info(f"Mock metadata uploaded to IPFS: {mock_uri}")
        
        return mock_uri
    
    async def get_token_info(self, mint_address: str) -> Optional[Dict[str, Any]]:
        """Get token information from PumpFun"""
        try:
            if not self.pump_sdk:
                return await self._mock_get_token_info(mint_address)
            
            mint = PublicKey(mint_address)
            token_info = await self.pump_sdk.get_token_info(mint)
            
            return token_info
            
        except Exception as e:
            logger.error(f"Error getting token info: {e}")
            return None
    
    async def _mock_get_token_info(self, mint_address: str) -> Dict[str, Any]:
        """Mock token info for testing"""
        return {
            'mint': mint_address,
            'name': 'Mock Token',
            'symbol': 'MOCK',
            'description': 'Mock token for testing',
            'image': 'https://example.com/image.png',
            'created_at': time.time(),
            'creator': 'Mock Creator',
            'supply': 1000000,
            'decimals': 6
        }
    
    async def is_token_created(self, mint_address: str) -> bool:
        """Check if token exists on PumpFun"""
        try:
            mint = PublicKey(mint_address)
            account_info = await self.client.get_account_info(mint)
            return account_info.value is not None
            
        except Exception as e:
            logger.error(f"Error checking token existence: {e}")
            return False
    
    async def get_token_balance(self, wallet: Keypair, mint_address: str) -> float:
        """Get token balance for a wallet"""
        try:
            mint = PublicKey(mint_address)
            
            # Get token accounts for the wallet
            token_accounts = await self.client.get_token_accounts_by_owner(
                wallet.public_key,
                {"mint": mint}
            )
            
            if not token_accounts.value:
                return 0.0
            
            # Get balance from first token account
            token_account = token_accounts.value[0]
            balance = await self.client.get_token_account_balance(token_account.pubkey)
            
            return float(balance.value.amount) / 1e6  # Assuming 6 decimals
            
        except Exception as e:
            logger.error(f"Error getting token balance: {e}")
            return 0.0

# Global token creator instance (will be initialized with client)
token_creator = None

def initialize_token_creator(client: AsyncClient):
    """Initialize global token creator instance"""
    global token_creator
    token_creator = TokenCreator(client)
    return token_creator
