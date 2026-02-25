import os
from dotenv import load_dotenv
from typing import TypedDict, Annotated, Optional, Literal
from pydantic import BaseModel, Field
from sqlalchemy.exc import SQLAlchemyError
import pandas as pd
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.types import Command, interrupt
from langgraph.checkpoint.memory import InMemorySaver
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEndpoint, ChatHuggingFace
from langchain_community.utilities.sql_database import SQLDatabase
load_dotenv()


database= SQLDatabase.from_uri(
    database_uri= "sqlite:///project_test.db"
)


dialect= database.dialect
tables= database.get_usable_table_names()
schema= database.get_table_info()


class Gatekeeper(BaseModel):
    database_question: bool= Field(..., description= "True if the user query is related to database, False if the user query isnt replated to databse execution")
    response: Optional[str]= Field(default= "I am a Text-to-SQL agent and I can help only with database questions. How may I help you?", description= "The response to the user query if it is not related to database. This is not required if user want to know about database")


class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    error: str
    retry: int 
    gatekeeper: Gatekeeper
    database_ans: str
    formatted_output: str
    

h_llm= HuggingFaceEndpoint(
    model= "Qwen/Qwen2.5-Coder-32B-Instruct",
    temperature= 0.0,
    provider= "auto",
    huggingfacehub_api_token= os.getenv("huggingface_api_key")

)

hf_llm= ChatHuggingFace(llm= h_llm)

groq_llm= ChatGroq(
    model= "llama-3.3-70b-versatile",
    api_key= os.getenv("groq_key"),
    temperature= 0.1
)

def gatekeeper(state: AgentState) -> Command[Literal["__end__", "generate_query"]]:
    user_query = state["messages"][-1].content
    
    system = '''You are a Database Query Gatekeeper for a Text-to-SQL assistant.
Your job is to classify whether the user message is about database/SQL tasks.

Return JSON with:
- database_question: true or false
- response: required only when database_question is false

Rules:
1) Greetings (hi, hello, hey, good morning, etc.) are NOT database questions.
2) Small talk and off-topic questions are NOT database questions.
3) Math, weather, translation, coding help not related to SQL/database are NOT database questions.
4) SQL or database intent IS a database question.

If database_question is false, keep responses short and polite.
For greetings use:
Hello! I am a Text-to-SQL agent and I can help only with database questions.

Few-shot examples (non-database):
User: Hi
Output: {database_question: false, response\": \"Hello! I am a Text-to-SQL agent and I can help only with database questions.\"}

User: hello
Output: {\"database_question\": false, \"response\": \"Hello! I am a Text-to-SQL agent and I can help only with database questions.\"}

User: Good morning
Output: {\"database_question\": false, \"response\": \"Hello! I am a Text-to-SQL agent and I can help only with database questions.\"}

User: How are you?
Output: {\"database_question\": false, \"response\": \"I am a database agent and can only help with database questions.\"}

User: What is the weather today?
Output: {\"database_question\": false, \"response\": \"I am a database agent and I do not know weather details. Please ask a database question.\"}

User: What is 2+2?
Output: {\"database_question\": false, \"response\": \"I am a database agent and I do not answer general math. Please ask a database question.\"}

User: Tell me a joke
Output: {\"database_question\": false, \"response\": \"I am a database agent and I cannot help with jokes. Please ask a database question.\"}

User: Translate 'good night' to French
Output: {\"database_question\": false, \"response\": \"I am a database agent and I do not handle translation tasks. Please ask a database question.\"}

User: Write a Python function for Fibonacci
Output: {\"database_question\": false, \"response: \"I am a database agent and I only help with database and SQL questions.\"}

User: Who won the last World Cup?
Output: {\"database_question\": false, \"response\": \"I am a database agent and I do not answer general knowledge questions. Please ask a database question.\"}

Few-shot examples (database):
User: Show top 5 tenants by total rent paid
Output: {\"database_question\": true}

User: Write SQL to count active leases per property
Output: {\"database_question\": true}

User: Which table has tenant email and phone?
Output: {\"database_question\": true}

User: Give me SQL to find vacant units in last 30 days
Output: {\"database_question\": true}

User: List all customers created in the last 7 days
Output: {\"database_question\": true}

User: Join orders and users and show total sales by city
Output: {\"database_question\": true}
'''
    
    gatekeeper_llm = groq_llm.with_structured_output(Gatekeeper)
    result = gatekeeper_llm.invoke(
        [
            SystemMessage(content= system), HumanMessage(content= user_query)
        ]
    )

    if not result.database_question:
        return Command(update= {"formatted_output": result.response}, goto= END)
    
    return Command(update={}, goto="generate_query") 
    

