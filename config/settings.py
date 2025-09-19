"""
Configuration settings for the Reddit PumpFun Bot
"""
import os
from dotenv import load_dotenv
from typing import List, Dict, Any

# Load environment variables
load_dotenv()

class Config:
    """Main configuration class"""
    
    # Reddit API Configuration
    REDDIT_CLIENT_ID = os.getenv('REDDIT_CLIENT_ID')
    REDDIT_CLIENT_SECRET = os.getenv('REDDIT_CLIENT_SECRET')
    REDDIT_USERNAME = os.getenv('REDDIT_USERNAME')
    REDDIT_PASSWORD = os.getenv('REDDIT_PASSWORD')
    REDDIT_USER_AGENT = os.getenv('REDDIT_USER_AGENT', 'reddit-pump-bot/1.0.0')
    
    # OpenAI Configuration
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-3.5-turbo')
    
    # Solana Configuration
    HELIUS_API_KEY = os.getenv('HELIUS_API_KEY')
    SOLANA_RPC_URL = os.getenv('SOLANA_RPC_URL', f'https://mainnet.helius-rpc.com/?api-key={HELIUS_API_KEY}')
    
    # Pinata IPFS Configuration
    PINATA_JWT = os.getenv('PINATA_JWT')
    PINATA_GATEWAY = os.getenv('PINATA_GATEWAY')
    
    # Trading Configuration
    MAX_SOL_PER_TOKEN = float(os.getenv('MAX_SOL_PER_TOKEN', '0.018'))
    BUY_AMOUNT_SOL = float(os.getenv('BUY_AMOUNT_SOL', '0.008'))
    TOKEN_CREATION_FEE = float(os.getenv('TOKEN_CREATION_FEE', '0.01'))
    SLIPPAGE_BASIS_POINTS = int(os.getenv('SLIPPAGE_BASIS_POINTS', '500'))
    
    # Reddit Monitoring Configuration
    SUBREDDITS = os.getenv('SUBREDDITS', 'news,worldnews').split(',')
    INITIAL_THRESHOLD = float(os.getenv('INITIAL_THRESHOLD', '2.0'))
    FOLLOWUP_THRESHOLD = float(os.getenv('FOLLOWUP_THRESHOLD', '5.0'))
    MIN_POST_AGE = int(os.getenv('MIN_POST_AGE', '300'))  # 5 minutes
    POLL_INTERVAL = int(os.getenv('POLL_INTERVAL', '30'))  # 30 seconds
    
    # Wallet Configuration
    WALLET_BATCH_SIZE = int(os.getenv('WALLET_BATCH_SIZE', '20'))
    WALLET_DIRECTORY = os.getenv('WALLET_DIRECTORY', './wallets')
    
    # Logging Configuration
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = os.getenv('LOG_FILE', './logs/bot.log')
    
    # Main Wallet
    MAIN_WALLET_ADDRESS = os.getenv('MAIN_WALLET_ADDRESS', '6znKSb8dD8cT7zv6eEs6ceEBa85AututGdMD36VFxYJw')
    
    # Token Constraints
    MAX_TOKEN_NAME_LENGTH = 32
    MAX_TOKEN_SYMBOL_LENGTH = 10
    MAX_DESCRIPTION_LENGTH = 100
    
    # Image Processing
    IMAGE_SIZE = (512, 512)
    IMAGE_FORMAT = 'PNG'
    IMAGE_QUALITY = 95
    
    # Speed Optimization
    MAX_CONCURRENT_OPERATIONS = 5
    RPC_TIMEOUT = 30
    TRANSACTION_TIMEOUT = 60
    
    @classmethod
    def validate(cls) -> bool:
        """Validate that all required configuration is present"""
        required_vars = [
            'REDDIT_CLIENT_ID', 'REDDIT_CLIENT_SECRET', 'REDDIT_USERNAME', 'REDDIT_PASSWORD',
            'OPENAI_API_KEY', 'HELIUS_API_KEY', 'PINATA_JWT', 'PINATA_GATEWAY'
        ]
        
        missing_vars = []
        for var in required_vars:
            if not getattr(cls, var):
                missing_vars.append(var)
        
        if missing_vars:
            raise ValueError(f"Missing required environment variables: {', '.join(missing_vars)}")
        
        return True
    
    @classmethod
    def get_reddit_config(cls) -> Dict[str, Any]:
        """Get Reddit API configuration"""
        return {
            'client_id': cls.REDDIT_CLIENT_ID,
            'client_secret': cls.REDDIT_CLIENT_SECRET,
            'username': cls.REDDIT_USERNAME,
            'password': cls.REDDIT_PASSWORD,
            'user_agent': cls.REDDIT_USER_AGENT
        }
    
    @classmethod
    def get_trading_config(cls) -> Dict[str, Any]:
        """Get trading configuration"""
        return {
            'max_sol_per_token': cls.MAX_SOL_PER_TOKEN,
            'buy_amount_sol': cls.BUY_AMOUNT_SOL,
            'token_creation_fee': cls.TOKEN_CREATION_FEE,
            'slippage_basis_points': cls.SLIPPAGE_BASIS_POINTS
        }
    
    @classmethod
    def get_monitoring_config(cls) -> Dict[str, Any]:
        """Get Reddit monitoring configuration"""
        return {
            'subreddits': cls.SUBREDDITS,
            'initial_threshold': cls.INITIAL_THRESHOLD,
            'followup_threshold': cls.FOLLOWUP_THRESHOLD,
            'min_post_age': cls.MIN_POST_AGE,
            'poll_interval': cls.POLL_INTERVAL
        }

# Global config instance
config = Config()
