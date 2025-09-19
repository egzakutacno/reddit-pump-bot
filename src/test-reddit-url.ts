import { Connection, Keypair } from '@solana/web3.js';
import axios from 'axios';
import { botConfig } from './config/botConfig.js';
import { createToken, buyTokens } from './services/tokenService.js';
import { createWallet, saveWallet, getBalance } from './utils/wallet.js';
import logger from './utils/logger.js';
import { withTransactionRetry } from './utils/retry.js';
import OpenAI from 'openai';
import { PinataSDK } from 'pinata';
import fs from 'node:fs';
import path from 'node:path';

// Initialize services
const openai = new OpenAI({
  apiKey: process.env.OPENAI_API_KEY,
});

const pinata = new PinataSDK({
  pinataJwt: process.env.PINATA_JWT || '',
  pinataGateway: process.env.PINATA_GATEWAY,
});

// Token constraints
const MAX_TOKEN_NAME_LENGTH = 32;
const MAX_TOKEN_SYMBOL_LENGTH = 10;

/**
 * Extracts Reddit post data from URL
 */
async function extractRedditPostData(url: string): Promise<any> {
  try {
    // Convert Reddit URL to JSON API format
    const jsonUrl = url.replace(/\/$/, '') + '.json';
    
    logger.info(`Fetching Reddit post data from: ${jsonUrl}`);
    
    const response = await axios.get(jsonUrl, {
      headers: {
        'User-Agent': 'reddit-nft-bot/1.0.0 by KeyEnvironmental5344',
      },
      timeout: 15000,
    });

    if (response.data && response.data[0] && response.data[0].data && response.data[0].data.children[0]) {
      return response.data[0].data.children[0];
    }
    
    throw new Error('Invalid Reddit post data structure');
  } catch (error) {
    logger.error('Failed to fetch Reddit post:', error);
    throw error;
  }
}

/**
 * Extracts image URL from Reddit post
 */
function extractImageUrl(post: any): string | null {
  const data = post.data;
  
  // Try preview images first (highest quality)
  if (data.preview?.images?.[0]?.source?.url) {
    let imageUrl = data.preview.images[0].source.url.replace(/&amp;/g, '&');
    
    // Try to get the highest resolution version
    if (data.preview.images[0].resolutions && data.preview.images[0].resolutions.length > 0) {
      const highestRes = data.preview.images[0].resolutions[data.preview.images[0].resolutions.length - 1];
      if (highestRes.url) {
        imageUrl = highestRes.url.replace(/&amp;/g, '&');
      }
    }
    
    return imageUrl;
  }
  
  // Try URL if it's a direct image
  if (data.url && 
      (data.url.includes('i.redd.it') || 
       data.url.includes('imgur.com') ||
       data.url.includes('redd.it') ||
       data.url.match(/\.(jpg|jpeg|png|gif|webp)$/i))) {
    return data.url;
  }
  
  // Try thumbnail
  if (data.thumbnail && 
      data.thumbnail !== 'self' && 
      data.thumbnail !== 'default' &&
      data.thumbnail.startsWith('http') &&
      !data.thumbnail.includes('redditstatic.com')) {
    return data.thumbnail;
  }
  
  return null;
}

/**
 * Cleans up Reddit title for token name
 */
function cleanTitleForTokenName(title: string): string {
  return title
    .replace(/[^\w\s-]/g, '') // Remove special characters except spaces and hyphens
    .replace(/\s+/g, ' ') // Replace multiple spaces with single space
    .trim()
    .substring(0, MAX_TOKEN_NAME_LENGTH);
}

/**
 * Generates token symbol from title
 */
function generateSymbolFromTitle(title: string): string {
  const words = title.split(' ').filter(word => word.length > 0);
  let symbol = '';
  
  // Take first letter of each word, up to MAX_TOKEN_SYMBOL_LENGTH
  for (const word of words) {
    if (symbol.length >= MAX_TOKEN_SYMBOL_LENGTH) break;
    symbol += word[0].toUpperCase();
  }
  
  // If we don't have enough characters, add more from the first word
  if (symbol.length < 2 && words[0]) {
    const firstWord = words[0].replace(/[^a-zA-Z0-9]/g, '');
    symbol = firstWord.substring(0, MAX_TOKEN_SYMBOL_LENGTH).toUpperCase();
  }
  
  return symbol || 'NEWS';
}

