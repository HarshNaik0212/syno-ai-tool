"""
Comprehensive Tests for NLP Module - Intent Parser
"""
import pytest
from app.nlp import IntentParser


class TestIntentParserParse:
    """Test intent parsing."""

    def test_parse_clean_command(self):
        """Test parsing clean data command."""
        parser = IntentParser()
        
        # Mock the Groq client response
        parser.groq_client = type('MockClient', (), {
            'parse_intent': lambda self, msg, ctx: {
                "intent": "clean_data",
                "confidence": 0.95,
                "parameters": {"operations": ["remove_nulls", "remove_duplicates"]},
                "entities": [],
                "needs_confirmation": False
            }
        })()
        
        result = parser.parse("clean this dataset by removing nulls and duplicates")
        
        assert result["intent"] == "clean_data"
        assert result["confidence"] == 0.95
        assert "operations" in result["parameters"]

    def test_parse_generate_command(self):
        """Test parsing generate synthetic command."""
        parser = IntentParser()
        
        parser.groq_client = type('MockClient', (), {
            'parse_intent': lambda self, msg, ctx: {
                "intent": "generate_synthetic",
                "confidence": 0.9,
                "parameters": {"num_rows": 1000, "model": "ctgan"},
                "entities": [],
                "needs_confirmation": False
            }
        })()
        
        result = parser.parse("generate 1000 synthetic rows using CTGAN")
        
        assert result["intent"] == "generate_synthetic"
        assert result["parameters"]["num_rows"] == 1000

    def test_parse_export_command(self):
        """Test parsing export command."""
        parser = IntentParser()
        
        parser.groq_client = type('MockClient', (), {
            'parse_intent': lambda self, msg, ctx: {
                "intent": "export_data",
                "confidence": 0.95,
                "parameters": {"format": "parquet", "destination": "local"},
                "entities": [],
                "needs_confirmation": False
            }
        })()
        
        result = parser.parse("save as parquet")
        
        assert result["intent"] == "export_data"


class TestIntentParserEnhance:
    """Test intent enhancement."""

    def test_enhance_extract_numbers(self):
        """Test extracting numbers from message."""
        parser = IntentParser()
        parsed = {
            "intent": "generate_synthetic",
            "parameters": {},
            "entities": []
        }
        
        enhanced = parser._enhance_intent(parsed, "generate 1000 synthetic rows")
        
        assert enhanced["parameters"]["num_rows"] == 1000

    def test_enhance_extract_numbers_with_k(self):
        """Test extracting numbers with K suffix."""
        parser = IntentParser()
        parsed = {
            "intent": "generate_synthetic",
            "parameters": {},
            "entities": []
        }
        
        enhanced = parser._enhance_intent(parsed, "generate 10k rows")
        
        assert enhanced["parameters"]["num_rows"] == 10000

    def test_enhance_extract_numbers_with_m(self):
        """Test extracting numbers with M suffix."""
        parser = IntentParser()
        parsed = {
            "intent": "generate_synthetic",
            "parameters": {},
            "entities": []
        }
        
        enhanced = parser._enhance_intent(parsed, "generate 1m rows")
        
        assert enhanced["parameters"]["num_rows"] == 1000000

    def test_enhance_detect_cleaning_operations(self):
        """Test detecting cleaning operations."""
        parser = IntentParser()
        parsed = {
            "intent": "clean_data",
            "parameters": {},
            "entities": []
        }
        
        enhanced = parser._enhance_intent(parsed, "remove nulls and duplicates")
        
        assert "operations" in enhanced["parameters"]
        assert "remove_nulls" in enhanced["parameters"]["operations"]
        assert "remove_duplicates" in enhanced["parameters"]["operations"]

    def test_enhance_detect_export_format_parquet(self):
        """Test detecting parquet format."""
        parser = IntentParser()
        parsed = {
            "intent": "export_data",
            "parameters": {},
            "entities": []
        }
        
        enhanced = parser._enhance_intent(parsed, "save as parquet")
        
        assert enhanced["parameters"]["format"] == "parquet"

    def test_enhance_detect_export_format_csv(self):
        """Test detecting CSV format."""
        parser = IntentParser()
        parsed = {
            "intent": "export_data",
            "parameters": {},
            "entities": []
        }
        
        enhanced = parser._enhance_intent(parsed, "save as csv")
        
        assert enhanced["parameters"]["format"] == "csv"

    def test_enhance_detect_export_s3(self):
        """Test detecting S3 destination."""
        parser = IntentParser()
        parsed = {
            "intent": "export_data",
            "parameters": {},
            "entities": []
        }
        
        enhanced = parser._enhance_intent(parsed, "export to S3")
        
        assert enhanced["parameters"]["destination"] == "s3"

    def test_enhance_detect_export_gcs(self):
        """Test detecting GCS destination."""
        parser = IntentParser()
        parsed = {
            "intent": "export_data",
            "parameters": {},
            "entities": []
        }
        
        enhanced = parser._enhance_intent(parsed, "export to GCS")
        
        assert enhanced["parameters"]["destination"] == "gcs"


class TestIntentParserCategories:
    """Test intent category classification."""

    def test_cleaning_category(self):
        """Test cleaning intent category."""
        parser = IntentParser()
        
        category = parser.get_intent_category("clean_data")
        
        assert category == "cleaning"

    def test_formatting_category(self):
        """Test formatting intent category."""
        parser = IntentParser()
        
        category = parser.get_intent_category("format_data")
        
        assert category == "formatting"

    def test_generation_category(self):
        """Test generation intent category."""
        parser = IntentParser()
        
        category = parser.get_intent_category("generate_synthetic")
        
        assert category == "generation"

    def test_augmentation_category(self):
        """Test augmentation intent category."""
        parser = IntentParser()
        
        category = parser.get_intent_category("augment_data")
        
        assert category == "augmentation"

    def test_profiling_category(self):
        """Test profiling intent category."""
        parser = IntentParser()
        
        category = parser.get_intent_category("profile_data")
        
        assert category == "profiling"

    def test_export_category(self):
        """Test export intent category."""
        parser = IntentParser()
        
        category = parser.get_intent_category("export_data")
        
        assert category == "export"

    def test_merge_category(self):
        """Test merge intent category."""
        parser = IntentParser()
        
        category = parser.get_intent_category("merge_data")
        
        assert category == "merge"

    def test_unknown_category(self):
        """Test unknown intent category."""
        parser = IntentParser()
        
        category = parser.get_intent_category("unknown_intent")
        
        assert category == "unknown"
