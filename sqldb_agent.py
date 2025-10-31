"""
SQLDBAgent - An AI-powered SQL database agent using Google Gemini
This agent can execute SQL queries, analyze database schemas, and provide intelligent database assistance.
"""

import os
import sqlite3
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
import json

try:
    import google.generativeai as genai
    from google.generativeai.types import HarmCategory, HarmBlockThreshold
except ImportError:
    print("Warning: google-generativeai not installed. Please install it using: pip install google-generativeai")


@dataclass
class QueryResult:
    """Represents the result of a SQL query execution"""
    success: bool
    data: Optional[List[Dict[str, Any]]] = None
    error: Optional[str] = None
    row_count: int = 0
    execution_time: Optional[float] = None


class SQLDBAgent:
    """
    An AI-powered SQL database agent using Google Gemini.
    
    This agent can:
    - Execute SQL queries based on natural language requests
    - Analyze database schemas
    - Generate SQL queries from natural language
    - Provide database insights and recommendations
    """
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        model_name: str = "gemini-1.5-pro",
        database_path: Optional[str] = None
    ):
        """
        Initialize the SQLDBAgent.
        
        Args:
            api_key: Google Gemini API key. If None, will try to get from GEMINI_API_KEY env var
            model_name: Name of the Gemini model to use (default: gemini-1.5-pro)
            database_path: Path to SQLite database file (optional)
        """
        # Initialize Gemini API
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError(
                "Gemini API key is required. "
                "Set it as 'api_key' parameter or GEMINI_API_KEY environment variable."
            )
        
        genai.configure(api_key=self.api_key)
        self.model_name = model_name
        self.model = genai.GenerativeModel(
            model_name=model_name,
            safety_settings={
                HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_NONE,
                HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_NONE,
                HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_NONE,
                HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_NONE,
            }
        )
        
        # Database connection
        self.database_path = database_path
        self.conn = None
        if database_path:
            self.connect_database(database_path)
    
    def connect_database(self, database_path: str) -> None:
        """
        Connect to a SQLite database.
        
        Args:
            database_path: Path to the SQLite database file
        """
        self.database_path = database_path
        self.conn = sqlite3.connect(database_path)
        self.conn.row_factory = sqlite3.Row  # Return rows as dictionaries
    
    def close_database(self) -> None:
        """Close the database connection."""
        if self.conn:
            self.conn.close()
            self.conn = None
    
    def get_schema(self) -> Dict[str, Any]:
        """
        Get the database schema information.
        
        Returns:
            Dictionary containing schema information
        """
        if not self.conn:
            raise ValueError("No database connected. Call connect_database() first.")
        
        schema = {
            "tables": {}
        }
        
        # Get all table names
        cursor = self.conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]
        
        # Get schema for each table
        for table in tables:
            cursor.execute(f"PRAGMA table_info({table})")
            columns = []
            for col in cursor.fetchall():
                columns.append({
                    "name": col[1],
                    "type": col[2],
                    "not_null": bool(col[3]),
                    "default_value": col[4],
                    "primary_key": bool(col[5])
                })
            
            # Get indexes
            cursor.execute(f"PRAGMA index_list({table})")
            indexes = [row[1] for row in cursor.fetchall()]
            
            schema["tables"][table] = {
                "columns": columns,
                "indexes": indexes
            }
        
        return schema
    
    def format_schema_for_prompt(self) -> str:
        """Format schema information as a string for prompts."""
        schema = self.get_schema()
        formatted = "Database Schema:\n"
        formatted += "=" * 50 + "\n"
        
        for table_name, table_info in schema["tables"].items():
            formatted += f"\nTable: {table_name}\n"
            formatted += "-" * 30 + "\n"
            for col in table_info["columns"]:
                pk = " (PRIMARY KEY)" if col["primary_key"] else ""
                nn = " NOT NULL" if col["not_null"] else ""
                formatted += f"  - {col['name']}: {col['type']}{pk}{nn}\n"
            if table_info["indexes"]:
                formatted += f"  Indexes: {', '.join(table_info['indexes'])}\n"
        
        return formatted
    
    def execute_query(self, query: str) -> QueryResult:
        """
        Execute a SQL query and return results.
        
        Args:
            query: SQL query to execute
            
        Returns:
            QueryResult object containing success status, data, and error information
        """
        if not self.conn:
            raise ValueError("No database connected. Call connect_database() first.")
        
        import time
        start_time = time.time()
        
        try:
            cursor = self.conn.cursor()
            cursor.execute(query)
            
            # Fetch results for SELECT queries
            if query.strip().upper().startswith("SELECT"):
                rows = cursor.fetchall()
                data = [dict(row) for row in rows]
                self.conn.commit()
                execution_time = time.time() - start_time
                return QueryResult(
                    success=True,
                    data=data,
                    row_count=len(data),
                    execution_time=execution_time
                )
            else:
                # For INSERT, UPDATE, DELETE, etc.
                self.conn.commit()
                execution_time = time.time() - start_time
                return QueryResult(
                    success=True,
                    data=None,
                    row_count=cursor.rowcount,
                    execution_time=execution_time
                )
        except Exception as e:
            execution_time = time.time() - start_time
            return QueryResult(
                success=False,
                error=str(e),
                execution_time=execution_time
            )
    
    def generate_sql(self, natural_language_query: str, context: Optional[str] = None) -> str:
        """
        Generate SQL query from natural language using Gemini.
        
        Args:
            natural_language_query: Natural language description of what to query
            context: Additional context (defaults to schema if not provided)
            
        Returns:
            Generated SQL query string
        """
        schema_info = self.format_schema_for_prompt() if self.conn else ""
        
        prompt = f"""You are an expert SQL database assistant. Generate a SQL query based on the user's natural language request.

{schema_info if schema_info else "No database schema available. Generate a generic SQL query."}

{context if context else ""}

User Request: {natural_language_query}

Instructions:
1. Generate a valid SQL query that fulfills the user's request
2. Only return the SQL query, no explanations or markdown formatting
3. Use proper SQL syntax
4. If the request is unclear, make reasonable assumptions based on the schema

SQL Query:"""

        response = self.model.generate_content(prompt)
        sql_query = response.text.strip()
        
        # Clean up the response (remove markdown code blocks if present)
        if sql_query.startswith("```"):
            sql_query = sql_query.split("```")[1]
            if sql_query.startswith("sql"):
                sql_query = sql_query[3:]
            sql_query = sql_query.strip()
        
        return sql_query
    
    def query(self, natural_language_query: str, auto_execute: bool = True) -> Any:
        """
        Process a natural language query and optionally execute it.
        
        Args:
            natural_language_query: Natural language description of what to query
            auto_execute: Whether to automatically execute the generated SQL query
            
        Returns:
            If auto_execute is True: QueryResult object
            If auto_execute is False: Generated SQL query string
        """
        sql_query = self.generate_sql(natural_language_query)
        
        if not auto_execute:
            return sql_query
        
        return self.execute_query(sql_query)
    
    def analyze_query(self, sql_query: str) -> str:
        """
        Analyze a SQL query and provide insights using Gemini.
        
        Args:
            sql_query: SQL query to analyze
            
        Returns:
            Analysis and insights about the query
        """
        schema_info = self.format_schema_for_prompt() if self.conn else ""
        
        prompt = f"""You are a SQL database expert. Analyze the following SQL query and provide insights.

{schema_info}

SQL Query:
{sql_query}

Please provide:
1. A description of what this query does
2. Potential performance considerations
3. Any potential issues or improvements
4. Expected result set characteristics

Analysis:"""

        response = self.model.generate_content(prompt)
        return response.text
    
    def get_recommendations(self, topic: Optional[str] = None) -> str:
        """
        Get database recommendations using Gemini.
        
        Args:
            topic: Specific topic for recommendations (e.g., "performance", "indexing")
            
        Returns:
            Recommendations as a string
        """
        schema_info = self.format_schema_for_prompt() if self.conn else ""
        
        prompt = f"""You are a database administration expert. Provide recommendations for this database.

{schema_info}

{"Focus on: " + topic if topic else "Provide general recommendations on:"}
- Database design and normalization
- Performance optimization
- Indexing strategies
- Query optimization
- Best practices

Recommendations:"""

        response = self.model.generate_content(prompt)
        return response.text
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit - closes database connection."""
        self.close_database()


if __name__ == "__main__":
    # Example usage
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python sqldb_agent.py <gemini_api_key> [database_path]")
        sys.exit(1)
    
    api_key = sys.argv[1]
    db_path = sys.argv[2] if len(sys.argv) > 2 else None
    
    agent = SQLDBAgent(api_key=api_key, database_path=db_path)
    
    if db_path:
        print(f"Connected to database: {db_path}")
        print("\nSchema:")
        print(agent.format_schema_for_prompt())
    
    # Example: Generate and execute a query
    if db_path:
        print("\n" + "="*50)
        print("Example: Querying database...")
        result = agent.query("Show me all tables and their row counts")
        if result.success:
            print(f"Query executed successfully. Rows: {result.row_count}")
            if result.data:
                print("\nResults:")
                for row in result.data[:5]:  # Show first 5 rows
                    print(row)
        else:
            print(f"Error: {result.error}")

