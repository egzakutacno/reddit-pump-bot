"""
IPFS utilities for Pinata integration.
Handles image and metadata uploads with verification.
"""

import json
import os
import requests
import logging
from typing import Dict, Any, Optional, Tuple

logger = logging.getLogger(__name__)

# Pinata configuration from config
try:
    from .config import PINATA_CONFIG
except ImportError:
    # Fallback for testing
    PINATA_CONFIG = {
        "api_key": os.getenv("PINATA_API_KEY", ""),
        "api_secret": os.getenv("PINATA_API_SECRET", ""),
        "gateway": os.getenv("PINATA_GATEWAY", "chocolate-obvious-possum-959.mypinata.cloud")
    }


class PinataError(Exception):
    """Custom exception for Pinata-related errors."""
    pass


def upload_image_to_pinata(image_path: str) -> Tuple[str, str]:
    """
    Upload image file to Pinata IPFS.
    
    Args:
        image_path: Path to the image file
        
    Returns:
        Tuple of (CID, gateway_url)
        
    Raises:
        PinataError: If upload fails
    """
    try:
        if not os.path.exists(image_path):
            raise PinataError(f"Image file not found: {image_path}")
        
        # Read image data
        with open(image_path, 'rb') as f:
            image_data = f.read()
        
        logger.info(f"Uploading image {os.path.basename(image_path)} to Pinata...")
        
        # Prepare headers for file upload
        headers = {
            'pinata_api_key': PINATA_CONFIG["api_key"],
            'pinata_secret_api_key': PINATA_CONFIG["api_secret"]
        }
        
        # Create metadata for the file
        metadata_for_file = {
            'name': os.path.basename(image_path),
            'keyvalues': {
                'type': 'token-image',
                'source': 'reddit-pump-bot'
            }
        }
        
        # Upload image to Pinata
        response = requests.post(
            'https://api.pinata.cloud/pinning/pinFileToIPFS',
            headers=headers,
            files={'file': (os.path.basename(image_path), image_data)},
            data={'pinataMetadata': json.dumps(metadata_for_file)}
        )
        
        if response.status_code != 200:
            raise PinataError(f"Failed to upload image to Pinata: {response.status_code} - {response.text}")
        
        result = response.json()
        cid = result['IpfsHash']
        gateway_url = f"https://{PINATA_CONFIG['gateway']}/ipfs/{cid}"
        
        logger.info(f"✅ Image uploaded successfully!")
        logger.info(f"   CID: {cid}")
        logger.info(f"   Gateway URL: {gateway_url}")
        
        return cid, gateway_url
        
    except Exception as e:
        logger.error(f"Failed to upload image to Pinata: {e}")
        raise PinataError(f"Image upload failed: {e}")


def create_token_metadata(
    name: str,
    symbol: str,
    description: str,
    image_url: str,
    website: Optional[str] = None,
    twitter: Optional[str] = None,
    telegram: Optional[str] = None
) -> Dict[str, Any]:
    """
    Create proper token metadata JSON structure.
    
    Args:
        name: Token name
        symbol: Token symbol
        description: Token description
        image_url: IPFS URL of the image
        website: Optional website URL
        twitter: Optional Twitter URL
        telegram: Optional Telegram URL
        
    Returns:
        Metadata dictionary
    """
    metadata = {
        "name": name,
        "symbol": symbol,
        "description": description,
        "image": image_url
    }
    
    # Add extensions if provided
    extensions = {}
    if website:
        extensions["website"] = website
    if twitter:
        extensions["twitter"] = twitter
    if telegram:
        extensions["telegram"] = telegram
    
    if extensions:
        metadata["extensions"] = extensions
    
    return metadata