/**
 * Generates AI description from Reddit post
 */
async function generateDescriptionFromPost(post: any): Promise<string> {
  try {
    const title = post.data.title;
    const selftext = post.data.selftext || '';
    const subreddit = post.data.subreddit;
    
    const prompt = `Based on this Reddit news post, create a short, engaging description (max 100 characters) for a token:

Title: "${title}"
Subreddit: r/${subreddit}
Content: "${selftext.substring(0, 500)}"

Create a concise, news-focused description that captures the essence of this story. Make it engaging and suitable for a cryptocurrency token. Keep it under 100 characters.

Examples of good descriptions:
- "Breaking: Major tech breakthrough announced"
- "Global market update: Economic indicators shift"
- "Health alert: New research findings released"
- "Political development: Policy changes ahead"

Description:`;

    const response = await openai.chat.completions.create({
      model: 'gpt-3.5-turbo',
      messages: [{ role: 'user', content: prompt }],
      max_tokens: 50,
      temperature: 0.7,
    });

    const description = response.choices[0]?.message?.content?.trim() || `Breaking news: ${title}`;
    return description.substring(0, 100);
  } catch (error) {
    logger.warning('Failed to generate description with OpenAI:', error);
    return `Breaking news: ${post.data.title}`;
  }
}

/**
 * Downloads and uploads image to IPFS
 */
async function processAndUploadImage(imageUrl: string, tokenSymbol: string): Promise<string> {
  try {
    logger.info(`Downloading image from: ${imageUrl}`);
    
    // Download the image
    const imageResponse = await axios.get(imageUrl, { 
      responseType: 'arraybuffer',
      timeout: 30000,
      headers: {
        'User-Agent': 'PumpFunBot/1.0',
      }
    });
    const imageBuffer = Buffer.from(imageResponse.data);

    // Save image locally for viewing
    const tempDir = path.join(process.cwd(), 'temp');
    if (!fs.existsSync(tempDir)) {
      fs.mkdirSync(tempDir, { recursive: true });
    }
    
    const timestamp = Date.now();
    const localImagePath = path.join(tempDir, `${tokenSymbol.toLowerCase()}-${timestamp}.png`);
    fs.writeFileSync(localImagePath, imageBuffer);
    logger.info(`Image saved locally: ${localImagePath}`);

    // Create a File object for the image
    const imageFile = new File([new Uint8Array(imageBuffer)], `${tokenSymbol.toLowerCase()}.png`, {
      type: 'image/png',
    });

    // Upload the image to IPFS
    const imageUploadResult = await pinata.upload.public.file(imageFile);
    const httpsImageUrl = `https://${process.env.PINATA_GATEWAY}/ipfs/${imageUploadResult.cid}`;
    logger.success(`Image uploaded to IPFS: ${imageUploadResult.cid}`);

    return httpsImageUrl;
  } catch (error) {
    logger.error('Error processing image:', error);
    throw error;
  }
}

/**
 * Main test function
 */
