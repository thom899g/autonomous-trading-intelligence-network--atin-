"""
Autonomous Trading Intelligence Network (ATIN)
A self-evolving AI ecosystem for autonomous trading across multiple asset classes.
"""
__version__ = "1.0.0"
__author__ = "Evolution Ecosystem"

from atin.core.logger import setup_logger
from atin.core.firebase_client import FirebaseClient

logger = setup_logger(__name__)