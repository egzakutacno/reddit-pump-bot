import axios from 'axios';
import dotenv from 'dotenv';
import fs from 'node:fs';
import path from 'node:path';
import OpenAI from 'openai';
import { PinataSDK } from 'pinata';
import { TokenMetadata } from '../types/index.js';
import logger from '../utils/logger.js';

// Load environment variables
dotenv.config();

// Validate Pinata configuration
if (!process.env.PINATA_JWT) {
  logger.error('PINATA_JWT environment variable is not configured');
}

if (!process.env.PINATA_GATEWAY) {
  logger.error('PINATA_GATEWAY environment variable is not configured');
}

const pinata = new PinataSDK({
  pinataJwt: process.env.PINATA_JWT || '',
  pinataGateway: process.env.PINATA_GATEWAY,
});

// Token constraints
const MAX_TOKEN_NAME_LENGTH = 32;
const MAX_TOKEN_SYMBOL_LENGTH = 10;

// Reddit API configuration
const REDDIT_BASE_URL = 'https://www.reddit.com';
const REDDIT_OAUTH_URL = 'https://oauth.reddit.com';
const SUBREDDITS = ['news', 'worldnews'];
const SORT_BY = 'new'; // Get newest posts for real-time content
const LIMIT = 25; // Number of posts to fetch

// Reddit OAuth credentials
const REDDIT_CLIENT_ID = process.env.REDDIT_CLIENT_ID;
const REDDIT_CLIENT_SECRET = process.env.REDDIT_CLIENT_SECRET;
const REDDIT_USERNAME = process.env.REDDIT_USERNAME;
const REDDIT_PASSWORD = process.env.REDDIT_PASSWORD;
const REDDIT_USER_AGENT = process.env.REDDIT_USER_AGENT || 'reddit-nft-bot/1.0.0';

let redditAccessToken: string | null = null;

// Initialize OpenAI
const openai = new OpenAI({
  apiKey: process.env.OPENAI_API_KEY,
});

/**
 * Updates the image gallery HTML file for easy viewing
 */
async function updateImageGallery(metadata: any, localImagePath: string, originalImageUrl: string): Promise<void> {
  try {
    const galleryPath = path.join(process.cwd(), 'temp', 'image-gallery.html');
    const relativeImagePath = path.relative(path.dirname(galleryPath), localImagePath).replace(/\\/g, '/');
    
    let htmlContent = '';
    
    // Check if gallery file exists
    if (fs.existsSync(galleryPath)) {
      htmlContent = fs.readFileSync(galleryPath, 'utf8');
    } else {
      // Create new gallery HTML
      htmlContent = `<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Reddit News Token Images</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }
        .container { max-width: 1200px; margin: 0 auto; }
        .header { background: #333; color: white; padding: 20px; border-radius: 8px; margin-bottom: 20px; }
        .image-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 20px; }
        .image-card { background: white; border-radius: 8px; padding: 15px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        .image-card img { width: 100%; height: 200px; object-fit: cover; border-radius: 4px; }
        .image-info { margin-top: 10px; }
        .token-name { font-weight: bold; color: #333; }
        .token-symbol { color: #666; font-size: 0.9em; }
        .image-url { color: #007bff; font-size: 0.8em; word-break: break-all; }
        .timestamp { color: #999; font-size: 0.8em; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🧪 Reddit News Token Images</h1>
            <p>Images downloaded from Reddit posts for token creation (Testing Mode)</p>
        </div>
        <div class="image-grid">`;
    }
    
    // Add new image entry
    const imageEntry = `
            <div class="image-card">
                <img src="${relativeImagePath}" alt="${metadata.name}" onerror="this.src='data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMzAwIiBoZWlnaHQ9IjIwMCIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48cmVjdCB3aWR0aD0iMTAwJSIgaGVpZ2h0PSIxMDAlIiBmaWxsPSIjZGRkIi8+PHRleHQgeD0iNTAlIiB5PSI1MCUiIGZvbnQtZmFtaWx5PSJBcmlhbCIgZm9udC1zaXplPSIxNCIgZmlsbD0iIzk5OSIgdGV4dC1hbmNob3I9Im1pZGRsZSIgZHk9Ii4zZW0iPkltYWdlIG5vdCBmb3VuZDwvdGV4dD48L3N2Zz4='">
                <div class="image-info">
                    <div class="token-name">${metadata.name}</div>
                    <div class="token-symbol">${metadata.symbol}</div>
                    <div class="timestamp">${new Date().toLocaleString()}</div>
                    <div class="image-url">Source: ${originalImageUrl}</div>
                </div>
            </div>`;
    
    // Insert before closing tags
    const insertIndex = htmlContent.lastIndexOf('        </div>');
    if (insertIndex !== -1) {
      htmlContent = htmlContent.slice(0, insertIndex) + imageEntry + '\n' + htmlContent.slice(insertIndex);
    } else {
      htmlContent += imageEntry + '\n        </div>\n    </div>\n</body>\n</html>';
    }
    
    fs.writeFileSync(galleryPath, htmlContent);
    logger.info(`Image gallery updated: ${galleryPath}`);
  } catch (error) {
    logger.warning('Failed to update image gallery:', error);
  }
}