async function testWithRedditUrl(url: string): Promise<void> {
  try {
    logger.startCycle();
    
    // Initialize connection
    const connection = new Connection(botConfig.connection.rpcUrl, botConfig.connection.commitment);
    logger.info(`Connected to Solana: ${botConfig.connection.rpcUrl}`);

    // Extract Reddit post data
    logger.info(`Extracting data from Reddit URL: ${url}`);
    const post = await extractRedditPostData(url);
    
    if (!post || !post.data) {
      throw new Error('Failed to extract Reddit post data');
    }

    logger.success(`Reddit post found: "${post.data.title}" from r/${post.data.subreddit}`);

    // Extract image URL
    const imageUrl = extractImageUrl(post);
    if (!imageUrl) {
      throw new Error('No image found in Reddit post');
    }
    
    logger.info(`Image URL: ${imageUrl}`);

    // Generate token metadata
    const cleanedTitle = cleanTitleForTokenName(post.data.title);
    const symbol = generateSymbolFromTitle(cleanedTitle);
    
    logger.info(`Generating AI description for: "${cleanedTitle}"`);
    const description = await generateDescriptionFromPost(post);
    
    const metadata = {
      name: cleanedTitle,
      symbol: symbol,
      description: description,
      twitter: `https://x.com/news`,
      website: `https://www.reddit.com/r/${post.data.subreddit}`,
      telegram: `https://t.me/news`,
    };

    logger.success(`Generated metadata: ${metadata.name} (${metadata.symbol})`);
    logger.info(`AI Description: ${metadata.description}`);

    // Process and upload image
    const ipfsImageUrl = await processAndUploadImage(imageUrl, metadata.symbol);

    // Create complete metadata with image
    const completeMetadata = {
      ...metadata,
      image: ipfsImageUrl,
      showName: true,
      createdOn: 'https://pump.fun',
    };

    // Upload metadata to IPFS
    const metadataUploadResult = await pinata.upload.public.json(completeMetadata);
    const metadataUri = `https://${process.env.PINATA_GATEWAY}/ipfs/${metadataUploadResult.cid}`;
    logger.success(`Metadata uploaded to IPFS: ${metadataUploadResult.cid}`);

    // Create wallet
    const wallet = createWallet();
    logger.info(`Using wallet: ${logger.formatWallet(wallet.publicKey)}`);

    // Check wallet balance
    const balance = await getBalance(connection, wallet.publicKey);
    logger.info(`Wallet balance: ${balance.toFixed(4)} SOL`);

    if (balance < 0.02) {
      logger.warning('Insufficient balance for token creation and buying. Need at least 0.02 SOL');
      logger.info('Please fund the wallet and try again');
      return;
    }

    // Create token on PumpFun
    logger.info('Creating token on PumpFun...');
    const mint = createWallet(); // Create new mint keypair
    const createSignature = await withTransactionRetry(
      () => createToken(connection, wallet, mint, metadata.name, metadata.symbol, metadataUri),
      'Token creation'
    );
    
    logger.success(`Token created! Signature: ${logger.formatTx(createSignature)}`);
    logger.success(`Token address: ${logger.formatToken(mint.publicKey)}`);
    logger.success(`Pump.fun URL: https://pump.fun/${mint.publicKey.toBase58()}`);

    // IMMEDIATELY buy tokens
    logger.info('🚀 IMMEDIATELY buying 0.01668 SOL worth of tokens...');
    const buyAmount = 0.01668;
    
    const buySignature = await withTransactionRetry(
      () => buyTokens(connection, wallet, mint.publicKey.toBase58(), buyAmount),
      'Token purchase'
    );
    
    logger.success(`🎯 BUY SUCCESSFUL! Signature: ${logger.formatTx(buySignature)}`);
    logger.success(`Bought ${buyAmount} SOL worth of ${metadata.symbol} tokens`);

    // Calculate final balance
    const finalBalance = await getBalance(connection, wallet.publicKey);
    const spent = balance - finalBalance;
    
    logger.profit(`Test completed! Spent: ${spent.toFixed(6)} SOL`);
    logger.profit(`Remaining balance: ${finalBalance.toFixed(6)} SOL`);

  } catch (error) {
    logger.error('Test failed:', error);
    throw error;
  } finally {
    logger.endCycle();
  }
}

// Main execution
async function main(): Promise<void> {
  const testUrl = process.env.TEST_REDDIT_URL;
  
  if (!testUrl) {
    logger.error('No TEST_REDDIT_URL provided. Please run: node test-reddit-url.js');
    process.exit(1);
  }

  try {
    await testWithRedditUrl(testUrl);
  } catch (error) {
    logger.error('Test execution failed:', error);
    process.exit(1);
  }
}

// Run the test
if (import.meta.url === `file://${process.argv[1]}`) {
  main().catch((error) => {
    logger.error('Unhandled error:', error);
    process.exit(1);
  });
}

export { testWithRedditUrl };
