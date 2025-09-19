# Reddit PumpFun Bot Setup Guide

This guide will help you set up and run the Reddit PumpFun Bot on your system.

## Prerequisites

### System Requirements
- **Operating System**: Linux (Ubuntu 20.04+ recommended)
- **Python**: 3.8 or higher
- **Node.js**: 18 or higher
- **RAM**: At least 2GB
- **Storage**: At least 5GB free space
- **Internet**: Stable connection for Reddit API and Solana RPC

### API Keys Required
You'll need accounts and API keys for:

1. **Reddit API** (Free)
   - Go to https://www.reddit.com/prefs/apps
   - Create a new app
   - Note down: Client ID, Client Secret

2. **OpenAI API** (Paid)
   - Go to https://platform.openai.com/api-keys
   - Create a new API key
   - Note: You'll need credits in your account

3. **Helius RPC** (Free tier available)
   - Go to https://helius.xyz/
   - Sign up and get your API key

4. **Pinata IPFS** (Free tier available)
   - Go to https://pinata.cloud/
   - Sign up and get your JWT token and gateway URL

## Quick Installation

### Option 1: Automated Installation (Linux)

```bash
# Clone the repository
git clone https://github.com/egzakutacno/reddit-pump-bot.git
cd reddit-pump-bot

# Make installation script executable
chmod +x install-linux.sh

# Run installation (requires sudo)
sudo ./install-linux.sh
```

### Option 2: Manual Installation

```bash
# Clone the repository
git clone https://github.com/egzakutacno/reddit-pump-bot.git
cd reddit-pump-bot

# Install Python dependencies
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Install Node.js dependencies
npm install
npm run build

# Create necessary directories
mkdir -p wallets images logs temp
```

## Configuration

### 1. Environment Variables

Copy the example environment file and edit it:

```bash
cp config/env.example config/.env
nano config/.env
```

Fill in your API credentials:

```env
# Reddit API Configuration
REDDIT_CLIENT_ID=your_reddit_client_id
REDDIT_CLIENT_SECRET=your_reddit_client_secret
REDDIT_USERNAME=your_reddit_username
REDDIT_PASSWORD=your_reddit_password

# OpenAI API Configuration
OPENAI_API_KEY=your_openai_api_key

# Solana RPC Configuration
HELIUS_API_KEY=your_helius_api_key

# Pinata IPFS Configuration
PINATA_JWT=your_pinata_jwt
PINATA_GATEWAY=your_pinata_gateway.mypinata.cloud
```

### 2. Trading Configuration

Edit the trading parameters in `config/.env`:

```env
# Trading Settings
MAX_SOL_PER_TOKEN=0.018
BUY_AMOUNT_SOL=0.008
SLIPPAGE_BASIS_POINTS=500

# Reddit Monitoring
SUBREDDITS=news,worldnews
INITIAL_THRESHOLD=2.0
FOLLOWUP_THRESHOLD=5.0
```

## Running the Bot

### Development Mode

```bash
# Activate virtual environment
source venv/bin/activate

# Run the bot
python src/main.py
```

### Production Mode (Linux with systemd)

```bash
# Start the bot
sudo systemctl start reddit-pump-bot

# Check status
sudo systemctl status reddit-pump-bot

# View logs
journalctl -u reddit-pump-bot -f

# Stop the bot
sudo systemctl stop reddit-pump-bot
```

## Testing

Before running the bot with real funds, test the configuration:

```bash
# Run test script
python test_bot.py
```

This will test:
- Reddit API connection
- Image processing
- Metadata generation
- Configuration validation

## How It Works

### 1. Reddit Monitoring
- Monitors r/news and r/worldnews for new posts
- Uses dynamic thresholds to detect "hot" posts
- Filters posts that have images

### 2. Hot Post Detection
- **Initial Threshold**: Posts with 2+ upvotes/minute
- **Followup Threshold**: Posts with 5+ upvotes/minute
- **Minimum Age**: 5 minutes (prevents false positives)

### 3. Token Creation Process
1. Download image from Reddit post
2. Generate AI description using OpenAI
3. Create token metadata
4. Upload to IPFS via Pinata
5. Create token on PumpFun
6. Immediately buy 0.008 SOL worth

### 4. Speed Optimizations
- Pre-generated wallet pool (20+ wallets)
- Parallel processing
- Fast RPC endpoints
- Minimal confirmations

## Monitoring and Logs

### Log Files
- **Main logs**: `logs/bot.log`
- **Transaction logs**: `logs/transactions.jsonl`
- **System logs**: `journalctl -u reddit-pump-bot -f`

### Bot Statistics
The bot tracks:
- Tokens created
- Tokens bought
- Total SOL spent
- Uptime
- Last activity

## Troubleshooting

### Common Issues

1. **"Missing required environment variables"**
   - Check your `.env` file
   - Ensure all API keys are correct

2. **"Reddit authentication failed"**
   - Verify Reddit API credentials
   - Check username/password

3. **"OpenAI API error"**
   - Check API key validity
   - Ensure you have credits

4. **"Solana connection failed"**
   - Verify Helius API key
   - Check internet connection

5. **"No available wallets"**
   - The bot pre-generates wallets
   - Check wallet directory permissions

### Debug Mode

Enable debug logging:

```env
LOG_LEVEL=DEBUG
```

### Manual Wallet Funding

If wallets need manual funding:

```bash
# Check wallet balances
python -c "
import asyncio
from src.solana.wallet_manager import wallet_manager
from solana.rpc.async_api import AsyncClient
from config.settings import config

async def check_wallets():
    client = AsyncClient(config.SOLANA_RPC_URL)
    for wallet_file in wallet_manager.get_wallet_files()[:5]:
        wallet = wallet_manager.load_wallet(wallet_file)
        balance = await wallet_manager.get_wallet_balance(client, wallet)
        print(f'{wallet.public_key}: {balance} SOL')
    await client.close()

asyncio.run(check_wallets())
"
```

## Safety and Risk Management

### ⚠️ Important Warnings

1. **Test First**: Always test with small amounts
2. **Monitor Costs**: Track API usage and SOL spending
3. **Backup Wallets**: Keep wallet files safe
4. **Network Fees**: Account for Solana transaction fees
5. **Market Risk**: Token prices can be volatile

### Recommended Limits

- **Max SOL per token**: 0.018 SOL (as configured)
- **Daily spending limit**: Monitor your total spending
- **API rate limits**: Respect Reddit and OpenAI limits

## Support

### Getting Help

1. **Check logs** for error messages
2. **Run test script** to verify configuration
3. **Check API status** for Reddit, OpenAI, Helius
4. **Verify wallet balances** and funding

### Common Commands

```bash
# Check bot status
systemctl status reddit-pump-bot

# View recent logs
journalctl -u reddit-pump-bot --since "1 hour ago"

# Restart bot
systemctl restart reddit-pump-bot

# Check wallet directory
ls -la wallets/

# Test configuration
python test_bot.py
```

## License

MIT License - feel free to use and modify!

## Disclaimer

This bot involves financial transactions on the Solana blockchain. Use at your own risk. The authors are not responsible for any financial losses.
