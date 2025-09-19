"""
Main orchestrator for the Reddit PumpFun Bot
"""
import asyncio
import logging
import time
from datetime import datetime
from typing import Dict, Any, Optional
import json
import os

# Import our modules
from reddit.monitor import reddit_monitor
from reddit.image_processor import image_processor
from reddit.metadata_generator import metadata_generator
from solana.wallet_manager import wallet_manager
from solana.token_creator import initialize_token_creator
from solana.token_buyer import initialize_token_buyer
from config.settings import config

# Set up logging
logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(config.LOG_FILE),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

class RedditPumpBot:
    """Main bot orchestrator"""
    
    def __init__(self):
        """Initialize the bot"""
        self.is_running = False
        self.stats = {
            'tokens_created': 0,
            'tokens_bought': 0,
            'total_spent': 0.0,
            'start_time': None,
            'last_activity': None
        }
        
        # Initialize Solana client
        self.solana_client = None
        self.token_creator = None
        self.token_buyer = None
        
        logger.info("Reddit PumpFun Bot initialized")
    
    async def initialize_solana(self):
        """Initialize Solana connection and services"""
        try:
            from solana.rpc.async_api import AsyncClient
            
            # Create Solana client
            self.solana_client = AsyncClient(config.SOLANA_RPC_URL)
            
            # Test connection
            slot = await self.solana_client.get_slot()
            logger.info(f"Connected to Solana RPC at slot: {slot}")
            
            # Initialize services
            self.token_creator = initialize_token_creator(self.solana_client)
            self.token_buyer = initialize_token_buyer(self.solana_client)
            
            # Pre-generate wallets
            await wallet_manager.pre_generate_wallets()
            
            logger.info("Solana services initialized")
            
        except Exception as e:
            logger.error(f"Error initializing Solana: {e}")
            raise
    
    async def process_hot_post(self, post_data: Dict[str, Any]):
        """Process a hot Reddit post"""
        try:
            logger.info(f"Processing hot post: {post_data['title'][:50]}...")
            
            # Download and process image
            image_path = await image_processor.download_image(
                post_data['image_url'], 
                post_data['id']
            )
            
            if not image_path:
                logger.error("Failed to download image")
                return
            
            # Generate metadata
            metadata = await metadata_generator.generate_complete_metadata(
                post_data, 
                post_data['image_url']
            )
            
            # Get available wallet
            wallet = wallet_manager.get_available_wallet()
            if not wallet:
                logger.error("No available wallets")
                return
            
            # Check wallet balance
            balance = await self.solana_client.get_balance(wallet.public_key)
            balance_sol = balance.value / 1e9
            
            if balance_sol < config.MAX_SOL_PER_TOKEN:
                logger.warning(f"Insufficient wallet balance: {balance_sol} SOL")
                return
            
            # Create token
            logger.info("Creating token on PumpFun...")
            mint_address, creation_signature = await self.token_creator.create_token(
                wallet, 
                metadata
            )
            
            self.stats['tokens_created'] += 1
            logger.info(f"Token created: {mint_address}")
            
            # Immediately buy tokens
            logger.info("Buying tokens immediately...")
            buy_signature = await self.token_buyer.buy_tokens(
                wallet, 
                mint_address, 
                config.BUY_AMOUNT_SOL
            )
            
            self.stats['tokens_bought'] += 1
            self.stats['total_spent'] += config.BUY_AMOUNT_SOL
            self.stats['last_activity'] = datetime.now().isoformat()
            
            logger.info(f"Token purchase complete: {buy_signature}")
            
            # Log transaction details
            transaction_log = {
                'timestamp': datetime.now().isoformat(),
                'post_id': post_data['id'],
                'title': post_data['title'],
                'subreddit': post_data['subreddit'],
                'mint_address': mint_address,
                'creation_signature': creation_signature,
                'buy_signature': buy_signature,
                'wallet': str(wallet.public_key),
                'spent_sol': config.BUY_AMOUNT_SOL,
                'metadata': metadata
            }
            
            # Save transaction log
            await self._save_transaction_log(transaction_log)
            
            logger.info("Hot post processing complete!")
            
        except Exception as e:
            logger.error(f"Error processing hot post: {e}")
    
    async def _save_transaction_log(self, transaction_log: Dict[str, Any]):
        """Save transaction log to file"""
        try:
            log_dir = "./logs"
            os.makedirs(log_dir, exist_ok=True)
            
            log_file = os.path.join(log_dir, "transactions.jsonl")
            
            with open(log_file, "a") as f:
                f.write(json.dumps(transaction_log) + "\n")
                
        except Exception as e:
            logger.error(f"Error saving transaction log: {e}")
    
    async def start_monitoring(self):
        """Start Reddit monitoring"""
        try:
            logger.info("Starting Reddit monitoring...")
            
            # Start monitoring loop
            await reddit_monitor.monitor_loop(self.process_hot_post)
            
        except Exception as e:
            logger.error(f"Error in monitoring loop: {e}")
    
    async def start(self):
        """Start the bot"""
        try:
            logger.info("Starting Reddit PumpFun Bot...")
            
            # Initialize Solana
            await self.initialize_solana()
            
            # Start monitoring
            self.is_running = True
            self.stats['start_time'] = datetime.now().isoformat()
            
            await self.start_monitoring()
            
        except Exception as e:
            logger.error(f"Error starting bot: {e}")
            raise
        finally:
            self.is_running = False
    
    async def stop(self):
        """Stop the bot"""
        logger.info("Stopping Reddit PumpFun Bot...")
        self.is_running = False
        
        if self.solana_client:
            await self.solana_client.close()
    
    def get_stats(self) -> Dict[str, Any]:
        """Get bot statistics"""
        return self.stats.copy()

async def main():
    """Main entry point"""
    bot = RedditPumpBot()
    
    try:
        await bot.start()
    except KeyboardInterrupt:
        logger.info("Received interrupt signal")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
    finally:
        await bot.stop()

if __name__ == "__main__":
    asyncio.run(main())
