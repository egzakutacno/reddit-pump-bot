# 🚀 Reddit Pump Bot

A high-speed bot that monitors Reddit for trending posts, generates AI-powered token metadata, creates tokens on PumpFun, and immediately buys them to be the first buyer.

## ⚡ Key Features

- **Real-time Reddit Monitoring**: Fetches trending posts from r/news and r/worldnews
- **AI-Powered Metadata**: Uses OpenAI to generate engaging token descriptions
- **Instant Token Creation**: Creates tokens on PumpFun using your proven working code
- **Lightning-Fast Buying**: Immediately buys 0.01668 SOL worth of tokens after creation
- **Speed Optimizations**: Pre-generated wallets, fast RPC, parallel processing
- **IPFS Integration**: Uploads metadata and images to decentralized storage

## 🎯 Speed Strategy

This bot is optimized for **maximum speed** to be the first buyer:

1. **Pre-generated Wallets**: Creates 10 wallets upfront for instant use
2. **Fast RPC**: Uses Helius API for fastest Solana transactions
3. **Parallel Processing**: Overlaps token creation and buying preparation
4. **No Delays**: Zero artificial delays between creation and buying
5. **Proven Code**: Uses your exact working tokenService.ts and metadataGenerator.ts

## 🛠️ Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/egzakutacno/reddit-pump-bot.git
   cd reddit-pump-bot
   ```

2. **Install dependencies**:
   ```bash
   npm install
   ```

3. **Configure credentials**:
   - Copy `config/credentials.env` to `.env`
   - Update with your API keys if needed

4. **Run the bot**:
   ```bash
   npm run dev
   ```

## 📋 Prerequisites

- Node.js 18+
- Solana wallet with SOL for transactions
- Reddit API credentials
- OpenAI API key
- Helius API key
- Pinata IPFS credentials

## 🔧 Configuration

The bot uses your exact working configuration from the original PumpFun bot:

- **Token Creation**: Uses your proven `@pump-fun/pump-sdk` integration
- **Reddit Monitoring**: Uses your exact Reddit API logic
- **AI Generation**: Uses your OpenAI integration
- **Wallet Management**: Uses your exact wallet utilities

## 🚀 Usage

### Quick Start
```bash
npm run dev
```

### Test Mode
```bash
npm test
```

### Production Build
```bash
npm run build
npm start
```

## 📊 How It Works

1. **Reddit Monitoring**: Fetches trending posts from configured subreddits
2. **Content Filtering**: Filters posts by velocity and engagement
3. **AI Processing**: Generates token name, symbol, and description using OpenAI
4. **Image Processing**: Downloads and resizes images for token metadata
5. **IPFS Upload**: Uploads metadata and images to decentralized storage
6. **Token Creation**: Creates token on PumpFun using your working code
7. **Instant Buying**: Immediately buys 0.01668 SOL worth of tokens
8. **Speed Optimization**: Uses pre-generated wallets and fast RPC

## 💰 Trading Strategy

- **Total Budget**: 0.018 SOL per token (creation + buying)
- **Buy Amount**: 0.01668 SOL worth of tokens
- **Goal**: Be the first buyer after token creation
- **Speed Focus**: Optimized for maximum transaction speed

## 🔒 Security

- All credentials stored in environment variables
- Uses your proven, tested code from working bots
- No hardcoded private keys or sensitive data
- Secure wallet management with proper key handling

## 📁 Project Structure

```
reddit-pump-bot/
├── src/
│   ├── config/
│   │   └── botConfig.ts          # Bot configuration
│   ├── services/
│   │   ├── tokenService.ts       # Your exact PumpFun integration
│   │   └── metadataGenerator.ts  # Your exact Reddit + AI integration
│   ├── utils/
│   │   ├── wallet.ts            # Your exact wallet management
│   │   ├── logger.ts            # Your exact logging system
│   │   └── retry.ts             # Your exact retry logic
│   ├── types/
│   │   └── index.ts             # TypeScript interfaces
│   └── main.ts                  # Main bot orchestrator
├── config/
│   └── credentials.env          # Your API credentials
├── package.json
├── tsconfig.json
└── README.md
```

## ⚠️ Risk Warning

This bot is for educational purposes. Trading cryptocurrencies involves significant risk. Only use funds you can afford to lose.

## 📝 License

MIT License - see LICENSE file for details.

## 🤝 Support

This bot combines your two working projects:
- **PumpFun Bot**: Token creation and trading logic
- **Weed-Grass Bot**: Reddit monitoring and AI generation

All code is based on your proven, working implementations.