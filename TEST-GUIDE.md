# 🧪 Reddit Pump Bot - URL Testing Guide

## Quick Test with Reddit URL

This allows you to test the bot with any Reddit post URL instead of waiting for the monitoring system.

### 🚀 How to Use

1. **Run the test script**:
   ```bash
   npm run test-url
   ```

2. **Paste a Reddit post URL** when prompted:
   ```
   Enter Reddit post URL: https://www.reddit.com/r/worldnews/comments/example-post/
   ```

3. **Watch the bot work**:
   - Extracts metadata from the Reddit post
   - Generates AI description using OpenAI
   - Downloads and processes the image
   - Uploads everything to IPFS
   - Creates token on PumpFun
   - Immediately buys 0.01668 SOL worth

### 📋 What the Test Does

1. **Reddit Data Extraction**: Fetches post title, content, subreddit, and image
2. **AI Processing**: Generates engaging token description using OpenAI
3. **Image Processing**: Downloads, resizes, and uploads image to IPFS
4. **Metadata Creation**: Creates complete token metadata
5. **Token Creation**: Uses your exact PumpFun integration
6. **Instant Buying**: Immediately buys tokens to be first buyer

### 🔗 Example Reddit URLs to Test

Try these types of Reddit posts:
- News articles with images
- Trending posts from r/news or r/worldnews
- Posts with high engagement
- Posts with clear, descriptive titles

### ⚠️ Important Notes

- **Wallet Balance**: Make sure you have at least 0.02 SOL in your wallet
- **Test Mode**: This creates real tokens and spends real SOL
- **Speed**: This tests the exact same speed optimizations as the main bot
- **Credentials**: Uses your configured API keys

### 🎯 Perfect for Testing

- **Functionality**: Test all bot components with specific content
- **Speed**: Verify the instant buying works correctly
- **Integration**: Ensure all services work together
- **Debugging**: See exactly what happens with specific Reddit posts

### 📊 Expected Output

```
🚀 Reddit Pump Bot - URL Test Mode
=====================================

Enter Reddit post URL: [paste URL here]

🔗 Testing with URL: [your URL]
🚀 Starting bot test...

[Cycle #1] INFO: Connected to Solana: https://mainnet.helius-rpc.com/...
[Cycle #1] INFO: Extracting data from Reddit URL: [your URL]
[Cycle #1] SUCCESS: Reddit post found: "Breaking News Title" from r/worldnews
[Cycle #1] INFO: Image URL: https://i.redd.it/example.jpg
[Cycle #1] INFO: Generating AI description for: "Breaking News Title"
[Cycle #1] SUCCESS: Generated metadata: Breaking News Title (BNT)
[Cycle #1] INFO: AI Description: Breaking: Major development announced
[Cycle #1] SUCCESS: Image uploaded to IPFS: QmExample...
[Cycle #1] SUCCESS: Metadata uploaded to IPFS: QmExample...
[Cycle #1] INFO: Using wallet: 1A2B...3C4D (https://solscan.io/account/...)
[Cycle #1] INFO: Wallet balance: 0.5000 SOL
[Cycle #1] INFO: Creating token on PumpFun...
[Cycle #1] SUCCESS: Token created! Signature: 5XyZ... (https://solscan.io/tx/...)
[Cycle #1] SUCCESS: Token address: 7M8N... (https://solscan.io/token/...)
[Cycle #1] SUCCESS: Pump.fun URL: https://pump.fun/7M8N...
[Cycle #1] INFO: 🚀 IMMEDIATELY buying 0.01668 SOL worth of tokens...
[Cycle #1] SUCCESS: 🎯 BUY SUCCESSFUL! Signature: 9AbC... (https://solscan.io/tx/...)
[Cycle #1] SUCCESS: Bought 0.01668 SOL worth of BNT tokens
[Cycle #1] PROFIT: Test completed! Spent: 0.018000 SOL
[Cycle #1] PROFIT: Remaining balance: 0.482000 SOL
```

### 🛠️ Troubleshooting

- **"No image found"**: Try a different Reddit post with an image
- **"Insufficient balance"**: Fund your wallet with more SOL
- **"API errors"**: Check your credentials in `config/credentials.env`
- **"Network errors"**: Check your internet connection and RPC endpoint

This test mode gives you complete control over what content the bot processes, making it perfect for testing and debugging!
