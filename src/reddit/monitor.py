"""
Reddit monitoring system for detecting trending posts
"""
import asyncio
import time
import praw
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from datetime import datetime, timedelta
import logging
from config.settings import config

# Set up logging
logger = logging.getLogger(__name__)

@dataclass
class RedditPost:
    """Data class for Reddit post information"""
    id: str
    title: str
    url: str
    thumbnail: str
    selftext: str
    created_utc: float
    score: int
    num_comments: int
    subreddit: str
    author: str
    is_self: bool
    post_hint: Optional[str] = None
    preview: Optional[Dict] = None
    upvote_ratio: float = 0.0
    velocity: float = 0.0  # upvotes per minute

class RedditMonitor:
    """Reddit monitoring system for trending posts"""
    
    def __init__(self):
        """Initialize Reddit monitor"""
        self.reddit = praw.Reddit(
            client_id=config.REDDIT_CLIENT_ID,
            client_secret=config.REDDIT_CLIENT_SECRET,
            username=config.REDDIT_USERNAME,
            password=config.REDDIT_PASSWORD,
            user_agent=config.REDDIT_USER_AGENT
        )
        
        self.subreddits = config.SUBREDDITS
        self.initial_threshold = config.INITIAL_THRESHOLD
        self.followup_threshold = config.FOLLOWUP_THRESHOLD
        self.min_post_age = config.MIN_POST_AGE
        self.poll_interval = config.POLL_INTERVAL
        
        # Track posts we're monitoring
        self.monitored_posts: Dict[str, RedditPost] = {}
        self.processed_posts: set = set()
        
        logger.info(f"Reddit monitor initialized for subreddits: {', '.join(self.subreddits)}")
    
    def calculate_velocity(self, post: RedditPost) -> float:
        """Calculate upvotes per minute for a post"""
        age_minutes = (time.time() - post.created_utc) / 60
        if age_minutes <= 0:
            return 0
        return post.score / age_minutes
    
    def is_hot_post(self, post: RedditPost) -> bool:
        """Check if a post meets our hot criteria"""
        # Must be old enough
        if (time.time() - post.created_utc) < self.min_post_age:
            return False
        
        # Must have image
        if not self.has_image(post):
            return False
        
        # Calculate velocity
        post.velocity = self.calculate_velocity(post)
        
        # Check if we're already monitoring this post
        if post.id in self.monitored_posts:
            monitored_post = self.monitored_posts[post.id]
            
            # Update velocity
            monitored_post.velocity = post.velocity
            monitored_post.score = post.score
            
            # Check if it meets followup threshold
            if post.velocity >= self.followup_threshold:
                logger.info(f"Hot post detected: {post.title[:50]}... (velocity: {post.velocity:.2f})")
                return True
        
        # Check if it meets initial threshold for new monitoring
        elif post.velocity >= self.initial_threshold:
            logger.info(f"New post to monitor: {post.title[:50]}... (velocity: {post.velocity:.2f})")
            self.monitored_posts[post.id] = post
            return False
        
        return False
    
    def has_image(self, post: RedditPost) -> bool:
        """Check if post has an image"""
        # Check post_hint
        if post.post_hint == 'image':
            return True
        
        # Check preview images
        if post.preview and 'images' in post.preview:
            return True
        
        # Check if URL is a direct image
        if post.url and any(ext in post.url.lower() for ext in ['.jpg', '.jpeg', '.png', '.gif', '.webp']):
            return True
        
        # Check thumbnail
        if post.thumbnail and post.thumbnail not in ['self', 'default', 'nsfw']:
            return True
        
        return False
    
    def extract_image_url(self, post: RedditPost) -> Optional[str]:
        """Extract the best image URL from a post"""
        # Try preview images first (highest quality)
        if post.preview and 'images' in post.preview:
            images = post.preview['images']
            if images and len(images) > 0:
                source = images[0].get('source', {})
                if 'url' in source:
                    return source['url'].replace('&amp;', '&')
        
        # Try direct URL
        if post.url and any(ext in post.url.lower() for ext in ['.jpg', '.jpeg', '.png', '.gif', '.webp']):
            return post.url
        
        # Try thumbnail as last resort
        if post.thumbnail and post.thumbnail not in ['self', 'default', 'nsfw']:
            return post.thumbnail
        
        return None
    
    def clean_title_for_token(self, title: str) -> str:
        """Clean Reddit title for use as token name"""
        # Remove special characters except spaces and hyphens
        cleaned = ''.join(c for c in title if c.isalnum() or c in ' -')
        # Replace multiple spaces with single space
        cleaned = ' '.join(cleaned.split())
        # Truncate to max length
        return cleaned[:config.MAX_TOKEN_NAME_LENGTH]
    
    def generate_token_symbol(self, title: str) -> str:
        """Generate token symbol from title"""
        words = title.split()[:config.MAX_TOKEN_SYMBOL_LENGTH]
        symbol = ''.join(word[0].upper() for word in words if word)
        
        # Ensure minimum length
        if len(symbol) < 2:
            symbol = title[:config.MAX_TOKEN_SYMBOL_LENGTH].upper()
        
        return symbol[:config.MAX_TOKEN_SYMBOL_LENGTH]
    
    async def fetch_posts(self) -> List[RedditPost]:
        """Fetch recent posts from monitored subreddits"""
        posts = []
        
        for subreddit_name in self.subreddits:
            try:
                subreddit = self.reddit.subreddit(subreddit_name)
                
                # Get new posts
                for submission in subreddit.new(limit=25):
                    post = RedditPost(
                        id=submission.id,
                        title=submission.title,
                        url=submission.url,
                        thumbnail=submission.thumbnail,
                        selftext=submission.selftext,
                        created_utc=submission.created_utc,
                        score=submission.score,
                        num_comments=submission.num_comments,
                        subreddit=subreddit_name,
                        author=str(submission.author),
                        is_self=submission.is_self,
                        post_hint=getattr(submission, 'post_hint', None),
                        preview=getattr(submission, 'preview', None),
                        upvote_ratio=submission.upvote_ratio
                    )
                    posts.append(post)
                
                logger.debug(f"Fetched {len(posts)} posts from r/{subreddit_name}")
                
            except Exception as e:
                logger.error(f"Error fetching posts from r/{subreddit_name}: {e}")
        
        return posts
    
    async def monitor_loop(self, callback):
        """Main monitoring loop"""
        logger.info("Starting Reddit monitoring loop...")
        
        while True:
            try:
                # Fetch recent posts
                posts = await self.fetch_posts()
                
                # Check each post
                for post in posts:
                    if post.id in self.processed_posts:
                        continue
                    
                    if self.is_hot_post(post):
                        # Extract image URL
                        image_url = self.extract_image_url(post)
                        if not image_url:
                            logger.warning(f"No image found for hot post: {post.title[:50]}...")
                            continue
                        
                        # Prepare post data for callback
                        post_data = {
                            'id': post.id,
                            'title': post.title,
                            'cleaned_title': self.clean_title_for_token(post.title),
                            'symbol': self.generate_token_symbol(post.title),
                            'subreddit': post.subreddit,
                            'author': post.author,
                            'score': post.score,
                            'velocity': post.velocity,
                            'image_url': image_url,
                            'url': f"https://reddit.com{post.url}",
                            'created_utc': post.created_utc,
                            'selftext': post.selftext
                        }
                        
                        # Mark as processed
                        self.processed_posts.add(post.id)
                        
                        # Call callback with hot post data
                        await callback(post_data)
                
                # Clean up old monitored posts (older than 1 hour)
                current_time = time.time()
                old_posts = [
                    post_id for post_id, post in self.monitored_posts.items()
                    if current_time - post.created_utc > 3600
                ]
                for post_id in old_posts:
                    del self.monitored_posts[post_id]
                
                # Wait before next poll
                await asyncio.sleep(self.poll_interval)
                
            except Exception as e:
                logger.error(f"Error in monitoring loop: {e}")
                await asyncio.sleep(5)  # Short delay before retry

# Global monitor instance
reddit_monitor = RedditMonitor()
