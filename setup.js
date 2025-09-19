import fs from 'fs';
import path from 'path';
import { exec } from 'child_process';
import { fileURLToPath } from 'url';

// Get __dirname equivalent in ES modules
const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

console.log('🚀 Setting up Reddit Pump Bot...\n');

// Check if .env exists, if not create it from credentials.env
const envPath = path.join(__dirname, '.env');
const credentialsPath = path.join(__dirname, 'config', 'credentials.env');

if (!fs.existsSync(envPath)) {
  if (fs.existsSync(credentialsPath)) {
    console.log('📋 Creating .env from credentials...');
    fs.copyFileSync(credentialsPath, envPath);
    console.log('✅ .env file created with your credentials');
  } else {
    console.log('⚠️  No credentials.env found, please create .env manually');
  }
} else {
  console.log('✅ .env file already exists');
}

// Check if node_modules exists
if (!fs.existsSync(path.join(__dirname, 'node_modules'))) {
  console.log('📦 Installing dependencies...');
  exec('npm install', (error, stdout, stderr) => {
    if (error) {
      console.error('❌ Failed to install dependencies:', error);
      return;
    }
    console.log('✅ Dependencies installed');
    console.log('\n🎉 Setup complete!');
    console.log('\nTo run the bot:');
    console.log('  npm run dev');
    console.log('\nTo test the bot:');
    console.log('  npm test');
  });
} else {
  console.log('✅ Dependencies already installed');
  console.log('\n🎉 Setup complete!');
  console.log('\nTo run the bot:');
  console.log('  npm run dev');
  console.log('\nTo test the bot:');
  console.log('  npm test');
}
