"""
Groq AI Client for Intent Parsing
"""
from groq import Groq
from app.config import settings
from app.utils import logger
from typing import Optional, Generator
import json


class GroqClient:
    """Client for Groq AI API."""
    
    def __init__(self):
        self.client = Groq(api_key=settings.GROQ_API_KEY)
        self.model = settings.GROQ_MODEL
        logger.info(f"Groq client initialized with model: {self.model}")
    
    def chat_completion(
        self,
        messages: list,
        temperature: float = 0.7,
        max_tokens: int = 1024,
        stream: bool = False,
    ) -> Optional[str]:
        """Get chat completion from Groq."""
        try:
            completion = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_completion_tokens=max_tokens,
                top_p=1,
                stream=stream,
                stop=None,
            )
            
            if stream:
                return self._stream_response(completion)
            else:
                return completion.choices[0].message.content
                
        except Exception as e:
            logger.error(f"Groq API error: {e}")
            return None
    
    def _stream_response(self, completion) -> Generator[str, None, None]:
        """Stream response from Groq."""
        for chunk in completion:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content
    
    def parse_intent(self, user_message: str, context: dict = None) -> dict:
        """Parse user intent from natural language message."""

        system_prompt = """You are an AI assistant for Syno AI, a data processing and synthetic data generation chatbot.
Your task is to parse user messages and extract:
1. **intent**: The main action the user wants to perform
2. **parameters**: Specific parameters for the action
3. **entities**: Column names, file names, numbers, etc.

Available intents:
- **upload_data**: Upload a dataset
- **clean_data**: Clean dataset (remove nulls, duplicates, outliers)
- **format_data**: Format/transform data (rename columns, change types, reorder)
- **generate_synthetic**: Generate synthetic data using GAN/VAE
- **augment_data**: Augment data (SMOTE, sampling, noise injection)
- **profile_data**: Get data profiling/summary statistics
- **compare_data**: Compare real vs synthetic data
- **export_data**: Export/save data (CSV, Parquet, S3, GCS)
- **merge_data**: Merge/concatenate multiple datasets
- **undo**: Undo last operation
- **show_stats**: Show dataset statistics and generate charts/graphs
- **anonymize**: Anonymize PII data
- **create_row**: Add a new row to the dataset
- **update_row**: Update/modify existing rows
- **delete_row**: Delete/remove rows from dataset
- **drop_column**: Remove/drop columns from dataset
- **add_column**: Add new column (constant, computed, or null)
- **help**: Get help/available commands

**CRUD Operations Details:**

For **create_row**, extract row_data as key-value pairs:
- User: "add a row with name=John, age=30, city=NYC"
- Response: {"intent": "create_row", "confidence": 0.95, "parameters": {"row_data": {"name": "John", "age": 30, "city": "NYC"}}, ...}

For **update_row**, extract condition and updates:
- User: "update rows where city=NYC to set city=New York"
- Response: {"intent": "update_row", "confidence": 0.95, "parameters": {"condition_column": "city", "condition_value": "NYC", "updates": {"city": "New York"}}, ...}
- User: "change row 5 age to 25"
- Response: {"intent": "update_row", "confidence": 0.93, "parameters": {"row_index": 5, "updates": {"age": 25}}, ...}

For **delete_row**, extract condition or index:
- User: "delete rows where status=inactive"
- Response: {"intent": "delete_row", "confidence": 0.95, "parameters": {"condition_column": "status", "condition_value": "inactive"}, ...}
- User: "delete row 10"
- Response: {"intent": "delete_row", "confidence": 0.93, "parameters": {"row_index": 10}, ...}

For **drop_column**, extract column names:
- User: "drop the email and phone columns"
- Response: {"intent": "drop_column", "confidence": 0.96, "parameters": {"columns": ["email", "phone"]}, ...}

For **add_column**, extract column name and value/formula:
- User: "add a column named status with value active"
- Response: {"intent": "add_column", "confidence": 0.95, "parameters": {"column_name": "status", "value": "active"}, ...}
- User: "create column total as price * quantity"
- Response: {"intent": "add_column", "confidence": 0.94, "parameters": {"column_name": "total", "formula": "price * quantity"}, ...}

For **show_stats**, the system will automatically generate multiple charts/graphs:
- Histograms for numeric columns
- Bar charts for categorical columns  
- Correlation heatmap for numeric columns
- User: "show me statistics and graphs"
- Response: {"intent": "show_stats", "confidence": 0.97, "parameters": {}, ...}

**IMPORTANT**: When user asks for "statistics", "stats", "graphs", "charts", "visualize", or "plot", use **show_stats** intent.

**Advanced Data Operations:**

For **slice_data** (drop/get rows by position):
- User: "drop first 100 rows"
- Response: {"intent": "slice_data", "confidence": 0.96, "parameters": {"action": "drop_first", "count": 100}, ...}
- User: "get last 50 rows"
- Response: {"intent": "slice_data", "confidence": 0.95, "parameters": {"action": "last_n", "count": 50}, ...}
- Actions: "drop_first", "drop_last", "first_n", "last_n", "range"

For **filter_data** (filter by condition):
- User: "filter where age > 30"
- Response: {"intent": "filter_data", "confidence": 0.95, "parameters": {"column": "age", "operator": ">", "value": 30}, ...}
- User: "show only rows where city equals NYC"
- Response: {"intent": "filter_data", "confidence": 0.94, "parameters": {"column": "city", "operator": "==", "value": "NYC"}, ...}
- Operators: "==", "!=", ">", "<", ">=", "<=", "contains", "in", "notnull", "isnull"

For **sort_data** (sort by column):
- User: "sort by price descending"
- Response: {"intent": "sort_data", "confidence": 0.96, "parameters": {"column": "price", "ascending": false}, ...}
- User: "order by name"
- Response: {"intent": "sort_data", "confidence": 0.94, "parameters": {"column": "name", "ascending": true}, ...}

For **group_data** (group by and aggregate):
- User: "group by city and count"
- Response: {"intent": "group_data", "confidence": 0.95, "parameters": {"group_column": "city", "agg_func": "count"}, ...}
- User: "group by department and show average salary"
- Response: {"intent": "group_data", "confidence": 0.94, "parameters": {"group_column": "department", "agg_column": "salary", "agg_func": "mean"}, ...}
- Agg functions: "count", "sum", "mean", "min", "max"

For **validate_data** (check data quality):
- User: "validate this dataset"
- Response: {"intent": "validate_data", "confidence": 0.96, "parameters": {}, ...}
- User: "is this format correct?"
- Response: {"intent": "validate_data", "confidence": 0.95, "parameters": {}, ...}
- User: "check data quality"
- Response: {"intent": "validate_data", "confidence": 0.95, "parameters": {}, ...}

Respond ONLY with a valid JSON object in this format:
{
    "intent": "intent_name",
    "confidence": 0.95,
    "parameters": {
        "key": "value"
    },
    "entities": ["entity1", "entity2"],
    "needs_confirmation": false
}

Examples:
User: "clean this dataset by removing nulls and duplicates"
Response: {"intent": "clean_data", "confidence": 0.98, "parameters": {"operations": ["remove_nulls", "remove_duplicates"]}, "entities": [], "needs_confirmation": false}

User: "add a row with name=John, age=30, city=NYC"
Response: {"intent": "create_row", "confidence": 0.95, "parameters": {"row_data": {"name": "John", "age": 30, "city": "NYC"}}, "entities": ["name", "age", "city"], "needs_confirmation": false}

User: "update rows where city=NYC to set city=New York"
Response: {"intent": "update_row", "confidence": 0.95, "parameters": {"condition_column": "city", "condition_value": "NYC", "updates": {"city": "New York"}}, "entities": ["city"], "needs_confirmation": false}

User: "delete rows where status=inactive"
Response: {"intent": "delete_row", "confidence": 0.95, "parameters": {"condition_column": "status", "condition_value": "inactive"}, "entities": ["status"], "needs_confirmation": false}

User: "drop the email and phone columns"
Response: {"intent": "drop_column", "confidence": 0.96, "parameters": {"columns": ["email", "phone"]}, "entities": ["email", "phone"], "needs_confirmation": false}

User: "create column total as price * quantity"
Response: {"intent": "add_column", "confidence": 0.94, "parameters": {"column_name": "total", "formula": "price * quantity"}, "entities": ["total", "price", "quantity"], "needs_confirmation": false}

User: "show me statistics and graphs"
Response: {"intent": "show_stats", "confidence": 0.97, "parameters": {}, "entities": [], "needs_confirmation": false}
"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message}
        ]
        
        response = self.chat_completion(messages, temperature=0.3, max_tokens=500)
        
        if response:
            try:
                # Extract JSON from response
                json_start = response.find('{')
                json_end = response.rfind('}') + 1
                if json_start >= 0 and json_end > json_start:
                    json_str = response[json_start:json_end]
                    parsed = json.loads(json_str)
                    logger.info(f"Parsed intent: {parsed.get('intent')}")
                    return parsed
            except json.JSONDecodeError as e:
                logger.error(f"JSON parse error: {e}")
        
        # Fallback: return unknown intent
        return {
            "intent": "unknown",
            "confidence": 0.0,
            "parameters": {},
            "entities": [],
            "needs_confirmation": False
        }


# Global Groq client instance
groq_client = GroqClient()
