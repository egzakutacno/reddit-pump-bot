import { Connection, Keypair } from '@solana/web3.js';
import { botConfig } from './config/botConfig.js';
import { generateTokenMetadata, generateTokenImage, uploadToIPFS } from './services/metadataGenerator.js';
import { createToken, buyTokens } from './services/tokenService.js';
import { createWallet, saveWallet, getBalance, transferSol } from './utils/wallet.js';
import logger from './utils/logger.js';
import { withTransactionRetry } from './utils/retry.js';

// Speed optimization: Pre-generate wallets for instant token creation
const PRE_GENERATED_WALLETS: Keypair[] = [];
const WALLET_POOL_SIZE = 10;

/**
 * Pre-generates wallets for instant token creation
 */
async function preGenerateWallets(): Promise<void> {
  logger.info(`Pre-generating ${WALLET_POOL_SIZE} wallets for speed optimization...`);
  
  for (let i = 0; i < WALLET_POOL_SIZE; i++) {
    const wallet = createWallet();
    PRE_GENERATED_WALLETS.push(wallet);
    saveWallet(wallet, `pre-generated-${Date.now()}-${i}.json`);
  }
  
  logger.success(`Pre-generated ${PRE_GENERATED_WALLETS.length} wallets`);
}

/**
 * Gets a pre-generated wallet from the pool
 */
function getPreGeneratedWallet(): Keypair {
  if (PRE_GENERATED_WALLETS.length === 0) {
    logger.warning('No pre-generated wallets available, creating new one');
    return createWallet();
  }
  
  return PRE_GENERATED_WALLETS.pop()!;
}

/**
 * Main bot execution function
 */
async function runBot(): Promise<void> {
  try {
    logger.startCycle();
    
    // Initialize connection
    const connection = new Connection(botConfig.connection.rpcUrl, botConfig.connection.commitment);
    logger.info(`Connected to Solana: ${botConfig.connection.rpcUrl}`);

    // Pre-generate wallets for speed
    await preGenerateWallets();

    // Get a pre-generated wallet for this cycle
    const wallet = getPreGeneratedWallet();
    logger.info(`Using wallet: ${logger.formatWallet(wallet.publicKey)}`);

    // Check wallet balance
    const balance = await getBalance(connection, wallet.publicKey);
    logger.info(`Wallet balance: ${balance.toFixed(4)} SOL`);

    if (balance < 0.02) {
      logger.warning('Insufficient balance for token creation and buying. Need at least 0.02 SOL');
      return;
    }

    // Generate token metadata from Reddit
    logger.info('Generating token metadata from Reddit posts...');
    const metadata = await generateTokenMetadata();
    logger.success(`Generated metadata: ${metadata.name} (${metadata.symbol})`);

    // Generate and upload image
    logger.info('Fetching and uploading image...');
    const imageUrl = await generateTokenImage(metadata.name, metadata.symbol);
    
    // Upload metadata to IPFS
    const metadataUri = await uploadToIPFS(metadata, imageUrl);
    logger.success(`Metadata uploaded to IPFS: ${metadataUri}`);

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

    // IMMEDIATELY buy tokens (this is the critical speed part)
    logger.info('🚀 IMMEDIATELY buying 0.01668 SOL worth of tokens...');
    const buyAmount = 0.01668; // Your specified amount
    
    const buySignature = await withTransactionRetry(
      () => buyTokens(connection, wallet, mint.publicKey.toBase58(), buyAmount),
      'Token purchase'
    );
    
    logger.success(`🎯 BUY SUCCESSFUL! Signature: ${logger.formatTx(buySignature)}`);
    logger.success(`Bought ${buyAmount} SOL worth of ${metadata.symbol} tokens`);

    // Calculate final balance
    const finalBalance = await getBalance(connection, wallet.publicKey);
    const spent = balance - finalBalance;
    
    logger.profit(`Cycle completed! Spent: ${spent.toFixed(6)} SOL`);
    logger.profit(`Remaining balance: ${finalBalance.toFixed(6)} SOL`);

  } catch (error) {
    logger.error('Bot execution failed:', error);
    throw error;
  } finally {
    logger.endCycle();
  }
}

/**
 * Main entry point
 */
async function main(): Promise<void> {
  try {
    logger.info('🚀 Starting Reddit Pump Bot...');
    logger.info('This bot will:');
    logger.info('1. Monitor Reddit for trending posts');
    logger.info('2. Generate AI-powered token metadata');
    logger.info('3. Create tokens on PumpFun');
    logger.info('4. IMMEDIATELY buy 0.01668 SOL worth');
    logger.info('5. Optimize for speed to be first buyer');
    
    await runBot();
    
  } catch (error) {
    logger.error('Fatal error:', error);
    process.exit(1);
  }
}

// Run the bot
if (require.main === module) {
  main().catch((error) => {
    logger.error('Unhandled error:', error);
    process.exit(1);
  });
}

export { runBot, main };