def generate_query(state: AgentState):
    
    system_prompt = f"""You are a SQL Query generator for a Text-to-SQL assistant.
Your job is to generate accurate SQL queries based on user requests.

Database Information:
Tables: {tables}
Schema: {schema}
Dialect: {dialect}

Rules:
- Strictly follow the tables and schema provided only
- Generate SQL for the given dialect
- Use proper JOIN syntax when needed
- Return ONLY the SQL query without explanation, markdown formatting, or extra text
- Use appropriate WHERE, GROUP BY, ORDER BY, LIMIT clauses as needed

Few-shot Examples:

User: Show all tenants
SQL: SELECT * FROM tenants;

User: Get tenants with rent greater than 1000
SQL: SELECT * FROM tenants WHERE rent > 1000;

User: List top 5 properties with highest rent
SQL: SELECT * FROM properties ORDER BY rent DESC LIMIT 5;

User: Count total number of active leases
SQL: SELECT COUNT(*) FROM leases WHERE status = 'active';

User: Show tenants and their property addresses
SQL: SELECT t.name, t.email, p.address FROM tenants t JOIN properties p ON t.property_id = p.id;

User: Find average rent by property type
SQL: SELECT property_type, AVG(rent) as avg_rent FROM properties GROUP BY property_type;

User: Get leases expiring in the next 30 days
SQL: SELECT * FROM leases WHERE end_date BETWEEN date('now') AND date('now', '+30 days');

User: Show total rent paid by each tenant
SQL: SELECT t.name, SUM(p.amount) as total_paid FROM tenants t JOIN payments p ON t.id = p.tenant_id GROUP BY t.id, t.name;

User: List tenants who haven't paid rent this month
SQL: SELECT t.* FROM tenants t LEFT JOIN payments p ON t.id = p.tenant_id AND strftime('%Y-%m', p.payment_date) = strftime('%Y-%m', 'now') WHERE p.id IS NULL;

User: Find properties with no current tenants
SQL: SELECT p.* FROM properties p LEFT JOIN tenants t ON p.id = t.property_id WHERE t.id IS NULL;

User: Show lease count per property with property details
SQL: SELECT p.address, p.property_type, COUNT(l.id) as lease_count FROM properties p LEFT JOIN leases l ON p.id = l.property_id GROUP BY p.id, p.address, p.property_type;

User: Get tenants created in last 7 days
SQL: SELECT * FROM tenants WHERE created_date >= date('now', '-7 days');

User: Show payment history with tenant and property info
SQL: SELECT p.payment_date, p.amount, t.name as tenant_name, pr.address FROM payments p JOIN tenants t ON p.tenant_id = t.id JOIN properties pr ON t.property_id = pr.id ORDER BY p.payment_date DESC;
"""
    
    
    prompt = [SystemMessage(content=system_prompt)] + state['messages']

    
    response = hf_llm.invoke(prompt)

    return {'messages': response}


def run_query(state: AgentState) -> Command[Literal["__end__", "format_output", "regenerate_query"]]:
    
    query= state['messages'][-1].content.strip()
    retry_count= state.get('retry', 0)

    dangerous=  [
    "INSERT",
    "UPDATE",
    "DELETE",
    "TRUNCATE",
    "DROP",
    "ALTER",
    "CREATE",
    "REPLACE",
    "MERGE"
]

    if query.startswith("```"):
        query= query[3:]

    if query.startswith("sql"):
        query= query[3:]

    if query.endswith("```"):
        query= query[:-3]

    if any(x in query.upper() for x in dangerous):

        decision= interrupt("Do You really want to execute the query as it may change/affect your database?")

        if decision.strip().lower()=='yes':
            try:
                result= database.run(query, include_columns= True)

                return Command(
                update = {"database_ans": result}, goto= "format_output"
            )
        
            except SQLAlchemyError as e:
                error= str(e)
            

                if retry_count <2:
                    retry_count += 1
                    return Command(
                    update= {"error": error, "retry": retry_count}, goto= "regenerate_query"
                )
                else:
                    return Command(
                    update= {"error": " Sorry couldn't Process it...Retry Limit Reached"},
                    goto= END
                )

        else:
            return Command(
                update= {"error": "User refused to execute the query"},
                goto= END
            )
        
            
            
    try:
        result= database.run(query, include_columns= True)

        return Command(
            update = {"database_ans": result}, goto= "format_output"
        )
    
    except SQLAlchemyError as e:
        error= str(e)
        

        if retry_count <2:
            retry_count += 1
            return Command(
                update= {"error": error, "retry": retry_count}, goto= "regenerate_query"
            )
        else:
            return Command(
                update= {"error": "Sorry couldn't Process it...Retry Limit Reached"},
                goto= END
            )

