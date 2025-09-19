import dotenv from 'dotenv';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

console.log('🔍 Debug Test');
console.log('============');

// Load environment variables
dotenv.config({ path: path.join(__dirname, 'config', 'credentials.env') });

console.log('Environment variables loaded:');
console.log('REDDIT_CLIENT_ID:', process.env.REDDIT_CLIENT_ID ? '✅ Set' : '❌ Missing');
console.log('OPENAI_API_KEY:', process.env.OPENAI_API_KEY ? '✅ Set' : '❌ Missing');
console.log('HELIUS_API_KEY:', process.env.HELIUS_API_KEY ? '✅ Set' : '❌ Missing');
console.log('PINATA_JWT:', process.env.PINATA_JWT ? '✅ Set' : '❌ Missing');
console.log('TEST_REDDIT_URL:', process.env.TEST_REDDIT_URL || '❌ Not set');

console.log('\n🔗 Test URL:');
console.log(process.env.TEST_REDDIT_URL || 'No URL provided');
