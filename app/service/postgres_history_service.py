import psycopg2
from psycopg2.extras import RealDictCursor
from psycopg2 import pool
from datetime import datetime, timedelta
from typing import Optional
import os
import uuid
import threading

class PostgreSQLHistoryService:
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls, db_config: dict = None):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super(PostgreSQLHistoryService, cls).__new__(cls)
        return cls._instance
    
    def __init__(self, db_config: dict = None):
        if hasattr(self, '_initialized'):
            return
            
        self.db_config = self._get_db_config(db_config)
        self.connection_pool = None
        self._connection = None
        self._initialized = True
        
        self._log_config()
        self._create_connection_pool()
    
    def _get_db_config(self, db_config):
        if db_config is None:
            return {
                'host': os.getenv('POSTGRES_HOST', 'localhost'),
                'port': os.getenv('POSTGRES_PORT', '5432'),
                'database': os.getenv('POSTGRES_DB', 'face_recognition'),
                'user': os.getenv('POSTGRES_USER', 'postgres'),
                'password': os.getenv('POSTGRES_PASSWORD', 'postgres')
            }
        return db_config
    
    def _log_config(self):
        print(f"[INFO] PostgreSQL config: host={self.db_config['host']}, port={self.db_config['port']}, database={self.db_config['database']}")
    
    def _create_connection_pool(self):
        try:
            self.connection_pool = psycopg2.pool.SimpleConnectionPool(
                minconn=1,
                maxconn=10,
                **self.db_config
            )
            print("[INFO] PostgreSQL connection pool created successfully")
        except psycopg2.OperationalError as e:
            print(f"[ERROR] Could not create PostgreSQL connection pool: {e}")
            self.connection_pool = None
    
    def _get_connection_from_pool(self):
        try:
            return self.connection_pool.getconn()
        except psycopg2.OperationalError as e:
            print(f"[ERROR] Could not get connection from pool: {e}")
            return None
    
    def _get_direct_connection(self):
        try:
            print(f"[DEBUG] Attempting direct connection to PostgreSQL at {self.db_config['host']}:{self.db_config['port']}")
            return psycopg2.connect(**self.db_config)
        except psycopg2.OperationalError as e:
            print(f"[ERROR] Could not connect to PostgreSQL: {e}")
            return None
    
    def _get_connection(self):
        if self.connection_pool:
            return self._get_connection_from_pool()
        else:
            return self._get_direct_connection()
    
    def _return_connection_to_pool(self, conn):
        try:
            self.connection_pool.putconn(conn)
        except Exception as e:
            print(f"[ERROR] Could not return connection to pool: {e}")
            self._close_connection_safely(conn)
    
    def _close_connection_safely(self, conn):
        try:
            conn.close()
        except:
            pass
    
    def _return_connection(self, conn):
        if self.connection_pool and conn:
            self._return_connection_to_pool(conn)
        elif conn:
            self._close_connection_safely(conn)
    
    def _execute_with_connection(self, operation, *args, **kwargs):
        conn = None
        try:
            conn = self._get_connection()
            if conn:
                return operation(conn, *args, **kwargs)
            return None
        except Exception as e:
            print(f"[ERROR] Database operation failed: {e}")
            if conn:
                try:
                    conn.rollback()
                except:
                    pass
            return None
        finally:
            if conn:
                self._return_connection(conn)
    
    def _insert_recognition_event(self, conn, event_id, user_id, current_time):
        with conn.cursor() as cursor:
            cursor.execute("""
                INSERT INTO recognition_history 
                (id, user_id, recognition_timestamp, created_at, updated_at) 
                VALUES (%s, %s, %s, %s, %s)
            """, (event_id, user_id, current_time, current_time, current_time))
            conn.commit()
        print(f"[INFO] Added recognition event: {user_id} at {current_time}")
        return True
    
    def _fetch_recent_events(self, conn, cutoff_time):
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute("""
                SELECT user_id, recognition_timestamp 
                FROM recognition_history 
                WHERE recognition_timestamp >= %s
                ORDER BY recognition_timestamp DESC
            """, (cutoff_time,))
            
            results = cursor.fetchall()
            return [dict(row) for row in results]
    
    def _fetch_history_by_user(self, conn, user_id, limit):
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute("""
                SELECT * FROM recognition_history 
                WHERE user_id = %s 
                ORDER BY recognition_timestamp DESC 
                LIMIT %s
            """, (user_id, limit))
            
            return cursor.fetchall()
    
    def _fetch_all_history(self, conn, limit):
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute("""
                SELECT * FROM recognition_history 
                ORDER BY recognition_timestamp DESC 
                LIMIT %s
            """, (limit,))
            
            return cursor.fetchall()
    
    def _fetch_stats(self, conn):
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute("""
                SELECT 
                    COUNT(*) as total_events,
                    COUNT(CASE WHEN user_id IS NOT NULL THEN 1 END) as recognized_events,
                    COUNT(CASE WHEN user_id IS NULL THEN 1 END) as unrecognized_events,
                    COUNT(DISTINCT user_id) as unique_users
                FROM recognition_history
            """)
            
            return cursor.fetchone()
    
    def _test_connection(self, conn):
        with conn.cursor() as cursor:
            cursor.execute("SELECT 1")
            result = cursor.fetchone()
            return result is not None
    
    def add_recognition_event(self, user_id: Optional[str]):
        current_time = datetime.now()
        event_id = str(uuid.uuid4())
        
        return self._execute_with_connection(
            self._insert_recognition_event,
            event_id, user_id, current_time
        ) is not None
    
    def get_recent_recognition_events(self, seconds: int = 3):
        cutoff_time = datetime.now() - timedelta(seconds=seconds)
        
        return self._execute_with_connection(
            self._fetch_recent_events,
            cutoff_time
        )
    
    def get_recognition_history(self, user_id: Optional[str] = None, limit: int = 100):
        if user_id:
            return self._execute_with_connection(
                self._fetch_history_by_user,
                user_id, limit
            )
        else:
            return self._execute_with_connection(
                self._fetch_all_history,
                limit
            )
    
    def get_recognition_stats(self):
        return self._execute_with_connection(self._fetch_stats)
    
    def health_check(self):
        return self._execute_with_connection(self._test_connection) is not None
    
    def close_pool(self):
        if self.connection_pool:
            try:
                self.connection_pool.closeall()
                print("[INFO] PostgreSQL connection pool closed")
            except Exception as e:
                print(f"[ERROR] Error closing connection pool: {e}")
    
    def __del__(self):
        self.close_pool()