def upload_metadata_to_pinata(metadata: Dict[str, Any], token_name: str) -> Tuple[str, str]:
    """
    Upload token metadata JSON to Pinata IPFS.
    
    Args:
        metadata: Token metadata dictionary
        token_name: Name of the token (for Pinata metadata)
        
    Returns:
        Tuple of (CID, gateway_url)
        
    Raises:
        PinataError: If upload fails
    """
    try:
        logger.info(f"Uploading metadata for token '{token_name}' to Pinata...")
        
        # Prepare headers for JSON upload
        headers = {
            'pinata_api_key': PINATA_CONFIG["api_key"],
            'pinata_secret_api_key': PINATA_CONFIG["api_secret"],
            'Content-Type': 'application/json'
        }
        
        # Create Pinata metadata for JSON
        pinata_metadata = {
            'name': f'token-metadata-{token_name}',
            'keyvalues': {
                'type': 'token-metadata',
                'token_name': token_name,
                'source': 'reddit-pump-bot'
            }
        }
        
        # Upload metadata to Pinata
        response = requests.post(
            'https://api.pinata.cloud/pinning/pinJSONToIPFS',
            headers=headers,
            json={
                'pinataContent': metadata,
                'pinataMetadata': pinata_metadata
            }
        )
        
        if response.status_code != 200:
            raise PinataError(f"Failed to upload metadata to Pinata: {response.status_code} - {response.text}")
        
        result = response.json()
        cid = result['IpfsHash']
        gateway_url = f"https://{PINATA_CONFIG['gateway']}/ipfs/{cid}"
        
        logger.info(f"✅ Metadata uploaded successfully!")
        logger.info(f"   CID: {cid}")
        logger.info(f"   Gateway URL: {gateway_url}")
        
        return cid, gateway_url
        
    except Exception as e:
        logger.error(f"Failed to upload metadata to Pinata: {e}")
        raise PinataError(f"Metadata upload failed: {e}")


def verify_metadata_accessibility(metadata_uri: str, expected_name: str) -> bool:
    """
    Verify that metadata URI is accessible and contains expected content.
    
    Args:
        metadata_uri: The metadata URI to verify
        expected_name: Expected token name in metadata
        
    Returns:
        True if accessible and valid, False otherwise
        
    Raises:
        PinataError: If verification fails
    """
    try:
        logger.info(f"Verifying metadata accessibility: {metadata_uri}")
        
        # Make HTTP GET request
        response = requests.get(metadata_uri, timeout=30)
        
        if response.status_code != 200:
            raise PinataError(f"Metadata URI returned {response.status_code}: {metadata_uri}")
        
        # Parse JSON response
        try:
            metadata = response.json()
        except json.JSONDecodeError as e:
            raise PinataError(f"Invalid JSON in metadata response: {e}")
        
        # Verify required fields
        required_fields = ["name", "symbol", "description", "image"]
        missing_fields = [field for field in required_fields if field not in metadata]
        
        if missing_fields:
            raise PinataError(f"Metadata missing required fields: {missing_fields}")
        
        # Verify name matches
        if metadata.get("name") != expected_name:
            raise PinataError(f"Metadata name mismatch: expected '{expected_name}', got '{metadata.get('name')}'")
        
        # Verify image URL is accessible
        image_url = metadata.get("image")
        if image_url:
            img_response = requests.head(image_url, timeout=15)
            if img_response.status_code not in [200, 301, 302]:
                logger.warning(f"Image URL may not be accessible: {image_url} (status: {img_response.status_code})")
        
        logger.info(f"✅ Metadata verification successful!")
        logger.info(f"   Name: {metadata.get('name')}")
        logger.info(f"   Symbol: {metadata.get('symbol')}")
        logger.info(f"   Image: {metadata.get('image')}")
        
        return True
        
    except Exception as e:
        logger.error(f"Metadata verification failed: {e}")
        raise PinataError(f"Metadata verification failed: {e}")


def upload_token_assets(
    image_path: str,
    name: str,
    symbol: str,
    description: str,
    website: Optional[str] = None,
    twitter: Optional[str] = None,
    telegram: Optional[str] = None
) -> str:
    """
    Complete flow: upload image, create metadata, upload metadata, verify.
    
    Args:
        image_path: Path to the image file
        name: Token name
        symbol: Token symbol
        description: Token description
        website: Optional website URL
        twitter: Optional Twitter URL
        telegram: Optional Telegram URL
        
    Returns:
        Final metadata URI
        
    Raises:
        PinataError: If any step fails
    """
    try:
        logger.info(f"Starting complete token asset upload for '{name}' ({symbol})")
        
        # Step 1: Upload image
        image_cid, image_url = upload_image_to_pinata(image_path)
        
        # Step 2: Create metadata
        metadata = create_token_metadata(
            name=name,
            symbol=symbol,
            description=description,
            image_url=image_url,
            website=website,
            twitter=twitter,
            telegram=telegram
        )
        
        # Step 3: Upload metadata
        metadata_cid, metadata_uri = upload_metadata_to_pinata(metadata, name)
        
        # Step 4: Verify metadata accessibility
        verify_metadata_accessibility(metadata_uri, name)
        
        logger.info(f"🎉 All token assets uploaded and verified successfully!")
        logger.info(f"   Final metadata URI: {metadata_uri}")
        
        return metadata_uri
        
    except Exception as e:
        logger.error(f"Token asset upload failed: {e}")
        raise PinataError(f"Token asset upload failed: {e}")
