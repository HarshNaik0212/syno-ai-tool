# Syno AI Backend - Complete Implementation Documentation

> **Syno AI** is a powerful backend chatbot for synthetic data generation, data cleaning, formatting, and augmentation. Users upload datasets and interact using natural language commands powered by Groq's LLM (Llama 3.1).

---

## 📁 Complete Project Structure

```
syno_ai/
├── app/                          # Main application package
│   ├── __init__.py               # Package version
│   ├── main.py                   # FastAPI application entry point
│   ├── api/                      # REST API routes
│   │   ├── __init__.py           # Router export
│   │   └── routes.py             # All API endpoints
│   ├── config/                   # Configuration management
│   │   ├── __init__.py           # Settings export
│   │   └── settings.py           # Pydantic settings from .env
│   ├── engine/                   # Core orchestration layer
│   │   ├── __init__.py           # Engine exports
│   │   ├── session_manager.py    # Session & state management
│   │   └── operation_executor.py # Operation dispatch & execution
│   ├── nlp/                      # Natural language processing
│   │   ├── __init__.py           # NLP exports
│   │   ├── groq_client.py        # Groq AI API client
│   │   └── intent_parser.py      # Intent extraction & enhancement
│   ├── cleaning/                 # Data cleaning operations
│   │   ├── __init__.py           # Cleaning exports
│   │   ├── cleaner.py            # Nulls, duplicates, outliers
│   │   └── pii_filter.py         # PII detection & anonymization
│   ├── formatting/               # Data formatting operations
│   │   ├── __init__.py           # Formatting exports
│   │   └── formatter.py          # Rename, reorder, normalize, encode
│   ├── generation/               # Synthetic data generation
│   │   ├── __init__.py           # Generation exports
│   │   └── synthetic_generator.py # CTGAN, TVAE, Gaussian, Copula
│   ├── augmentation/             # Data augmentation
│   │   ├── __init__.py           # Augmentation exports
│   │   └── augmenter.py          # SMOTE, sampling, noise, bootstrap
│   ├── validation/               # Real vs synthetic comparison
│   │   ├── __init__.py           # Validation exports
│   │   └── validator.py          # Distribution & ML utility tests
│   ├── io/                       # File I/O operations
│   │   ├── __init__.py           # I/O exports
│   │   └── data_manager.py       # Load, save, convert, merge, export
│   ├── profiling/                # Data quality profiling
│   │   ├── __init__.py           # Profiling exports
│   │   └── profiler.py           # Statistical profiles & scoring
│   ├── optimizer/                # Memory & performance optimization
│   │   ├── __init__.py           # Optimizer exports
│   │   └── optimizer.py          # Chunking, dtype optimization
│   ├── models/                   # Database models
│   │   ├── __init__.py           # Model exports
│   │   ├── database.py           # Async SQLAlchemy engine
│   │   └── db_models.py          # SQLAlchemy ORM definitions
│   └── utils/                    # Utility functions
│       ├── __init__.py           # Utils exports
│       ├── helpers.py            # ID generation, hashing, formatting
│       ├── exceptions.py         # Custom exception hierarchy
│       └── logging.py            # Structured logging setup
├── tests/                        # Comprehensive test suite
│   ├── conftest.py               # Shared fixtures & JSON logging
│   ├── test_api.py               # API endpoint tests
│   ├── test_cleaning.py          # Data cleaning tests
│   ├── test_formatting.py        # Data formatting tests
│   ├── test_generation.py        # Synthetic generation tests
│   ├── test_augmentation.py      # Data augmentation tests
│   ├── test_validation.py        # Validation comparison tests
│   ├── test_io.py                # File I/O async tests
│   ├── test_profiling.py         # Data profiling tests
│   ├── test_optimizer.py         # Memory optimization tests
│   ├── test_utils.py             # Utility function tests
│   ├── test_exceptions.py        # Exception hierarchy tests
│   ├── test_engine.py            # Session manager tests
│   ├── test_nlp.py               # Intent parser tests
│   ├── test_models.py            # Database model tests
│   ├── test_config.py            # Configuration tests
│   ├── download_datasets.py      # Dataset download script
│   └── TEST_SUITE_README.md      # Test suite documentation
├── docker-compose.yml            # PostgreSQL + Redis services
├── Dockerfile                    # Application container
├── requirements.txt              # Python dependencies
├── .env                          # Environment configuration
├── pytest.ini                    # Pytest configuration
├── README.md                     # Project readme
└── syno_ai.db                    # SQLite database (dev only)
```

