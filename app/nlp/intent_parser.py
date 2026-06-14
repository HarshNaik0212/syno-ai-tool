"""
Intent Parser Module
"""
from typing import Dict, Any, Optional
from app.utils import logger
from .groq_client import groq_client


class IntentParser:
    """Parse natural language commands into structured intents."""
    
    # Intent categories
    CLEANING_INTENTS = ["clean_data", "remove_nulls", "remove_duplicates", "remove_outliers"]
    FORMATTING_INTENTS = ["format_data", "rename_column", "reorder_columns", "change_type"]
    GENERATION_INTENTS = ["generate_synthetic", "create_synthetic"]
    AUGMENTATION_INTENTS = ["augment_data", "sample", "smote", "add_noise"]
    PROFILING_INTENTS = ["profile_data", "show_stats", "summary"]
    EXPORT_INTENTS = ["export_data", "save", "download"]
    MERGE_INTENTS = ["merge_data", "concat", "join"]
    CRUD_INTENTS = ["create_row", "update_row", "delete_row", "drop_column", "add_column"]
    SLICE_INTENTS = ["slice_data"]
    FILTER_INTENTS = ["filter_data"]
    SORT_INTENTS = ["sort_data"]
    GROUP_INTENTS = ["group_data"]
    VALIDATE_INTENTS = ["validate_data"]
    
    def __init__(self):
        self.groq_client = groq_client
    
    def parse(self, message: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Parse user message into structured intent.
        
        Args:
            message: User's natural language message
            context: Current session context (optional)
            
        Returns:
            Parsed intent dictionary
        """
        logger.info(f"Parsing message: {message[:100]}...")
        
        # Use Groq for intent parsing
        parsed = self.groq_client.parse_intent(message, context)
        
        # Validate and enhance parsed intent
        parsed = self._enhance_intent(parsed, message)
        
        return parsed
    
    def _enhance_intent(self, parsed: Dict[str, Any], original_message: str) -> Dict[str, Any]:
        """Enhance parsed intent with additional processing."""
        
        intent = parsed.get("intent", "unknown")
        params = parsed.get("parameters", {})
        entities = parsed.get("entities", [])
        
        # Extract numbers from message for row counts
        if "num_rows" not in params:
            import re
            numbers = re.findall(r'\b(\d+(?:[kmbKMB])?)\b', original_message)
            for num in numbers:
                if num.lower().endswith('k'):
                    params.setdefault("num_rows", int(float(num[:-1]) * 1000))
                elif num.lower().endswith('m'):
                    params.setdefault("num_rows", int(float(num[:-1]) * 1000000))
                elif num.isdigit():
                    params.setdefault("num_rows", int(num))
        
        # Detect cleaning operations from keywords
        if intent in ["clean_data"] or "clean" in original_message.lower():
            operations = []
            if "null" in original_message.lower() or "missing" in original_message.lower():
                operations.append("remove_nulls")
            if "duplicate" in original_message.lower():
                operations.append("remove_duplicates")
            if "outlier" in original_message.lower():
                operations.append("remove_outliers")
            if operations:
                params["operations"] = operations
        
        # Detect export format
        if intent in ["export_data", "save"]:
            if "parquet" in original_message.lower():
                params["format"] = "parquet"
            elif "csv" in original_message.lower():
                params["format"] = "csv"
            elif "excel" in original_message.lower():
                params["format"] = "excel"
            if "s3" in original_message.lower():
                params["destination"] = "s3"
            elif "gcs" in original_message.lower():
                params["destination"] = "gcs"

        # Detect CRUD operations from keywords
        msg_lower = original_message.lower()
        
        # Create row: "add a row", "insert row", "create new row"
        if any(phrase in msg_lower for phrase in ["add a row", "add new row", "insert row", "create row", "new row"]):
            if intent in ["unknown", "clean_data"]:
                intent = "create_row"
            # Extract row data from message if present
            if "with" in msg_lower or "where" in msg_lower:
                # Try to extract key-value pairs
                pass  # LLM should handle this
        
        # Update row: "update", "edit", "change", "modify"
        if any(phrase in msg_lower for phrase in ["update row", "edit row", "change row", "modify row", "update the"]):
            if intent in ["unknown", "clean_data"]:
                intent = "update_row"
        
        # Delete row: "delete", "remove row", "drop row"
        if any(phrase in msg_lower for phrase in ["delete row", "remove row", "drop row", "delete the row"]):
            if intent in ["unknown", "clean_data"]:
                intent = "delete_row"
        
        # Drop column: "drop column", "remove column", "delete column"
        if any(phrase in msg_lower for phrase in ["drop column", "remove column", "delete column", "drop the column"]):
            if intent in ["unknown", "format_data"]:
                intent = "drop_column"
        
        # Add column: "add column", "create column", "new column"
        if any(phrase in msg_lower for phrase in ["add column", "create column", "new column", "add a column"]):
            if intent in ["unknown", "format_data"]:
                intent = "add_column"
        
        # Stats/graphs: "show stats", "statistics", "graphs", "charts"
        if any(phrase in msg_lower for phrase in ["show stats", "show statistics", "show graphs", "generate charts", "visualize", "plot"]):
            intent = "show_stats"
        
        # Slice operations: "drop first 100 rows", "remove last 50", "get first 10"
        if any(phrase in msg_lower for phrase in ["drop first", "drop last", "remove first", "remove last", "skip first", "skip last"]):
            intent = "slice_data"
        elif any(phrase in msg_lower for phrase in ["get first", "get last", "show first", "show last", "head", "tail"]):
            intent = "slice_data"
        
        # Filter operations: "filter where", "show only", "keep rows where"
        if any(phrase in msg_lower for phrase in ["filter where", "filter by", "show only", "keep rows", "select where"]):
            intent = "filter_data"
        
        # Sort operations: "sort by", "order by", "arrange"
        if any(phrase in msg_lower for phrase in ["sort by", "order by", "arrange by", "sorted by"]):
            intent = "sort_data"
        
        # Group operations: "group by", "aggregate", "summarize by"
        if any(phrase in msg_lower for phrase in ["group by", "aggregate by", "summarize by", "count by"]):
            intent = "group_data"
        
        # Validation: "validate", "check format", "is this correct", "quality check"
        if any(phrase in msg_lower for phrase in ["validate", "check format", "is this correct", "quality check", "check quality", "data validation"]):
            intent = "validate_data"

        # Update parsed result
        parsed["intent"] = intent
        parsed["parameters"] = params
        parsed["entities"] = entities
        
        logger.info(f"Enhanced intent: {parsed.get('intent')} with params: {params}")
        
        return parsed
    
    def get_intent_category(self, intent: str) -> str:
        """Get the category of an intent."""
        if intent in self.CLEANING_INTENTS:
            return "cleaning"
        elif intent in self.FORMATTING_INTENTS:
            return "formatting"
        elif intent in self.GENERATION_INTENTS:
            return "generation"
        elif intent in self.AUGMENTATION_INTENTS:
            return "augmentation"
        elif intent in self.PROFILING_INTENTS:
            return "profiling"
        elif intent in self.EXPORT_INTENTS:
            return "export"
        elif intent in self.MERGE_INTENTS:
            return "merge"
        elif intent in self.CRUD_INTENTS:
            return "crud"
        else:
            return "unknown"


# Global intent parser instance
intent_parser = IntentParser()
