"""
Example usage of SQLDBAgent
"""

from sqldb_agent import SQLDBAgent
import os

def main():
    # Get API key from environment or use directly
    api_key = os.getenv("GEMINI_API_KEY", "YOUR_API_KEY_HERE")
    
    # Initialize the agent
    agent = SQLDBAgent(api_key=api_key)
    
    # Example 1: Connect to a database
    # Create a sample database first
    import sqlite3
    sample_db = "sample.db"
    
    # Create sample database with some data
    conn = sqlite3.connect(sample_db)
    cursor = conn.cursor()
    
    # Create a sample table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            age INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Insert sample data
    sample_users = [
        ("Alice Johnson", "alice@example.com", 28),
        ("Bob Smith", "bob@example.com", 34),
        ("Charlie Brown", "charlie@example.com", 45),
        ("Diana Prince", "diana@example.com", 32),
    ]
    
    cursor.executemany(
        "INSERT OR IGNORE INTO users (name, email, age) VALUES (?, ?, ?)",
        sample_users
    )
    conn.commit()
    conn.close()
    
    print("Created sample database with user data.\n")
    
    # Connect agent to database
    agent.connect_database(sample_db)
    
    # Example 2: Get and display schema
    print("=" * 60)
    print("DATABASE SCHEMA")
    print("=" * 60)
    schema = agent.get_schema()
    print(agent.format_schema_for_prompt())
    
    # Example 3: Natural language query
    print("\n" + "=" * 60)
    print("NATURAL LANGUAGE QUERY")
    print("=" * 60)
    print("Query: 'Show me all users'")
    result = agent.query("Show me all users")
    
    if result.success:
        print(f"\n✓ Query executed successfully")
        print(f"Execution time: {result.execution_time:.4f} seconds")
        print(f"Rows returned: {result.row_count}\n")
        
        if result.data:
            print("Results:")
            for row in result.data:
                print(f"  {dict(row)}")
    
    # Example 4: More complex query
    print("\n" + "=" * 60)
    print("COMPLEX NATURAL LANGUAGE QUERY")
    print("=" * 60)
    print("Query: 'Find users older than 30'")
    result = agent.query("Find users older than 30")
    
    if result.success and result.data:
        print("\nResults:")
        for row in result.data:
            print(f"  {dict(row)}")
    
    # Example 5: Generate SQL without executing
    print("\n" + "=" * 60)
    print("GENERATE SQL (NO EXECUTION)")
    print("=" * 60)
    sql = agent.query("Get the count of users by age", auto_execute=False)
    print(f"Generated SQL: {sql}")
    
    # Example 6: Analyze a query
    print("\n" + "=" * 60)
    print("QUERY ANALYSIS")
    print("=" * 60)
    analysis = agent.analyze_query("SELECT * FROM users WHERE age > 30 ORDER BY name")
    print(analysis)
    
    # Example 7: Get recommendations
    print("\n" + "=" * 60)
    print("DATABASE RECOMMENDATIONS")
    print("=" * 60)
    recommendations = agent.get_recommendations()
    print(recommendations)
    
    # Clean up
    agent.close_database()
    if os.path.exists(sample_db):
        os.remove(sample_db)
        print(f"\nCleaned up: Removed {sample_db}")


if __name__ == "__main__":
    main()

