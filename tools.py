import logging
from livekit.agents import function_tool, RunContext
import requests
from langchain_community.tools import DuckDuckGoSearchRun
import os
import smtplib
from email.mime.multipart import MIMEMultipart  
from email.mime.text import MIMEText
from typing import Optional

@function_tool()
async def get_weather(
    context: RunContext,  # type: ignore
    city: str) -> str:
    """
    Get the current weather for a given city.
    """
    try:
        response = requests.get(
            f"https://wttr.in/{city}?format=3")
        if response.status_code == 200:
            logging.info(f"Weather for {city}: {response.text.strip()}")
            return response.text.strip()   
        else:
            logging.error(f"Failed to get weather for {city}: {response.status_code}")
            return f"Could not retrieve weather for {city}."
    except Exception as e:
        logging.error(f"Error retrieving weather for {city}: {e}")
        return f"An error occurred while retrieving weather for {city}." 

@function_tool()
async def search_web(
    context: RunContext,  # type: ignore
    query: str) -> str:
    """
    Search the web using DuckDuckGo.
    """
    try:
        results = DuckDuckGoSearchRun().run(tool_input=query)
        logging.info(f"Search results for '{query}': {results}")
        return results
    except Exception as e:
        logging.error(f"Error searching the web for '{query}': {e}")
        return f"An error occurred while searching the web for '{query}'."    

@function_tool()    
async def send_email(
    context: RunContext,  # type: ignore
    to_email: str,
    subject: str,
    message: str,
    cc_email: Optional[str] = None
) -> str:
    """
    Send an email through Gmail.
    
    Args:
        to_email: Recipient email address
        subject: Email subject line
        message: Email body content
        cc_email: Optional CC email address
    """
    try:
        # Gmail SMTP configuration
        smtp_server = "smtp.gmail.com"
        smtp_port = 587
        
        # Get credentials from environment variables
        gmail_user = os.getenv("GMAIL_USER")
        gmail_password = os.getenv("GMAIL_APP_PASSWORD")  # Use App Password, not regular password
        
        if not gmail_user or not gmail_password:
            logging.error("Gmail credentials not found in environment variables")
            return "Email sending failed: Gmail credentials not configured."
        
        # Create message
        msg = MIMEMultipart()
        msg['From'] = gmail_user
        msg['To'] = to_email
        msg['Subject'] = subject
        
        # Add CC if provided
        recipients = [to_email]
        if cc_email:
            msg['Cc'] = cc_email
            recipients.append(cc_email)
        
        # Attach message body
        msg.attach(MIMEText(message, 'plain'))
        
        # Connect to Gmail SMTP server
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()  # Enable TLS encryption
        server.login(gmail_user, gmail_password)
        
        # Send email
        text = msg.as_string()
        server.sendmail(gmail_user, recipients, text)
        server.quit()
        
        logging.info(f"Email sent successfully to {to_email}")
        return f"Email sent successfully to {to_email}"
        
    except smtplib.SMTPAuthenticationError:
        logging.error("Gmail authentication failed")
        return "Email sending failed: Authentication error. Please check your Gmail credentials."
    except smtplib.SMTPException as e:
        logging.error(f"SMTP error occurred: {e}")
        return f"Email sending failed: SMTP error - {str(e)}"
    except Exception as e:
        logging.error(f"Error sending email: {e}")
        return f"An error occurred while sending email: {str(e)}"

# import os
# import uuid
# import shutil
# import logging
# import torch
# import PyPDF2
# from transformers import BertTokenizer, AutoModel
# from opensearchpy import OpenSearch
# from openai import OpenAI

# # Directories
# PENDING_DIR = "documents/pending"
# INDEXED_DIR = "documents/indexed"

# # ---------------------------
# # 🔹 Function 1: Ingestion
# # ---------------------------
# @function_tool()
# async def rag(context: RunContext) -> str:
#     """
#     Process PDFs in pending/ → index in OpenSearch → move to indexed/
#     """
#     try:
#         os.makedirs(PENDING_DIR, exist_ok=True)
#         os.makedirs(INDEXED_DIR, exist_ok=True)

#         # Tokenizer + Embedding model
#         tokenizer = BertTokenizer.from_pretrained("bert-base-uncased")
#         model = AutoModel.from_pretrained("sentence-transformers/all-MiniLM-L6-v2")

#         # OpenSearch client
#         client = OpenSearch(
#             hosts=[{"host": os.getenv("OPENSEARCH_HOST"),
#                     "port": int(os.getenv("OPENSEARCH_PORT", 9200))}],
#             http_auth=(os.getenv("OPENSEARCH_USERNAME"), os.getenv("OPENSEARCH_PASSWORD")),
#             use_ssl=os.getenv("OPENSEARCH_USE_SSL", "true").lower() == "true",
#             verify_certs=os.getenv("OPENSEARCH_VERIFY_CERTS", "true").lower() == "false"
#         )

