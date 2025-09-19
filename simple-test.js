import dotenv from 'dotenv';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

// Load environment variables
dotenv.config({ path: path.join(__dirname, 'config', 'credentials.env') });

console.log('🚀 Simple Reddit Test');
console.log('====================');

const testUrl = process.env.TEST_REDDIT_URL || 'https://www.reddit.com/r/gorillaz/comments/1njrhbx/gorillaz_together_for_palestine/';

console.log(`Testing with URL: ${testUrl}`);

try {
  // Test Reddit API call
  const axios = (await import('axios')).default;
  
  console.log('📡 Fetching Reddit post...');
  const jsonUrl = testUrl.replace(/\/$/, '') + '.json';
  console.log(`JSON URL: ${jsonUrl}`);
  
  const response = await axios.get(jsonUrl, {
    headers: {
      'User-Agent': 'reddit-nft-bot/1.0.0 by KeyEnvironmental5344',
    },
    timeout: 15000,
  });

  if (response.data && response.data[0] && response.data[0].data && response.data[0].data.children[0]) {
    const post = response.data[0].data.children[0];
    console.log('✅ Reddit post found!');
    console.log(`Title: ${post.data.title}`);
    console.log(`Subreddit: r/${post.data.subreddit}`);
    console.log(`Score: ${post.data.score}`);
    console.log(`Comments: ${post.data.num_comments}`);
    
    // Check for image
    if (post.data.preview?.images?.[0]?.source?.url) {
      console.log('✅ Image found!');
      console.log(`Image URL: ${post.data.preview.images[0].source.url}`);
    } else {
      console.log('❌ No image found in this post');
    }
  } else {
    console.log('❌ Invalid Reddit post data structure');
  }
  
} catch (error) {
  console.error('❌ Error:', error.message);
}