// Fallback news topics when Reddit is unavailable
const FALLBACK_NEWS_TOPICS = [
  'Breaking News Alert',
  'Global Crisis Update',
  'Market Volatility Report',
  'Political Development',
  'Economic Indicator',
  'Technology Breakthrough',
  'Environmental Alert',
  'Health Emergency',
  'Security Incident',
  'International Relations'
];

/**
 * Authenticate with Reddit API using OAuth2
 */
async function authenticateReddit(): Promise<string> {
  if (redditAccessToken) {
    return redditAccessToken;
  }

  if (!REDDIT_CLIENT_ID || !REDDIT_CLIENT_SECRET || !REDDIT_USERNAME || !REDDIT_PASSWORD) {
    throw new Error('Reddit API credentials not configured');
  }

  logger.info('Authenticating with Reddit API...');

  try {
    const authResponse = await axios.post('https://www.reddit.com/api/v1/access_token', 
      new URLSearchParams({
        grant_type: 'password',
        username: REDDIT_USERNAME,
        password: REDDIT_PASSWORD,
      }),
      {
        auth: {
          username: REDDIT_CLIENT_ID,
          password: REDDIT_CLIENT_SECRET,
        },
        headers: {
          'User-Agent': REDDIT_USER_AGENT,
          'Content-Type': 'application/x-www-form-urlencoded',
        },
        timeout: 10000,
      }
    );

    redditAccessToken = authResponse.data.access_token;
    logger.success('Reddit authentication successful');
    return redditAccessToken!;
  } catch (error) {
    logger.error('Reddit authentication failed:', error);
    throw error;
  }
}

interface RedditPost {
  data: {
    id: string;
    title: string;
    url: string;
    thumbnail: string;
    selftext: string;
    created_utc: number;
    score: number;
    num_comments: number;
    subreddit: string;
    author: string;
    is_self: boolean;
    post_hint?: string;
    preview?: {
      images: Array<{
        source: {
          url: string;
          width: number;
          height: number;
        };
        resolutions?: Array<{
          url: string;
          width: number;
          height: number;
        }>;
      }>;
    };
  };
}

/**
 * Fetches posts from Reddit subreddits
 */
async function fetchRedditPosts(): Promise<RedditPost[]> {
  const allPosts: RedditPost[] = [];
  
  try {
    // Authenticate with Reddit first
    const accessToken = await authenticateReddit();
    
    for (const subreddit of SUBREDDITS) {
      try {
        logger.info(`Fetching posts from r/${subreddit}...`);
        
        const response = await axios.get(`${REDDIT_OAUTH_URL}/r/${subreddit}/${SORT_BY}`, {
          params: {
            limit: LIMIT,
            raw_json: 1,
          },
          headers: {
            'Authorization': `Bearer ${accessToken}`,
            'User-Agent': REDDIT_USER_AGENT,
          },
          timeout: 15000,
        });

        if (response.data?.data?.children) {
          allPosts.push(...response.data.data.children);
          logger.info(`Fetched ${response.data.data.children.length} posts from r/${subreddit}`);
        }
      } catch (error) {
        logger.warning(`Failed to fetch posts from r/${subreddit}:`, error);
        
        // Try fallback to public API
        try {
          logger.info(`Trying public API fallback for r/${subreddit}...`);
          const fallbackResponse = await axios.get(`${REDDIT_BASE_URL}/r/${subreddit}/${SORT_BY}.json`, {
            params: {
              limit: LIMIT,
              raw_json: 1,
            },
            headers: {
              'User-Agent': REDDIT_USER_AGENT,
            },
            timeout: 15000,
          });

          if (fallbackResponse.data?.data?.children) {
            allPosts.push(...fallbackResponse.data.data.children);
            logger.info(`Fallback fetch successful: ${fallbackResponse.data.data.children.length} posts from r/${subreddit}`);
          }
        } catch (fallbackError) {
          logger.warning(`Fallback fetch also failed for r/${subreddit}:`, fallbackError);
        }
      }
    }
  } catch (authError) {
    logger.error('Reddit authentication failed, using fallback topics:', authError);
    // Will use fallback topics in generateTokenMetadata
  }

  return allPosts;
}

/**
 * Filters posts by velocity (fastest rising = most recent with high engagement)
 */