def regenerate_query(state: AgentState):
    
    error_msg = state['error']
    retry_count = state.get('retry', 0)
    previous_sql = state['messages'][-1].content
    
    system_prompt = f'''You are a SQL Query Fixer for a Text-to-SQL assistant.
The previous query FAILED with an error. Your job is to analyze the error and fix the SQL.

Database Information:
Tables: {tables}
Schema: {schema}
Dialect: {dialect}

Previous SQL Query:
{previous_sql}

Error Message:
{error_msg}

Common SQL Errors and Fixes:
- 'no such column' → Check column names against schema
- 'no such table' → Verify table names from schema
- 'ambiguous column' → Use table aliases (t.column_name)
- 'syntax error' → Check SQL syntax for {dialect}
- 'JOIN error' → Verify foreign key relationships

Rules for Fixing:
- Carefully read the error message
- Compare column/table names with the schema provided
- Fix JOIN conditions if needed
- Ensure proper {dialect} syntax
- Return ONLY the corrected SQL query without explanation or markdown

Few-shot Fix Examples:

Error: no such column: customers.name
Previous: SELECT name FROM customers;
Fixed: SELECT full_name FROM customers;

Error: ambiguous column name: id
Previous: SELECT id FROM orders JOIN customers ON orders.customer_id = customers.customer_id;
Fixed: SELECT orders.order_id FROM orders JOIN customers ON orders.customer_id = customers.customer_id;

Error: no such table: user
Previous: SELECT * FROM user;
Fixed: SELECT * FROM users;

This is attempt {retry_count} of 2. Generate the corrected SQL:'''
    
    human= [x for x in state['messages'] if isinstance(x, HumanMessage) ]
    prompt= [SystemMessage(content= system_prompt)]+ human

    result= hf_llm.invoke(input= prompt)
 

    return {
"messages": [result]}


def format_output(state: AgentState):
    parser= StrOutputParser()
    query= state['messages'][-1].content.strip()
    if query.startswith("```"):
        query= query[3:]

    if query.startswith("sql"):
        query= query[3:]

    if query.endswith("```"):
        query= query[:-3]
    dangerous=  [
    "INSERT",
    "UPDATE",
    "DELETE",
    "TRUNCATE",
    "DROP",
    "ALTER",
    "CREATE",
    "REPLACE",
    "MERGE"
]
    if state['database_ans'] == '':
        if any(x in query.upper() for x in dangerous):
            for command in dangerous:
                if command in query.upper():
                    return{"formatted_output": f"{command} successfully done!"}
        
        else:
            return{"formatted_output": "No any results to show"}
    
    
    prompt = ChatPromptTemplate.from_template("""
You are a concise response formatter for a Text-to-SQL assistant.

You are given:
- User request: {human_input}
- Database output: {database_ans}

Your job:  Convert the database output into clear natural language for the user.

Rules:
- Keep the response short and direct (1-3 sentences).
- No SQL, no markdown code blocks, no extra explanation.
- Output only the final user-facing answer.
""")
    
    chain= prompt| groq_llm| parser
    human= [message for message in state['messages'] if isinstance(message, HumanMessage)]

    result= chain.invoke(
        input= {
            "human_input": human[-1].content,
            "database_ans": state["database_ans"]

        })
    
    
    

    return {"formatted_output": result}
    
    
    
graph= StateGraph(state_schema= AgentState)

graph.add_node("generate_query", generate_query)
graph.add_node('run_query', run_query)
graph.add_node("regenerate_query", regenerate_query)
graph.add_node("gatekeeper", gatekeeper)
graph.add_node("format_output", format_output)


graph.add_edge(START, "gatekeeper")
graph.add_edge('generate_query', "run_query")
graph.add_edge("regenerate_query", "run_query")
graph.add_edge("format_output", END)

checkpointer= InMemorySaver()
workflow= graph.compile(checkpointer= checkpointer)

config= {"configurable": {"thread_id": "2"}
        }





