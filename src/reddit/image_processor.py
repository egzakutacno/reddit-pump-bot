"""
Image processing utilities for Reddit posts
"""
import asyncio
import aiohttp
import aiofiles
from PIL import Image
import io
import os
import hashlib
import time
from typing import Optional, Tuple
import logging
from config.settings import config

logger = logging.getLogger(__name__)

class ImageProcessor:
    """Handles image downloading and processing for Reddit posts"""
    
    def __init__(self):
        """Initialize image processor"""
        self.images_dir = "./images"
        self.temp_dir = "./temp"
        self.ensure_directories()
    
    def ensure_directories(self):
        """Ensure required directories exist"""
        os.makedirs(self.images_dir, exist_ok=True)
        os.makedirs(self.temp_dir, exist_ok=True)
    
    def generate_filename(self, post_id: str, image_url: str) -> str:
        """Generate filename for downloaded image"""
        # Create hash from URL for uniqueness
        url_hash = hashlib.md5(image_url.encode()).hexdigest()[:8]
        return f"{post_id}_{url_hash}.png"
    
    async def download_image(self, image_url: str, post_id: str) -> Optional[str]:
        """Download image from URL"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(image_url, timeout=30) as response:
                    if response.status == 200:
                        image_data = await response.read()
                        
                        # Process and save image
                        processed_data = await self.process_image(image_data)
                        
                        # Save to file
                        filename = self.generate_filename(post_id, image_url)
                        filepath = os.path.join(self.images_dir, filename)
                        
                        async with aiofiles.open(filepath, 'wb') as f:
                            await f.write(processed_data)
                        
                        logger.info(f"Downloaded and processed image: {filename}")
                        return filepath
                    else:
                        logger.warning(f"Failed to download image: HTTP {response.status}")
                        return None
                        
        except Exception as e:
            logger.error(f"Error downloading image from {image_url}: {e}")
            return None
    
    async def process_image(self, image_data: bytes) -> bytes:
        """Process image data (resize, format, etc.)"""
        try:
            # Open image
            image = Image.open(io.BytesIO(image_data))
            
            # Convert to RGB if necessary
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Resize to target size
            image = image.resize(config.IMAGE_SIZE, Image.Resampling.LANCZOS)
            
            # Save to bytes
            output = io.BytesIO()
            image.save(output, format=config.IMAGE_FORMAT, quality=config.IMAGE_QUALITY)
            
            return output.getvalue()
            
        except Exception as e:
            logger.error(f"Error processing image: {e}")
            # Return original data if processing fails
            return image_data
    
    async def get_image_info(self, image_path: str) -> Optional[dict]:
        """Get image information"""
        try:
            with Image.open(image_path) as img:
                return {
                    'width': img.width,
                    'height': img.height,
                    'format': img.format,
                    'mode': img.mode,
                    'size_bytes': os.path.getsize(image_path)
                }
        except Exception as e:
            logger.error(f"Error getting image info: {e}")
            return None
    
    def cleanup_old_images(self, max_age_hours: int = 24):
        """Clean up old images to save space"""
        try:
            current_time = time.time()
            max_age_seconds = max_age_hours * 3600
            
            for filename in os.listdir(self.images_dir):
                filepath = os.path.join(self.images_dir, filename)
                if os.path.isfile(filepath):
                    file_age = current_time - os.path.getmtime(filepath)
                    if file_age > max_age_seconds:
                        os.remove(filepath)
                        logger.debug(f"Cleaned up old image: {filename}")
                        
        except Exception as e:
            logger.error(f"Error cleaning up images: {e}")

# Global image processor instance
image_processor = ImageProcessor()
