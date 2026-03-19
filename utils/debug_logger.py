import logging
import sys
from datetime import datetime
from config import Config

class DebugLogger:
    def __init__(self):
        self.debug_enabled = Config.DEBUG
        self.logger = self._setup_logger()
    
    def _setup_logger(self):
        """Setup logger with console output"""
        logger = logging.getLogger('module_speech_v2')
        logger.setLevel(logging.DEBUG if self.debug_enabled else logging.INFO)
        
        # Remove existing handlers
        for handler in logger.handlers[:]:
            logger.removeHandler(handler)
        
        if self.debug_enabled:
            # Console handler for debug mode
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(logging.DEBUG)
            
            # Create formatter
            formatter = logging.Formatter(
                '%(asctime)s [DEBUG] %(name)s - %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            console_handler.setFormatter(formatter)
            
            logger.addHandler(console_handler)
        
        return logger
    
    def log(self, message, level='INFO'):
        """Log message with timestamp and module info"""
        if not self.debug_enabled:
            return
            
        if level == 'ERROR':
            self.logger.error(message)
        elif level == 'WARNING':
            self.logger.warning(message)
        elif level == 'INFO':
            self.logger.info(message)
        else:
            self.logger.debug(message)
    
    def log_function_call(self, function_name, args=None, kwargs=None):
        """Log function call with parameters"""
        if not self.debug_enabled:
            return
            
        params = []
        if args:
            params.extend([str(arg) for arg in args])
        if kwargs:
            params.extend([f"{k}={v}" for k, v in kwargs.items()])
        
        param_str = ", ".join(params) if params else "no parameters"
        self.log(f"FUNCTION CALL: {function_name}({param_str})")
    
    def log_function_result(self, function_name, result=None, error=None):
        """Log function result or error"""
        if not self.debug_enabled:
            return
            
        if error:
            self.log(f"FUNCTION RESULT: {function_name} - ERROR: {str(error)}", 'ERROR')
        else:
            result_str = str(result) if result is not None else "None"
            # Truncate long results
            if len(result_str) > 200:
                result_str = result_str[:200] + "..."
            self.log(f"FUNCTION RESULT: {function_name} - RETURN: {result_str}")
    
    def log_api_call(self, method, url, data=None, response_status=None):
        """Log API calls"""
        if not self.debug_enabled:
            return
            
        data_str = str(data) if data else "no data"
        if len(data_str) > 100:
            data_str = data_str[:100] + "..."
            
        if response_status:
            self.log(f"API CALL: {method} {url} - STATUS: {response_status} - DATA: {data_str}")
        else:
            self.log(f"API CALL: {method} {url} - DATA: {data_str}")
    
    def log_database_operation(self, operation, table=None, data=None):
        """Log database operations"""
        if not self.debug_enabled:
            return
            
        data_str = str(data) if data else "no data"
        if len(data_str) > 100:
            data_str = data_str[:100] + "..."
            
        table_str = f" table={table}" if table else ""
        self.log(f"DATABASE: {operation}{table_str} - DATA: {data_str}")
    
    def log_voice_processing(self, action, details=None):
        """Log voice processing activities"""
        if not self.debug_enabled:
            return
            
        details_str = f" - {details}" if details else ""
        self.log(f"VOICE PROCESSING: {action}{details_str}")
    
    def log_tts_processing(self, text, audio_url=None):
        """Log TTS processing"""
        if not self.debug_enabled:
            return
            
        text_preview = text[:50] + "..." if len(text) > 50 else text
        url_str = f" - URL: {audio_url}" if audio_url else ""
        self.log(f"TTS PROCESSING: text='{text_preview}'{url_str}")

# Global debug logger instance
debug_logger = DebugLogger()

# Convenience functions
def log(message, level='INFO'):
    debug_logger.log(message, level)

def log_function_call(function_name, args=None, kwargs=None):
    debug_logger.log_function_call(function_name, args, kwargs)

def log_function_result(function_name, result=None, error=None):
    debug_logger.log_function_result(function_name, result, error)

def log_api_call(method, url, data=None, response_status=None):
    debug_logger.log_api_call(method, url, data, response_status)

def log_database_operation(operation, table=None, data=None):
    debug_logger.log_database_operation(operation, table, data)

def log_voice_processing(action, details=None):
    debug_logger.log_voice_processing(action, details)

def log_tts_processing(text, audio_url=None):
    debug_logger.log_tts_processing(text, audio_url)
