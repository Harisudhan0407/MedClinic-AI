from pymongo import MongoClient
from config import Config
import logging

logger = logging.getLogger(__name__)

class Database:
    """MongoDB database connection manager"""
    
    _instance = None
    _client = None
    _db = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(Database, cls).__new__(cls)
        return cls._instance
    
    def connect(self):
        """Establish connection to MongoDB"""
        try:
            if self._client is None:
                self._client = MongoClient(Config.MONGODB_URI)
                self._db = self._client[Config.DATABASE_NAME]
                # Test connection
                self._client.admin.command('ping')
                logger.info(f"Connected to MongoDB database: {Config.DATABASE_NAME}")
            return self._db
        except Exception as e:
            logger.error(f"Failed to connect to MongoDB: {str(e)}")
            raise
    
    def get_db(self):
        """Get database instance"""
        if self._db is None:
            self.connect()
        return self._db
    
    def close(self):
        """Close database connection"""
        if self._client:
            self._client.close()
            self._client = None
            self._db = None
            logger.info("MongoDB connection closed")

# Global database instance
db_manager = Database()

def get_database():
    """Helper function to get database instance"""
    return db_manager.get_db()
