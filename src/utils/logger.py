# utils/logger.py
from enum import Enum
from datetime import datetime
import threading

class LogLevel(Enum):
    DEBUG = 0
    INFO = 1
    WARNING = 2
    ERROR = 3

class Logger:
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super(Logger, cls).__new__(cls)
                    cls._instance._callbacks = []
                    cls._instance._min_level = LogLevel.INFO
        return cls._instance
    
    def set_min_level(self, level: LogLevel):
        """Set minimum logging level"""
        self._min_level = level
    
    def add_callback(self, callback):
        """Add a callback function that will receive log messages"""
        if callback not in self._callbacks:
            self._callbacks.append(callback)
    
    def remove_callback(self, callback):
        """Remove a callback function"""
        if callback in self._callbacks:
            self._callbacks.remove(callback)
    
    def _log(self, level: LogLevel, message: str, *args, **kwargs):
        """Internal logging function"""
        if level.value < self._min_level.value:
            return
            
        # Format timestamp
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
        
        # Format message with args if provided
        if args or kwargs:
            try:
                formatted_message = message.format(*args, **kwargs)
            except Exception as e:
                formatted_message = f"{message} (Format Error: {str(e)})"
        else:
            formatted_message = message
        
        # Create final log entry
        log_entry = f"[{timestamp}] {level.name}: {formatted_message}"
        
        # Send to all callbacks
        for callback in self._callbacks:
            try:
                callback(log_entry)
            except Exception as e:
                print(f"Error in log callback: {str(e)}")
    
    def debug(self, message: str, *args, **kwargs):
        """Log debug message"""
        self._log(LogLevel.DEBUG, message, *args, **kwargs)
    
    def info(self, message: str, *args, **kwargs):
        """Log info message"""
        self._log(LogLevel.INFO, message, *args, **kwargs)
    
    def warning(self, message: str, *args, **kwargs):
        """Log warning message"""
        self._log(LogLevel.WARNING, message, *args, **kwargs)
    
    def error(self, message: str, *args, **kwargs):
        """Log error message"""
        self._log(LogLevel.ERROR, message, *args, **kwargs)

# Global logger instance
logger = Logger()