"""
AI-powered metadata generation for Reddit posts
"""
import openai
import asyncio
from typing import Dict, Any, Optional
import logging
from config.settings import config

logger = logging.getLogger(__name__)

class MetadataGenerator:
    """Generates token metadata using OpenAI"""
    
    def __init__(self):
        """Initialize metadata generator"""
        openai.api_key = config.OPENAI_API_KEY
        self.model = config.OPENAI_MODEL
    
    async def generate_description(self, post_data: Dict[str, Any]) -> str:
        """Generate AI description for Reddit post"""
        try:
            title = post_data['title']
            subreddit = post_data['subreddit']
            selftext = post_data.get('selftext', '')
            score = post_data.get('score', 0)
            velocity = post_data.get('velocity', 0)
            
            # Create prompt for AI
            prompt = f"""Based on this Reddit post, create a short, engaging description (max {config.MAX_DESCRIPTION_LENGTH} characters) for a cryptocurrency token:

Title: "{title}"
Subreddit: r/{subreddit}
Score: {score} upvotes
Velocity: {velocity:.1f} upvotes/minute
Content: "{selftext[:300]}"

Create a concise, meme-style description that captures the essence of this story. Make it engaging and suitable for a cryptocurrency token. Use a trolling/meme style like 9gag or Reddit.

Examples of good descriptions:
- "peak nfl cringe"
- "bro really brought his waifu to prom"
- "breaking: major tech breakthrough announced"
- "global market update: economic indicators shift"

Description:"""

            response = await openai.ChatCompletion.acreate(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=50,
                temperature=0.7
            )
            
            description = response.choices[0].message.content.strip()
            
            # Ensure max length
            if len(description) > config.MAX_DESCRIPTION_LENGTH:
                description = description[:config.MAX_DESCRIPTION_LENGTH]
            
            logger.info(f"Generated description: {description}")
            return description
            
        except Exception as e:
            logger.error(f"Error generating description: {e}")
            # Fallback description
            return f"Breaking news: {post_data['title'][:50]}"
    
    def generate_token_metadata(self, post_data: Dict[str, Any], description: str, image_url: str) -> Dict[str, Any]:
        """Generate complete token metadata"""
        try:
            # Clean title for token name
            cleaned_title = post_data['cleaned_title']
            symbol = post_data['symbol']
            
            # Generate social links
            subreddit = post_data['subreddit']
            reddit_url = f"https://reddit.com/r/{subreddit}"
            
            metadata = {
                'name': cleaned_title,
                'symbol': symbol,
                'description': description,
                'image': image_url,
                'showName': True,
                'createdOn': 'https://pump.fun',
                'twitter': f'https://x.com/{symbol.lower()}',
                'website': reddit_url,
                'telegram': f'https://t.me/{symbol.lower()}',
                'reddit_url': reddit_url,
                'original_title': post_data['title'],
                'subreddit': subreddit,
                'score': post_data['score'],
                'velocity': post_data['velocity']
            }
            
            logger.info(f"Generated metadata for token: {cleaned_title} ({symbol})")
            return metadata
            
        except Exception as e:
            logger.error(f"Error generating token metadata: {e}")
            # Fallback metadata
            return {
                'name': post_data['cleaned_title'],
                'symbol': post_data['symbol'],
                'description': description,
                'image': image_url,
                'showName': True,
                'createdOn': 'https://pump.fun'
            }
    
    async def generate_complete_metadata(self, post_data: Dict[str, Any], image_url: str) -> Dict[str, Any]:
        """Generate complete metadata for a Reddit post"""
        try:
            # Generate AI description
            description = await self.generate_description(post_data)
            
            # Generate full metadata
            metadata = self.generate_token_metadata(post_data, description, image_url)
            
            return metadata
            
        except Exception as e:
            logger.error(f"Error generating complete metadata: {e}")
            # Return minimal metadata
            return {
                'name': post_data['cleaned_title'],
                'symbol': post_data['symbol'],
                'description': f"Breaking news: {post_data['title'][:50]}",
                'image': image_url,
                'showName': True,
                'createdOn': 'https://pump.fun'
            }

# Global metadata generator instance
metadata_generator = MetadataGenerator()
