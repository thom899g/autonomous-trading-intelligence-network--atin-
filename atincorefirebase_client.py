"""
Firebase client for ATIN ecosystem.
Handles all Firestore operations for data persistence and state management.
"""
import os
import json
from typing import Dict, Any, Optional, List
from datetime import datetime

import firebase_admin
from firebase_admin import credentials, firestore, exceptions

from atin.core.logger import setup_logger

logger = setup_logger(__name__)

class FirebaseClient:
    """Firebase Firestore client with error handling and retry logic."""
    
    def __init__(self, credential_path: Optional[str] = None):
        """
        Initialize Firebase client.
        
        Args:
            credential_path: Path to Firebase service account JSON.
                            If None, uses FIREBASE_CREDENTIALS environment variable.
        
        Raises:
            ValueError: If Firebase credentials are not found
            FirebaseError: If Firebase initialization fails
        """
        self.credential_path = credential_path or os.getenv("FIREBASE_CREDENTIALS")
        self.db = None
        self._initialize()
    
    def _initialize(self) -> None:
        """Initialize Firebase app and Firestore client."""
        try:
            if not self.credential_path:
                raise ValueError(
                    "Firebase credentials not found. "
                    "Set FIREBASE_CREDENTIALS environment variable or provide path."
                )
            
            # Verify credential file exists
            if not os.path.exists(self.credential_path):
                raise FileNotFoundError(
                    f"Firebase credential file not found: {self.credential_path}"
                )
            
            # Initialize Firebase app (avoid duplicate initialization)
            if not firebase_admin._apps:
                cred = credentials.Certificate(self.credential_path)
                firebase_admin.initialize_app(cred)
            
            self.db = firestore.client()
            logger.info("Firebase client initialized successfully")
            
        except exceptions.FirebaseError as e:
            logger.error(f"Firebase initialization error: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error during Firebase initialization: {e}")
            raise
    
    def store_market_data(
        self,
        collection: str,
        symbol: str,
        data: Dict[str, Any],
        timestamp: Optional[datetime] = None
    ) -> bool:
        """
        Store market data in Firestore with automatic timestamping.
        
        Args:
            collection: Firestore collection name
            symbol: Trading symbol (e.g., BTC/USDT)
            data: Market data dictionary
            timestamp: Optional custom timestamp
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if not self.db:
                raise RuntimeError("Firestore client not initialized")
            
            # Add metadata
            document_data = {
                **data,
                "symbol": symbol,
                "timestamp": timestamp or datetime.utcnow(),
                "ingested_at": datetime.utcnow()
            }
            
            # Create document ID with timestamp for easy querying
            doc_id = f"{symbol}_{document_data['timestamp'].isoformat()}"
            
            doc_ref = self.db.collection(collection).document(doc_id)
            doc_ref.set(document_data)
            
            logger.debug(f"Stored market data for {symbol} at {document_data['timestamp']}")
            return True
            
        except exceptions.FirebaseError as e:
            logger.error(f"Firestore error storing {symbol}: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error storing {symbol}: {e}")
            return False
    
    def get_latest_data(
        self,
        collection: str,
        symbol: str,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Retrieve latest market data