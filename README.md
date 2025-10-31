# SQLDBAgent - AI-Powered SQL Database Agent using Google Gemini

A powerful Python agent that leverages Google's Gemini AI to interact with SQL databases using natural language. This agent can generate SQL queries, execute them, analyze database schemas, and provide intelligent database recommendations.

## Features

- 🤖 **Natural Language to SQL**: Convert natural language queries into SQL using Gemini AI
- 🔍 **Schema Analysis**: Automatically analyze database schemas and structure
- ⚡ **Query Execution**: Execute SQL queries and return structured results
- 📊 **Query Analysis**: Get AI-powered insights about SQL queries
- 💡 **Recommendations**: Receive database optimization and best practice recommendations
- 🔒 **Safe Query Execution**: Built-in error handling and transaction management
- 🎯 **Context-Aware**: Uses database schema context to generate accurate SQL queries

## Prerequisites

- Python 3.8 or higher
- Google Gemini API key ([Get one here](https://makersuite.google.com/app/apikey))
- SQLite3 (included with Python)

## Installation

1. **Clone or download this repository**

```bash
cd SQLDb
```

2. **Install dependencies**

```bash
pip install -r requirements.txt
```

3. **Set up your API key**

You can set your Gemini API key in one of two ways:

**Option A: Environment Variable (Recommended)**
```bash
export GEMINI_API_KEY="your-api-key-here"
```

**Option B: Direct Initialization**
```python
agent = SQLDBAgent(api_key="your-api-key-here")
```

## Quick Start

### Basic Usage

```python
from sqldb_agent import SQLDBAgent
import os

# Initialize the agent
agent = SQLDBAgent(api_key=os.getenv("GEMINI_API_KEY"))

# Connect to a database
agent.connect_database("my_database.db")

# Query using natural language
result = agent.query("Show me all users")

if result.success:
    print(f"Found {result.row_count} rows")
    for row in result.data:
        print(row)
```

### Using Context Manager

```python
from sqldb_agent import SQLDBAgent

with SQLDBAgent(api_key="your-key", database_path="db.db") as agent:
    result = agent.query("Find all products with price greater than 100")
    if result.success:
        print(result.data)
```

## API Reference

### SQLDBAgent Class

#### Initialization

```python
SQLDBAgent(
    api_key: Optional[str] = None,      # Gemini API key (or use env var)
    model_name: str = "gemini-1.5-pro",  # Gemini model to use
    database_path: Optional[str] = None   # Optional database path
)
```

#### Methods

##### `connect_database(database_path: str) -> None`
Connect to a SQLite database file.

```python
agent.connect_database("path/to/database.db")
```

##### `close_database() -> None`
Close the current database connection.

```python
agent.close_database()
```

##### `get_schema() -> Dict[str, Any]`
Get the complete database schema as a dictionary.

```python
schema = agent.get_schema()
print(schema["tables"])  # Dictionary of all tables
```

##### `format_schema_for_prompt() -> str`
Format the schema as a readable string for prompts.

```python
schema_str = agent.format_schema_for_prompt()
print(schema_str)
```

##### `execute_query(query: str) -> QueryResult`
Execute a raw SQL query.

```python
result = agent.execute_query("SELECT * FROM users WHERE age > 25")
if result.success:
    print(result.data)  # List of dictionaries
    print(result.row_count)
    print(result.execution_time)
else:
    print(result.error)
```

##### `generate_sql(natural_language_query: str, context: Optional[str] = None) -> str`
Generate SQL query from natural language using Gemini.

```python
sql = agent.generate_sql("Find all users older than 30")
print(sql)  # Output: SELECT * FROM users WHERE age > 30
```

##### `query(natural_language_query: str, auto_execute: bool = True) -> Any`
Process natural language and optionally execute the generated SQL.

```python
# Generate and execute
result = agent.query("Show me the top 10 users by age")

# Generate only (don't execute)
sql = agent.query("Count users by department", auto_execute=False)
```

##### `analyze_query(sql_query: str) -> str`
Get AI-powered analysis of a SQL query.

```python
analysis = agent.analyze_query("SELECT * FROM users WHERE age > 30")
print(analysis)  # Returns insights about the query
```

##### `get_recommendations(topic: Optional[str] = None) -> str`
Get database recommendations from Gemini.

```python
# General recommendations
recs = agent.get_recommendations()

# Topic-specific recommendations
perf_recs = agent.get_recommendations("performance")
```

### QueryResult Class

The `QueryResult` dataclass contains:

- `success: bool` - Whether the query executed successfully
- `data: Optional[List[Dict[str, Any]]]` - Query results (for SELECT queries)
- `error: Optional[str]` - Error message if execution failed
- `row_count: int` - Number of rows returned or affected
- `execution_time: Optional[float]` - Query execution time in seconds

## Examples

### Example 1: Basic Query

```python
from sqldb_agent import SQLDBAgent
import os

agent = SQLDBAgent(api_key=os.getenv("GEMINI_API_KEY"))
agent.connect_database("myapp.db")

# Natural language query
result = agent.query("Get all active users from the users table")

if result.success:
    print(f"Found {result.row_count} active users")
    for user in result.data:
        print(user)
```

### Example 2: Complex Query with Conditions

```python
result = agent.query(
    "Find all orders placed in the last 30 days with total amount greater than $500"
)

if result.success:
    print(f"Found {result.row_count} orders")
    for order in result.data:
        print(f"Order ID: {order['id']}, Amount: ${order['total']}")
```

### Example 3: Schema Analysis

```python
# Get schema information
schema = agent.get_schema()

for table_name, table_info in schema["tables"].items():
    print(f"\nTable: {table_name}")
    for col in table_info["columns"]:
        print(f"  - {col['name']}: {col['type']}")
```

### Example 4: Query Analysis

```python
sql = "SELECT u.name, o.total FROM users u JOIN orders o ON u.id = o.user_id WHERE o.total > 100"
analysis = agent.analyze_query(sql)
print(analysis)
```

### Example 5: Get Recommendations

```python
# General recommendations
recommendations = agent.get_recommendations()
print(recommendations)

# Performance-specific recommendations
perf_tips = agent.get_recommendations("performance")
print(perf_tips)
```

### Example 6: Generate SQL Without Executing

```python
# Just generate the SQL
sql = agent.query("Count products by category", auto_execute=False)
print(f"Generated SQL: {sql}")

# Now you can review or modify it before executing
modified_sql = sql.replace("COUNT(*)", "COUNT(*) as product_count")
result = agent.execute_query(modified_sql)
```

## Running the Example

The repository includes an example script that demonstrates all features:

```bash
python example_usage.py
```

This will:
1. Create a sample database
2. Demonstrate schema analysis
3. Show natural language querying
4. Display query analysis
5. Show recommendations

## Configuration

### Available Gemini Models

- `gemini-1.5-pro` (default) - Best for complex queries and analysis
- `gemini-1.5-flash` - Faster, good for simple queries
- `gemini-pro` - Legacy model

```python
agent = SQLDBAgent(
    api_key="your-key",
    model_name="gemini-1.5-flash"  # Use faster model
)
```

### Safety Settings

The agent is configured to allow all content types by default for database queries. You can modify safety settings in the `sqldb_agent.py` file if needed.

## Error Handling

The agent includes comprehensive error handling:

```python
result = agent.query("Some query")

if result.success:
    # Handle successful query
    process_data(result.data)
else:
    # Handle error
    print(f"Query failed: {result.error}")
    # result.error contains the error message
```

## Limitations

1. **SQLite Only**: Currently supports SQLite databases only. Support for other databases (PostgreSQL, MySQL) can be added by modifying the connection logic.

2. **Read-Only Safety**: For production use, consider adding read-only mode or query validation before execution.

3. **API Rate Limits**: Google Gemini API has rate limits. For high-volume usage, implement rate limiting and caching.

4. **Query Validation**: The agent doesn't validate SQL before execution. Always review generated queries in production environments.

## Security Considerations

- **API Key Security**: Never commit your API key to version control. Use environment variables or secure configuration management.

- **SQL Injection**: While the agent uses parameterized queries internally, always validate and sanitize user inputs when building queries.

- **Database Permissions**: Connect with the minimum required database permissions for your use case.

- **Query Review**: Review generated SQL queries before executing in production databases.

## Contributing

Contributions are welcome! Areas for improvement:

- Support for PostgreSQL, MySQL, and other databases
- Query caching and optimization
- Query validation and safety checks
- Enhanced error messages and debugging
- Batch query processing
- Connection pooling

## License

This project is provided as-is for educational and development purposes.

## Support

For issues, questions, or contributions:

1. Check the example usage file
2. Review the API reference
3. Ensure your API key is valid
4. Verify database connection and permissions

## Acknowledgments

- Built with [Google Gemini AI](https://deepmind.google/technologies/gemini/)
- Uses Python's built-in `sqlite3` library

## Changelog

### Version 1.0.0
- Initial release
- Natural language to SQL conversion
- Schema analysis
- Query execution and analysis
- Database recommendations
- Support for SQLite databases

---

**Happy Querying!** 🚀