---

## 📋 File-by-File Implementation Details

### **Core Application Files**

#### `app/main.py` — FastAPI Application Entry Point
**Purpose**: Creates and configures the FastAPI application
**Key Features**:
- FastAPI app factory pattern (`create_app()`)
- CORS middleware (allows all origins)
- Global exception handler (returns JSON 500 errors)
- Startup event: creates database tables automatically
- Shutdown event: logs graceful shutdown
- Health check endpoint: `GET /health`
- Root endpoint: `GET /`
- Router mounted at `/api/v1`
- Runs with Uvicorn ASGI server

---

#### `app/config/settings.py` — Configuration Management
**Purpose**: Centralized configuration loaded from environment variables
**Key Features**:
- Uses `pydantic-settings` for type-safe env var loading
- **Groq AI**: `GROQ_API_KEY`, `GROQ_MODEL` (default: `llama-3.1-8b-instant`)
- **Database**: `DATABASE_URL` (default: SQLite, supports PostgreSQL)
- **Redis**: `REDIS_URL` for caching/task queue
- **JWT**: Secret key, algorithm, token expiry
- **Storage**: `STORAGE_PATH`, `MAX_UPLOAD_SIZE` (10GB)
- **Cloud**: S3 and GCS credentials (optional)
- **Processing**: `CHUNK_SIZE`, `MEMORY_THRESHOLD_GB`, `MAX_WORKERS`
- **Logging**: Log level and file path
- Auto-creates `storage/` and `logs/` directories

---

### **API Layer**

