import { exec } from 'child_process';
import path from 'path';
import readline from 'readline';
import { fileURLToPath } from 'url';
import dotenv from 'dotenv';

// Get __dirname equivalent in ES modules
const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

// Load environment variables
dotenv.config({ path: path.join(__dirname, 'config', 'credentials.env') });

const rl = readline.createInterface({
  input: process.stdin,
  output: process.stdout
});

console.log('🚀 Reddit Pump Bot - URL Test Mode');
console.log('=====================================\n');
console.log('This will test the bot with a specific Reddit post URL');
console.log('The bot will:');
console.log('1. Extract metadata from the Reddit post');
console.log('2. Generate AI description');
console.log('3. Download and process the image');
console.log('4. Upload to IPFS');
console.log('5. Create token on PumpFun');
console.log('6. Buy 0.01668 SOL worth immediately');
console.log('');

rl.question('Enter Reddit post URL: ', (url) => {
  if (!url || !url.includes('reddit.com')) {
    console.log('❌ Invalid Reddit URL. Please provide a valid Reddit post URL.');
    rl.close();
    return;
  }

  console.log(`\n🔗 Testing with URL: ${url}`);
  console.log('🚀 Starting bot test...\n');

  // Run the bot with the URL as an environment variable
  const env = { ...process.env, TEST_REDDIT_URL: url };
  
  exec('npx tsx src/test-reddit-url.ts', { env }, (error, stdout, stderr) => {
    if (error) {
      console.error('❌ Test failed:', error);
      return;
    }
    
    if (stderr) {
      console.error('⚠️  Warnings:', stderr);
    }
    
    console.log('✅ Test completed!');
    console.log(stdout);
  });

  rl.close();
});