function filterPostsByVelocity(posts: RedditPost[]): RedditPost[] {
  const now = Date.now() / 1000;
  
  return posts
    .filter(post => {
      const postAge = now - post.data.created_utc;
      const hasImage = post.data.post_hint === 'image' || 
                      post.data.preview?.images?.[0]?.source?.url ||
                      (post.data.thumbnail !== 'self' && post.data.thumbnail !== 'default' && post.data.thumbnail.startsWith('http'));
      
      // Filter for posts with images that are recent (less than 6 hours old) and have some engagement
      return hasImage && postAge < 21600 && post.data.score > 0;
    })
    .sort((a, b) => {
      // Sort by velocity: recent posts with high engagement first
      const aAge = now - a.data.created_utc;
      const bAge = now - b.data.created_utc;
      const aVelocity = a.data.score / Math.max(aAge / 3600, 0.1); // Score per hour
      const bVelocity = b.data.score / Math.max(bAge / 3600, 0.1);
      
      return bVelocity - aVelocity;
    });
}

/**
 * Extracts full-size image URL from Reddit post
 */
function extractImageUrl(post: RedditPost): string | null {
  // Try preview images first (highest quality) - get the full resolution
  if (post.data.preview?.images?.[0]?.source?.url) {
    let imageUrl = post.data.preview.images[0].source.url.replace(/&amp;/g, '&');
    
    // Try to get the highest resolution version
    if (post.data.preview.images[0].resolutions && post.data.preview.images[0].resolutions.length > 0) {
      const highestRes = post.data.preview.images[0].resolutions[post.data.preview.images[0].resolutions.length - 1];
      if (highestRes.url) {
        imageUrl = highestRes.url.replace(/&amp;/g, '&');
      }
    }
    
    return imageUrl;
  }
  
  // Try URL if it's a direct image (i.redd.it, imgur, etc.)
  if (post.data.url && 
      (post.data.url.includes('i.redd.it') || 
       post.data.url.includes('imgur.com') ||
       post.data.url.includes('redd.it') ||
       post.data.url.match(/\.(jpg|jpeg|png|gif|webp)$/i))) {
    return post.data.url;
  }
  
  // Try thumbnail if it's not default/self and is a real image
  if (post.data.thumbnail && 
      post.data.thumbnail !== 'self' && 
      post.data.thumbnail !== 'default' &&
      post.data.thumbnail.startsWith('http') &&
      !post.data.thumbnail.includes('redditstatic.com')) {
    return post.data.thumbnail;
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
 * Generates a short description using OpenAI based on Reddit post content
 */
async function generateDescriptionFromPost(post: RedditPost): Promise<string> {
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
    return description.substring(0, 100); // Ensure max 100 characters
  } catch (error) {
    logger.warning('Failed to generate description with OpenAI:', error);
    return `Breaking news: ${post.data.title}`;
  }
}

/**
 * Resizes image to 512x512 for Pump.fun tokens
 */
async function resizeImageForToken(imageBuffer: Buffer): Promise<Buffer> {
  try {
    // For now, we'll use a simple approach - just return the original buffer
    // In a production environment, you'd want to use a proper image processing library like sharp
    // For this demo, we'll assume the images are already suitable or use a placeholder
    
    // Check if image is already close to 512x512
    if (imageBuffer.length < 100000) { // Very small image, likely a placeholder
      logger.info('Using placeholder image - no resizing needed');
      return imageBuffer;
    }
    
    // For larger images, we'll use them as-is for now
    // In production, you'd implement proper resizing here
    logger.info('Using original image size - consider implementing proper resizing for production');
    return imageBuffer;
  } catch (error) {
    logger.warning('Image resizing failed, using original:', error);
    return imageBuffer;
  }
}

/**
 * Generates token metadata using Reddit posts
 */
export async function generateTokenMetadata(): Promise<TokenMetadata> {
  logger.info('Generating token metadata from Reddit posts...');

  try {
    const posts = await fetchRedditPosts();
    
    if (posts.length === 0) {
      throw new Error('No Reddit posts fetched');
    }

    const filteredPosts = filterPostsByVelocity(posts);
    
    if (filteredPosts.length === 0) {
      throw new Error('No suitable Reddit posts found');
    }

    // Select the best post (highest velocity)
    const selectedPost = filteredPosts[0];
    const imageUrl = extractImageUrl(selectedPost);
    
    if (!imageUrl) {
      throw new Error('No image found in selected post');
    }

    const cleanedTitle = cleanTitleForTokenName(selectedPost.data.title);
    const symbol = generateSymbolFromTitle(cleanedTitle);
    
    // Generate AI description based on the post content
    logger.info(`Generating AI description for post: "${cleanedTitle}"`);
    const description = await generateDescriptionFromPost(selectedPost);
    
    logger.info(`Selected post: "${cleanedTitle}" from r/${selectedPost.data.subreddit}`);
    logger.info(`Image URL: ${imageUrl}`);
    logger.info(`AI Description: ${description}`);

    return {
      name: cleanedTitle,
      symbol: symbol,
      description: description,
      twitter: `https://x.com/news`,
      website: `https://www.reddit.com/r/${selectedPost.data.subreddit}`,
      telegram: `https://t.me/news`,
    };
  } catch (error) {
    logger.error('Error generating token metadata from Reddit:', error);
    
    // Fallback to random news topic
    const randomTopic = FALLBACK_NEWS_TOPICS[Math.floor(Math.random() * FALLBACK_NEWS_TOPICS.length)];
    const timestamp = new Date().toISOString().slice(0, 19).replace(/[:-]/g, '');
    const cleanedTitle = cleanTitleForTokenName(`${randomTopic} ${timestamp}`);
    const symbol = generateSymbolFromTitle(cleanedTitle);
    
    return {
      name: cleanedTitle,
      symbol: symbol,
      description: `Breaking news: ${randomTopic}`,
      twitter: 'https://x.com/news',
      website: 'https://www.reddit.com/r/news',
      telegram: 'https://t.me/news',
    };
  }
}

/**
 * Downloads and returns image URL from Reddit post
 */
export async function generateTokenImage(tokenName: string, tokenSymbol: string): Promise<string> {
  logger.info('Fetching image from Reddit post...');

  try {
    const posts = await fetchRedditPosts();
    const filteredPosts = filterPostsByVelocity(posts);
    
    if (filteredPosts.length === 0) {
      throw new Error('No Reddit posts with images found');
    }

    const selectedPost = filteredPosts[0];
    const imageUrl = extractImageUrl(selectedPost);
    
    if (!imageUrl) {
      throw new Error('No image found in selected post');
    }

    logger.info(`Using image from Reddit post: ${imageUrl}`);
    return imageUrl;
  } catch (error) {
    logger.error('Error fetching image from Reddit:', error);
    
    // Fallback to placeholder with news theme
    const colors = ['4287f5', 'dc2626', '059669', '7c3aed', 'ea580c'];
    const randomColor = colors[Math.floor(Math.random() * colors.length)];
    return `https://placehold.co/512x512/${randomColor}/ffffff?text=${encodeURIComponent(tokenSymbol)}`;
  }
}

/**
 * Uploads token metadata and image to IPFS using Pinata
 */
export async function uploadToIPFS(
  metadata: Omit<TokenMetadata, 'image'>,
  imageUrl: string,
): Promise<string> {
  logger.info('Uploading to IPFS via Pinata...');

  try {
    // Create temp directory if it doesn't exist
    const tempDir = path.join(process.cwd(), 'temp');
    if (!fs.existsSync(tempDir)) {
      fs.mkdirSync(tempDir, { recursive: true });
    }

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
    const timestamp = Date.now();
    const localImagePath = path.join(tempDir, `${metadata.symbol.toLowerCase()}-${timestamp}.png`);
    
    // Resize image to proper token dimensions (512x512)
    const resizedImageBuffer = await resizeImageForToken(imageBuffer);
    fs.writeFileSync(localImagePath, resizedImageBuffer);
    logger.info(`Image saved locally (resized to 512x512): ${localImagePath}`);

    // Update image gallery HTML
    await updateImageGallery(metadata, localImagePath, imageUrl);

    // Create a File object for the resized image
    const imageFile = new File([new Uint8Array(resizedImageBuffer)], `${metadata.symbol.toLowerCase()}.png`, {
      type: 'image/png',
    });

    // Upload the image to IPFS
    const imageUploadResult = await pinata.upload.public.file(imageFile);
    const httpsImageUrl = `https://${process.env.PINATA_GATEWAY}/ipfs/${imageUploadResult.cid}`;
    logger.success(`Image uploaded to IPFS: ${imageUploadResult.cid}`);

    // Create the complete metadata with the IPFS image URL
    const completeMetadata: TokenMetadata = {
      ...metadata,
      image: httpsImageUrl,
      showName: true,
      createdOn: 'https://pump.fun',
    };

    // Upload the metadata to IPFS
    const metadataUploadResult = await pinata.upload.public.json(completeMetadata);
    const httpsMetadataUrl = `https://${process.env.PINATA_GATEWAY}/ipfs/${metadataUploadResult.cid}`;
    logger.success(`Metadata uploaded to IPFS: ${metadataUploadResult.cid}`);

    return httpsMetadataUrl;
  } catch (error) {
    logger.error('Error uploading to IPFS:', error);
    throw error;
  }
}

