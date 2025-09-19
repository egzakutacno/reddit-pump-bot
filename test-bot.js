import { exec } from 'child_process';
import path from 'path';
import { fileURLToPath } from 'url';
import dotenv from 'dotenv';

// Get __dirname equivalent in ES modules
const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

console.log('🚀 Testing Reddit Pump Bot...\n');

// Load environment variables from credentials file
dotenv.config({ path: path.join(__dirname, 'config', 'credentials.env') });

// Test the bot
exec('npx tsx src/main.ts', (error, stdout, stderr) => {
  if (error) {
    console.error('❌ Test failed:', error);
    return;
  }
  
  if (stderr) {
    console.error('⚠️  Warnings:', stderr);
  }
  
  console.log('✅ Test output:');
  console.log(stdout);
});
