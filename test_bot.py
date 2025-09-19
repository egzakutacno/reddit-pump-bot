#!/usr/bin/env python3
"""
Test script for the Reddit PumpFun Bot
"""
import asyncio
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from reddit.monitor import reddit_monitor
from reddit.image_processor import image_processor
from reddit.metadata_generator import metadata_generator
from config.settings import config

async def test_reddit_monitor():
    """Test Reddit monitoring"""
    print("🔍 Testing Reddit monitor...")
    
    try:
        # Test fetching posts
        posts = await reddit_monitor.fetch_posts()
        print(f"✅ Fetched {len(posts)} posts from Reddit")
        
        # Test hot post detection
        for post in posts[:5]:  # Test first 5 posts
            if reddit_monitor.has_image(post):
                print(f"📸 Post with image: {post.title[:50]}...")
                break
        
        print("✅ Reddit monitor test passed")
        return True
        
    except Exception as e:
        print(f"❌ Reddit monitor test failed: {e}")
        return False

async def test_image_processor():
    """Test image processing"""
    print("🖼️ Testing image processor...")
    
    try:
        # Test with a sample image URL
        test_url = "https://via.placeholder.com/512x512/FF0000/FFFFFF?text=TEST"
        test_post_id = "test123"
        
        image_path = await image_processor.download_image(test_url, test_post_id)
        
        if image_path and os.path.exists(image_path):
            print(f"✅ Image downloaded: {image_path}")
            
            # Test image info
            info = await image_processor.get_image_info(image_path)
            if info:
                print(f"📊 Image info: {info['width']}x{info['height']}")
            
            # Clean up
            os.remove(image_path)
            print("✅ Image processor test passed")
            return True
        else:
            print("❌ Failed to download image")
            return False
            
    except Exception as e:
        print(f"❌ Image processor test failed: {e}")
        return False

async def test_metadata_generator():
    """Test metadata generation"""
    print("🤖 Testing metadata generator...")
    
    try:
        # Test with sample post data
        test_post_data = {
            'title': 'Breaking: Major tech breakthrough announced',
            'subreddit': 'news',
            'score': 100,
            'velocity': 5.0,
            'selftext': 'This is a test post about a major tech breakthrough.',
            'cleaned_title': 'Breaking Major tech breakthrough announced',
            'symbol': 'BMTBA'
        }
        
        test_image_url = "https://via.placeholder.com/512x512/00FF00/FFFFFF?text=META"
        
        # Generate metadata
        metadata = await metadata_generator.generate_complete_metadata(
            test_post_data, 
            test_image_url
        )
        
        if metadata and 'name' in metadata and 'symbol' in metadata:
            print(f"✅ Generated metadata: {metadata['name']} ({metadata['symbol']})")
            print(f"📝 Description: {metadata['description']}")
            print("✅ Metadata generator test passed")
            return True
        else:
            print("❌ Failed to generate metadata")
            return False
            
    except Exception as e:
        print(f"❌ Metadata generator test failed: {e}")
        return False

async def test_configuration():
    """Test configuration"""
    print("⚙️ Testing configuration...")
    
    try:
        # Test config validation
        config.validate()
        print("✅ Configuration validation passed")
        
        # Test config values
        print(f"📊 Max SOL per token: {config.MAX_SOL_PER_TOKEN}")
        print(f"📊 Buy amount: {config.BUY_AMOUNT_SOL}")
        print(f"📊 Subreddits: {config.SUBREDDITS}")
        print(f"📊 Initial threshold: {config.INITIAL_THRESHOLD}")
        
        print("✅ Configuration test passed")
        return True
        
    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        return False

async def main():
    """Run all tests"""
    print("🧪 Starting Reddit PumpFun Bot tests...\n")
    
    tests = [
        test_configuration,
        test_reddit_monitor,
        test_image_processor,
        test_metadata_generator
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            result = await test()
            if result:
                passed += 1
            print()  # Empty line between tests
        except Exception as e:
            print(f"❌ Test failed with exception: {e}\n")
    
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Bot is ready to go.")
        return True
    else:
        print("⚠️ Some tests failed. Please check the configuration and dependencies.")
        return False

if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