#         processed_files = 0

#         for filename in os.listdir(PENDING_DIR):
#             if not filename.lower().endswith(".pdf"):
#                 continue

#             file_path = os.path.join(PENDING_DIR, filename)
#             doc_id = str(uuid.uuid4())

#             # Extract text
#             text = ""
#             with open(file_path, "rb") as f:
#                 reader = PyPDF2.PdfReader(f)
#                 for page in reader.pages:
#                     text += page.extract_text() or ""

#             if not text.strip():
#                 logging.warning(f"No text in {filename}")
#                 continue

#             # Chunk into manageable pieces
#             tokens = tokenizer.tokenize(text)
#             max_len = 128
#             chunks = [tokenizer.convert_tokens_to_string(tokens[i:i+max_len])
#                       for i in range(0, len(tokens), max_len)]

#             # Create embeddings & index in OpenSearch
#             for idx, chunk in enumerate(chunks):
#                 inputs = tokenizer(chunk, return_tensors="pt", truncation=True, max_length=128)
#                 with torch.no_grad():
#                     outputs = model(**inputs)
#                     embedding = outputs.last_hidden_state.mean(dim=1).squeeze().tolist()

#                 doc = {
#                     "id": f"voicy_{doc_id}_{idx}",
#                     "text": chunk,
#                     "embedding": embedding
#                 }

#                 client.index(index="rag_index", id=doc["id"], body=doc)

#             # Move file → indexed/
#             shutil.move(file_path, os.path.join(INDEXED_DIR, filename))
#             processed_files += 1

#         if processed_files == 0:
#             return "No pending PDFs to process."
#         return f"{processed_files} PDFs processed and moved to indexed/."

#     except Exception as e:
#         logging.error(f"RAG ingestion failed: {e}")
#         return f"RAG ingestion failed: {str(e)}"


# # ---------------------------
# # 🔹 Function 2: Search + Summarize
# # ---------------------------
# @function_tool()
# async def rag_searchtool(context: RunContext, query: str, top_k: int = 5) -> str:
#     """
#     Search in OpenSearch for relevant chunks, then pass them to OpenAI LLM
#     to get a concise answer.
#     """
#     try:
#         # OpenSearch client
#         client = OpenSearch(
#             hosts=[{"host": os.getenv("OPENSEARCH_HOST"),
#                     "port": int(os.getenv("OPENSEARCH_PORT", 9200))}],
#             http_auth=(os.getenv("OPENSEARCH_USERNAME"), os.getenv("OPENSEARCH_PASSWORD")),
#             use_ssl=os.getenv("OPENSEARCH_USE_SSL", "true").lower() == "true",
#             verify_certs=os.getenv("OPENSEARCH_VERIFY_CERTS", "true").lower() == "true"
#         )

#         # Tokenizer + embedding model
#         tokenizer = BertTokenizer.from_pretrained("bert-base-uncased")
#         model = AutoModel.from_pretrained("sentence-transformers/all-MiniLM-L6-v2")

#         # Encode query
#         inputs = tokenizer(query, return_tensors="pt", truncation=True, max_length=128)
#         with torch.no_grad():
#             outputs = model(**inputs)
#             query_vector = outputs.last_hidden_state.mean(dim=1).squeeze().tolist()

#         # OpenSearch ANN query
#         knn_query = {
#             "size": top_k,
#             "query": {
#                 "knn": {
#                     "embedding": {
#                         "vector": query_vector,
#                         "k": top_k
#                     }
#                 }
#             }
#         }

#         response = client.search(index="rag_index", body=knn_query)
#         hits = response["hits"]["hits"]

#         if not hits:
#             return "No relevant information found in the knowledge base."

#         # Collect retrieved docs
#         retrieved_chunks = [hit["_source"]["text"] for hit in hits]

#         # 🔹 Build prompt
#         context_text = "\n\n".join(retrieved_chunks)
#         prompt = f"""
#         You are a helpful assistant. Based on the following retrieved context and the user query,
#         provide a concise and clear answer.

#         Query: {query}

#         Context:
#         {context_text}

#         Answer:
#         """

#         # OpenAI client
#         client_openai = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

#         response_llm = client_openai.chat.completions.create(
#             model="gpt-4o-mini",   # fast + cost effective
#             messages=[
#                 {"role": "system", "content": "You are an expert assistant for document Q&A."},
#                 {"role": "user", "content": prompt}
#             ],
#             temperature=0.2,
#             max_tokens=300
#         )

#         concise_answer = response_llm.choices[0].message.content.strip()
#         return concise_answer

#     except Exception as e:
#         logging.error(f"RAG search failed: {e}")
#         return f"RAG search failed: {str(e)}"