#### `app/api/routes.py` — REST API Endpoints
**Purpose**: All HTTP API routes for the application
**Implemented Endpoints**:

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/v1/session/create` | Create a new session |
| `GET` | `/api/v1/session/{session_id}` | Get session info with datasets |
| `POST` | `/api/v1/upload` | Upload one or more files (CSV, Excel, Parquet) |
| `POST` | `/api/v1/chat` | Main chat endpoint — natural language commands |
| `GET` | `/api/v1/download/{file_id}` | Download a generated file |
| `GET` | `/api/v1/profile` | Get full data profiling report |
| `POST` | `/api/v1/undo` | Undo last operation (rollback) |
| `GET` | `/api/v1/datasets` | List all datasets in session |
| `POST` | `/api/v1/compare` | Compare real vs synthetic datasets |
| `POST` | `/api/v1/export` | Export data to CSV/Parquet/S3/GCS |
| `GET` | `/api/v1/operations` | Get operation history |
| `GET` | `/health` | Health check (service status) |
| `GET` | `/` | Root endpoint (service info) |

**Chat Command Intents Supported**:
- `clean_data` — Remove nulls, duplicates, outliers
- `generate_synthetic` — Generate synthetic data (CTGAN/TVAE/Gaussian)
- `augment_data` — SMOTE, sampling, noise injection
- `format_data` — Rename, reorder, change types, normalize
- `profile_data` / `show_stats` — Show dataset statistics
- `anonymize` — Detect and anonymize PII
- `export_data` / `save` — Export to local/S3/GCS
- `undo` — Rollback last operation

**Key Implementation Details**:
- Uses Groq LLM for natural language intent parsing
- Dispatches to `OperationExecutor` for actual data processing
- Creates new dataset records for each operation
- Stores DataFrames in memory for fast access
- Full operation history for undo/rollback support

---

### **Engine Layer**

#### `app/engine/sessionManager.py` — Session & State Management
**Purpose**: Manages user sessions, dataset state, and operation history
**Key Features**:
- In-memory session cache (`sessions` dict)
- In-memory DataFrame cache (`dataframes` dict)
- **Session CRUD**:
  - `create_session(db, user_id)` — Create session in DB + cache
  - `get_session(db, session_id)` — Fetch from DB
  - `close_session(db, session_id)` — Deactivate + cleanup
- **Dataset Management**:
  - `set_current_dataset(session_id, dataset_id)` — Switch active dataset
  - `get_current_dataset_id(session_id)` — Get active dataset
  - `store_dataframe(session_id, dataset_id, df)` — Cache DataFrame
  - `get_dataframe(session_id, dataset_id)` — Retrieve cached DataFrame
- **Operation History**:
  - `add_operation(...)` — Record operation in DB + cache
  - `get_operation_history(db, session_id)` — Full history (desc order)
  - `get_last_operation(db, session_id)` — Most recent operation
- **Chat Context**:
  - `add_response_message(session_id, message)` — Store chat messages
- Auto-cleanup of DataFrames on session close

---

#### `app/engine/operation_executor.py` — Operation Dispatch & Execution
**Purpose**: Routes natural language intents to actual data processing functions
**Key Features**:
- **Handler Registry**: Maps intents to executor methods
  - `clean_data` → `_execute_clean`
  - `format_data` → `_execute_format`
  - `generate_synthetic` → `_execute_generate`
  - `augment_data` → `_execute_augment`
  - `merge_data` → `_execute_merge`
  - `anonymize` → `_execute_anonymize`

- **`execute(db, session_id, intent, df, parameters, dataset_id)`**:
  - Validates intent exists
  - Dispatches to appropriate handler
  - Returns `(result_df, summary_dict)`
  - Logs all operations for debugging

- **Clean Execution**:
  - Chains multiple cleaning operations (nulls, duplicates, outliers)
  - Returns shape changes and operations performed

- **Format Execution**:
  - Single operations: rename, reorder, change_type, select_columns
  - Returns final column list and shape

- **Synthetic Generation**:
  - Calls `SyntheticDataGenerator` with model parameters
  - Returns model info and generated row count

- **Augmentation Execution**:
  - Supports sample, SMOTE, and noise operations
  - Returns final shape and method used

- **Merge Execution**:
  - Concat or join with another DataFrame
  - Returns left/right/result shapes

- **Anonymize Execution**:
  - Manual column specification or auto-PII detection
  - Returns list of anonymized columns

---

### **NLP Layer**

#### `app/nlp/groq_client.py` — Groq AI API Client
**Purpose**: Interface to Groq's LLM API for natural language understanding
**Key Features**:
- Initialized with `GROQ_API_KEY` and `GROQ_MODEL`
- **`chat_completion(messages, temperature, max_tokens, stream)`**:
  - Calls Groq API with configurable parameters
  - Supports streaming responses
  - Returns completion text
- **`_stream_response(completion)`**:
  - Yields chunks from streaming API
- **`parse_intent(user_message, context)`**:
  - Uses system prompt to extract:
    - `intent` — Action to perform
    - `parameters` — Configuration dict
    - `entities` — Column names, file names, etc.
  - Falls back to `{"intent": "unknown"}` on JSON parse error
  - Logs all parsed intents

---

#### `app/nlp/intent_parser.py` — Intent Extraction & Enhancement
**Purpose**: Enhances raw Groq intent with local heuristics
**Key Features**:
- **Intent Category Constants**:
  - `CLEANING_INTENTS`, `FORMATTING_INTENTS`, `GENERATION_INTENTS`
  - `AUGMENTATION_INTENTS`, `PROFILING_INTENTS`, `EXPORT_INTENTS`, `MERGE_INTENTS`
- **`parse(message, context)`**:
  - Delegates to `GroqClient.parse_intent()`
  - Calls `_enhance_intent()` for local improvements
- **`_enhance_intent(parsed, original_message)`**:
  - Extracts numbers with K/M/B suffixes (e.g., "10k" → 10000)
  - Detects cleaning operations from keywords:
    - "null"/"missing" → `remove_nulls`
    - "duplicate" → `remove_duplicates`
    - "outlier" → `remove_outliers`
  - Detects export format: "parquet", "csv", "excel"
  - Detects export destination: "s3", "gcs"
- **`get_intent_category(intent)`**:
  - Maps intent string to category: "cleaning", "formatting", "generation", etc.

---

### **Data Operations**

#### `app/cleaning/cleaner.py` — Data Cleaning Operations
**Purpose**: Clean datasets by handling nulls, duplicates, and outliers
**Key Methods**:

| Method | Description |
|--------|-------------|
| `remove_nulls(df, strategy, columns, fill_value)` | 7 strategies: drop, mean, median, mode, ffill, bfill, constant |
| `remove_duplicates(df, columns, keep)` | Remove duplicate rows, configurable subset and keep policy |
| `remove_outliers(df, method, columns, threshold, z_threshold)` | IQR or Z-score method, configurable thresholds |
| `detect_outliers(df, method, columns)` | Detect outlier indices without removal |
| `get_cleaning_report(df)` | Full quality report with nulls, duplicates, outliers, recommendations |

**Null Strategies**:
- `drop` — Remove rows with nulls
- `mean` — Fill with column mean (numeric only)
- `median` — Fill with column median (numeric only)
- `mode` — Fill with most frequent value
- `ffill` — Forward fill
- `bfill` — Backward fill
- `constant` — Fill with specified value

**Outlier Methods**:
- `iqr` — Interquartile Range (Q1 - 1.5×IQR, Q3 + 1.5×IQR)
- `zscore` — Z-score threshold (default ±3σ)

---

#### `app/cleaning/pii_filter.py` — PII Detection & Anonymization
**Purpose**: Detect and anonymize Personally Identifiable Information
**Key Features**:
- **PII Patterns** (regex):
  - Email, Phone, SSN, Credit Card, IP Address, Date of Birth, Zip Code
- **PII Column Hints**:
  - Matches column names: "email", "phone", "ssn", "name", "address", etc.
- **Detection Methods**:
  - Column name matching
  - Data pattern matching (scans first 100 values)
- **Anonymization Methods**:
  - `mask` → `"******"`
  - `hash` → Integer hash modulo 1,000,000
  - `redact` → `"[REDACTED]"`
  - `shuffle` — Randomly reorder values
  - `partial_mask` — Show first/last character, mask middle
- **Auto-Detect**:
  - If no columns specified, auto-detects PII columns and anonymizes all
- **`get_pii_report(df)`**:
  - Returns: column count, PII columns detected, risk level (high/medium/low), recommendations

---

#### `app/formatting/formatter.py` — Data Formatting & Transformation
**Purpose**: Format and transform datasets
**Key Methods**:

| Method | Description |
|--------|-------------|
| `rename_column(df, old_name, new_name)` | Rename single column |
| `rename_columns(df, mapping)` | Bulk rename with dict mapping |
| `reorder_columns(df, column_order)` | Reorder columns to specified sequence |
| `select_columns(df, columns)` | Select subset of columns |
| `drop_columns(df, columns)` | Drop specified columns |
| `change_type(df, column, dtype)` | Convert column type (int, float, str, datetime, bool, category) |
| `normalize(df, columns, method)` | Min-max, z-score, or robust normalization |
| `encode(df, columns, method)` | One-hot, label, or frequency encoding |
| `scale(df, columns, method)` | Alias for normalize |
| `apply_function(df, column, func, new_column)` | Apply callable to column |
| `bin_column(df, column, bins, labels, new_column)` | Bin numeric into categories |
| `get_schema(df)` | Return schema with dtypes, nullable, sample values |

**Normalization Methods**:
- `minmax` — Scale to [0, 1]
- `zscore` — Standardize (mean=0, std=1)
- `robust` — Median/IQR based (outlier resistant)

**Encoding Methods**:
- `onehot` — `pd.get_dummies()` with drop_first
- `label` — Category codes (0, 1, 2, ...)
- `frequency` — Replace with value counts

**Type Conversions**:
- int, float, str/string, datetime/date, bool, category
- Uses `pd.to_datetime()` for datetime
- Handles errors with `DataFormatException`

---

#### `app/generation/synthetic_generator.py` — Synthetic Data Generation
**Purpose**: Generate synthetic data using various ML models
**Key Methods**:

| Method | Description |
|--------|-------------|
| `generate(df, num_rows, model_type, match_column, epochs, verbose)` | Main entry point, dispatches to model |
| `_generate_ctgan(df, num_rows, epochs, verbose)` | SDV CTGANSynthesizer (falls back to Gaussian) |
| `_generate_tvae(df, num_rows, epochs, verbose)` | SDV TVAESynthesizer (falls back to Gaussian) |
| `_generate_gaussian(df, num_rows)` | Normal distribution for numeric, random choice for categorical |
| `_generate_uniform(df, num_rows)` | Uniform distribution fallback |
| `_generate_copula(df, num_rows)` | SDV GaussianCopulaSynthesizer |
| `generate_conditional(df, conditions, num_rows, model_type)` | Generate with conditions (falls back to filter+sample) |
| `save_model(model_info, path)` | Save model metadata to registry |
| `get_model_info(model_id)` | Retrieve model metadata |

**Model Types**:
- `ctgan` — Conditional Tabular GAN (best for complex distributions)
- `tvae` — Tabular Variational Autoencoder
- `gaussian` — Simple normal distribution (fast, no training)
- `uniform` — Uniform random sampling
- `copula` — Gaussian Copula (captures correlations)

**Fallback Chain**:
- CTGAN/TVAE/Copula → Gaussian (if SDV not installed or training fails)

**Conditional Generation**:
- Uses SDV `Condition` object for column-value constraints
- Falls back to filtering source data + sampling if SDV unavailable

---

#### `app/augmentation/augmenter.py` — Data Augmentation
**Purpose**: Augment datasets using various techniques
**Key Methods**:

| Method | Description |
|--------|-------------|
| `sample(df, num_rows, method, column, random_state)` | Random, stratified, head, or tail sampling |
| `smote(df, target_column, sampling_strategy, random_state)` | SMOTE oversampling (falls back to random oversampling) |
| `_random_oversample(df, target_column, sampling_strategy)` | Fallback: duplicate minority class rows |
| `add_noise(df, columns, noise_level, noise_type, random_state)` | Add Gaussian, Uniform, or Laplace noise |
| `augment_with_synthetic(df, num_synthetic, method, target_column)` | SMOTE, noise, or interpolation augmentation |
| `bootstrap(df, n_iterations, sample_size)` | Generate bootstrap samples |

**Sampling Methods**:
- `random` — `df.sample(n, replace=True/False)`
- `stratified` — Group by column, sample proportionally
- `head` — First N rows
- `tail` — Last N rows

**SMOTE**:
- Uses `imblearn.over_sampling.SMOTE`
- Auto-encodes categorical columns to numeric
- Falls back to random oversampling if imbalanced-learn unavailable

**Noise Types**:
- `gaussian` — Normal distribution noise
- `uniform` — Uniform distribution noise
- `laplace` — Laplace distribution noise
- Noise level is fraction of column std (default 0.1)

**Interpolation**:
- Pick two random rows, interpolate numeric columns with random alpha

---

#### `app/validation/validator.py` — Real vs Synthetic Comparison
**Purpose**: Validate and compare real vs synthetic datasets
**Key Methods**:

| Method | Description |
|--------|-------------|
| `compare_distributions(real_df, synthetic_df, columns)` | Per-column distribution comparison |
| `_compare_numeric_distribution(real, synthetic)` | KS test, T-test, similarity score |
| `_compare_categorical_distribution(real, synthetic)` | Chi-square test, Jensen-Shannon divergence |
| `_jensen_shannon_divergence(p, q)` | JS distance calculation |
| `compare_correlations(real_df, synthetic_df)` | Correlation matrix comparison |
| `ml_utility_test(real_df, synthetic_df, target_column, n_folds)` | Train on synthetic, test on real |
| `get_validation_report(real_df, synthetic_df, target_column)` | Comprehensive report with grade |
| `_get_quality_grade(score)` | Excellent/Good/Fair/Poor/Very Poor |

**Numeric Comparison**:
- **KS Test**: Kolmogorov-Smirnov test (p > 0.05 → same distribution)
- **T Test**: Independent t-test for means comparison
- **Similarity Score**: 1.0 - KS statistic (0-1 scale)

**Categorical Comparison**:
- **Chi-Square Test**: Distribution independence
- **Jensen-Shannon Divergence**: Symmetric distribution distance
- Top 5 categories for each

**ML Utility Test**:
- Train RandomForest on synthetic data
- Cross-validate on real data
- Compare to model trained on real data
- Returns `utility_ratio` (synthetic/real performance)

**Quality Grades**:
- ≥90: "Excellent"
- ≥75: "Good"
- ≥60: "Fair"
- ≥40: "Poor"
- <40: "Very Poor"

---

### **I/O & Storage**

#### `app/io/data_manager.py` — File I/O Operations
**Purpose**: Handle data loading, saving, conversion, merging, and cloud export
**Key Methods**:

| Method | Description |
|--------|-------------|
| `load_file(file_path, format)` | Load CSV, Parquet, Excel, JSON to DataFrame |
| `save_file(df, filename, format, session_id)` | Save DataFrame to file, returns (file_id, file_path) |
| `convert_format(input_path, output_format, output_path)` | Convert between formats |
| `merge_files(file_paths, how, on)` | Concatenate or join multiple files |
| `upload_files(files, session_id)` | Upload multiple (filename, content) tuples |
| `export_to_s3(df, bucket, key, format)` | Export to AWS S3 via boto3 |
| `export_to_gcs(df, bucket, blob_name, format, credentials_path)` | Export to Google Cloud Storage |
| `get_file_info(file_path)` | Get file metadata (size, format, timestamps) |
| `cleanup_session(session_id)` | Remove session directory |

**Supported Formats**: CSV, Parquet, Excel, JSON

**CSV Loading**:
- Tries encodings: UTF-8 → Latin-1 → CP1252
- Falls back to `errors='replace'`

**File Organization**:
- Files stored in `{STORAGE_PATH}/{session_id}/`
- Auto-creates session directories

**Cloud Export**:
- S3: Uses boto3, requires AWS credentials
- GCS: Uses google-cloud-storage, requires service account JSON

---

### **Profiling & Optimization**

#### `app/profiling/profiler.py` — Data Quality Profiling
**Purpose**: Generate comprehensive data profiles and quality reports
**Key Methods**:

| Method | Description |
|--------|-------------|
| `profile(df, sample_size)` | Full profile with overview, columns, missing values, duplicates, correlations, quality score, recommendations |
| `_get_overview(df)` | Row/column counts, memory usage, type distribution |
| `_get_column_profiles(df)` | Per-column: dtype, null stats, unique counts, numeric stats, top values, PII detection |
| `_get_missing_values(df)` | Null counts, percentages, pattern classification |
| `_get_duplicates_info(df)` | Duplicate rows, per-column duplicates |
| `_get_correlations(df)` | Correlation matrix, highly correlated pairs (>0.7) |
| `_get_data_quality_score(df)` | Weighted score: completeness (40%), uniqueness (30%), consistency (30%) |
| `_get_recommendations(df)` | Actionable recommendations |
| `get_summary_stats(df)` | Quick summary: shape, memory, null count, column lists |

**Missing Value Patterns**:
- `high_missing` (>50%)
- `moderate_missing` (20-50%)
- `low_missing` (5-20%)
- `minimal_missing` (<5%)

**Quality Score Weights**:
- Completeness: 40%
- Uniqueness: 30%
- Consistency: 30%

**Grades**: A (≥90), B (≥80), C (≥70), D (≥60), F (<60)

---

#### `app/optimizer/optimizer.py` — Memory & Performance Optimization
**Purpose**: Optimize data processing for large files
**Key Methods**:

| Method | Description |
|--------|-------------|
| `is_large_file(file_path)` | Check if file exceeds memory threshold |
| `get_optimal_chunk_size(file_size_bytes, available_memory_mb)` | Calculate chunk size based on memory |
| `read_large_csv(file_path, chunk_size, **kwargs)` | Generator yielding DataFrame chunks |
| `process_in_chunks(file_path, process_func, output_path, chunk_size)` | Process file incrementally |
| `optimize_dtypes(df)` | Reduce memory by downcasting int/float, converting to category |
| `downsample_for_preview(df, max_rows, method)` | Head/tail/sample/stratified downsampling |
| `stream_processing(file_path, operations, output_path, chunk_size)` | Apply multiple operations in chunks |
| `get_memory_usage(df)` | Detailed memory breakdown by column |

**Dtype Optimization**:
- Integers: Downcast to int8/16/32/64 or uint8/16/32/64 based on range
- Floats: Downcast float64 → float32 if in range
- Objects: Convert to category if unique ratio < 50% and > 1000 rows

**Chunk Processing**:
- Uses 10% of available memory per chunk
- Supports incremental CSV writing (append mode)

---

### **Database Models**

#### `app/models/database.py` — Database Connection
**Purpose**: Async SQLAlchemy engine management
**Key Features**:
- Creates async engine from `settings.DATABASE_URL`
- `create_tables()` — Creates all tables via `Base.metadata.create_all`
- `get_session()` — Yields async session for dependency injection
- Uses `future=True` for SQLAlchemy 2.0 style

---

#### `app/models/db_models.py` — SQLAlchemy ORM Definitions
**Purpose**: Database model definitions
**Models**:

| Model | Table | Description |
|-------|-------|-------------|
| `Session` | `sessions` | User sessions with datasets and operations relationships |
| `Dataset` | `datasets` | Dataset metadata (name, format, rows, columns, synthetic flag, parent FK) |
| `Operation` | `operations` | Operation history (type, command, status, input/output datasets, parameters, results) |
| `ModelRegistry` | `model_registry` | Trained models (name, type, config, metrics, active flag) |

**Relationships**:
- `Session` → `Dataset` (one-to-many, cascade delete)
- `Session` → `Operation` (one-to-many, cascade delete)
- `Dataset` → self (parent-child for derived datasets)

---

### **Utilities**

#### `app/utils/helpers.py` — Utility Functions
**Purpose**: Common helper functions used across the application
**Functions**:

| Function | Description |
|----------|-------------|
| `generate_file_id()` | Generate UUID4 string for file IDs |
| `generate_session_id()` | Generate UUID4 string for session IDs |
| `get_file_hash(file_path)` | MD5 hash of file contents |
| `detect_file_format(file_path)` | Map extension to format string (csv, parquet, excel, json) |
| `get_file_size_mb(file_path)` | File size in megabytes |
| `is_large_file(file_path, threshold_gb)` | Check if file exceeds threshold |
| `safe_read_csv(file_path, nrows)` | CSV read with encoding fallback (UTF-8 → Latin-1) |
| `format_number(num)` | Format with K/M/B suffixes (e.g., 1234 → "1.23K") |

---

#### `app/utils/exceptions.py` — Custom Exception Hierarchy
**Purpose**: Structured exception classes for error handling
**Exception Hierarchy**:

```
SynoAIException (base)
├── DataUploadException (code: DATA_UPLOAD_ERROR)
├── DataCleaningException (code: DATA_CLEANING_ERROR)
├── DataFormatException (code: DATA_FORMAT_ERROR)
├── SyntheticDataException (code: SYNTHETIC_DATA_ERROR)
├── SessionException (code: SESSION_ERROR)
├── IntentParseException (code: INTENT_PARSE_ERROR)
└── ExportException (code: EXPORT_ERROR)
```

Each exception has:
- `message` — Human-readable error description
- `code` — Machine-readable error code for API responses

---

#### `app/utils/logging.py` — Logging Configuration
**Purpose**: Structured logging setup
**Features**:
- Console handler (DEBUG level)
- File handler (INFO level, configurable path)
- Configured from `settings.LOG_LEVEL` and `settings.LOG_FILE`
- Used throughout the application via `from app.utils import logger`

---

## 🚀 Complete Feature List

### **Data Operations**
- ✅ **Upload**: CSV, Excel, Parquet, JSON files
- ✅ **Cleaning**: Remove nulls (7 strategies), duplicates, outliers (IQR/Z-score)
- ✅ **Formatting**: Rename, reorder, select/drop columns, type conversion, normalization, encoding, binning
- ✅ **Synthetic Generation**: CTGAN, TVAE, Gaussian, Uniform, Copula models
- ✅ **Augmentation**: Random/stratified/head/tail sampling, SMOTE, noise injection, interpolation, bootstrap
- ✅ **Validation**: Distribution comparison (KS test, T-test, Chi-square), correlation analysis, ML utility testing
- ✅ **Profiling**: Comprehensive data quality reports with scoring and recommendations
- ✅ **PII Protection**: Auto-detection (email, phone, SSN, credit card, IP, DOB), 5 anonymization methods
- ✅ **Export**: CSV, Parquet, Excel, JSON, S3, GCS
- ✅ **Undo**: Full operation history with rollback support
- ✅ **Merge**: Concatenate or join multiple datasets

### **Natural Language Interface**
- ✅ **Intent Parsing**: Groq LLM-powered natural language understanding
- ✅ **Command Examples**:
  - "clean this dataset by removing nulls and duplicates"
  - "generate 1000 synthetic rows using CTGAN"
  - "rename column cust_id to customer_id"
  - "show me summary statistics"
  - "save as parquet"
  - "undo last operation"
  - "anonymize PII columns"
  - "give me 10k stratified samples by income"
- ✅ **Smart Enhancement**: Number extraction (K/M/B suffixes), keyword-based operation detection

### **Infrastructure**
- ✅ **FastAPI**: Modern async web framework
- ✅ **PostgreSQL**: Production-ready database (Docker container)
- ✅ **Redis**: Caching and task queue support
- ✅ **SQLite**: Development database (auto-created)
- ✅ **Docker**: Containerized deployment with docker-compose
- ✅ **Health Checks**: Service status monitoring
- ✅ **Structured Logging**: Console + file logging with configurable levels

### **Performance**
- ✅ **Chunked Processing**: Handle large files incrementally
- ✅ **Memory Optimization**: Dtype downcasting, category conversion
- ✅ **Streaming**: Process files without loading entirely into memory
- ✅ **In-Memory Caching**: DataFrames cached for fast access
- ✅ **Preview Downsampling**: Head/tail/sample/stratified preview

### **Testing**
- ✅ **212 Tests Passing (100%)** across 16 test files
- ✅ **JSON Test Logging**: Results saved to `logs/test_results_*.json`
- ✅ **Comprehensive Coverage**: API, cleaning, formatting, generation, augmentation, validation, I/O, profiling, optimizer, utils, exceptions, engine, NLP, models, config
- ✅ **Sample Datasets**: Iris, Titanic, Tips, Diamonds, MPG, Penguins (CSV, Parquet, Excel)

---

## 🔧 Tech Stack

| Category | Technology |
|----------|------------|
| **Framework** | FastAPI + Uvicorn |
| **NLP/LLM** | Groq (Llama 3.1-8b-instant) |
| **Data Processing** | pandas, Polars, NumPy, Dask |
| **ML Models** | SDV (CTGAN/TVAE/Copula), scikit-learn, PyTorch |
| **Database** | SQLite (dev), PostgreSQL (prod), asyncpg |
| **Cache/Queue** | Redis, Celery |
| **Storage** | Local filesystem, AWS S3 (boto3), Google Cloud Storage |
| **Profiling** | ydata-profiling, matplotlib, plotly, seaborn |
| **Testing** | pytest, pytest-asyncio, pytest-cov |
| **Deployment** | Docker, docker-compose |

---

## 📊 API Endpoints Summary

### **Session Management**
- `POST /api/v1/session/create` — Create session
- `GET /api/v1/session/{session_id}` — Get session info
- `GET /api/v1/datasets` — List datasets
- `GET /api/v1/operations` — Get operation history

### **Data Operations**
- `POST /api/v1/upload` — Upload files
- `POST /api/v1/chat` — Execute natural language commands
- `GET /api/v1/profile` — Get data profile
- `POST /api/v1/undo` — Rollback last operation
- `GET /api/v1/download/{file_id}` — Download file
- `POST /api/v1/compare` — Compare real vs synthetic
- `POST /api/v1/export` — Export data

### **System**
- `GET /health` — Health check
- `GET /` — Service info
- `GET /docs` — Swagger UI (interactive API docs)
- `GET /redoc` — ReDoc (alternative API docs)

---

## 📝 Configuration (.env)

```env
# Required
GROQ_API_KEY=your-api-key-here

# Optional (with defaults)
GROQ_MODEL=llama-3.1-8b-instant
DATABASE_URL=postgresql+asyncpg://syno_ai:syno_ai_secret@localhost:5432/syno_ai
STORAGE_PATH=./storage
LOG_LEVEL=INFO
```

---

## 🐳 Docker Services

| Service | Image | Ports | Purpose |
|---------|-------|-------|---------|
| `syno-ai-api` | Custom build | 8000 | FastAPI application |
| `syno-ai-postgres` | postgres:15-alpine | 5432 | PostgreSQL database |
| `syno-ai-redis` | redis:7-alpine | 6379 | Redis cache |

---

**Version**: 0.1.0  
**License**: MIT  
**Documentation**: http://localhost:8000/docs
