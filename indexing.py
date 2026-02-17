# import os
# from dotenv import load_dotenv
# from langchain.chat_models import init_chat_model
# import getpass
# from langchain_chroma import Chroma
# from langchain_google_genai import GoogleGenerativeAIEmbeddings
# import bs4
# from langchain_community.document_loaders import WebBaseLoader
# from langchain_text_splitters import RecursiveCharacterTextSplitter


# def build_vector_store():
#     #LOADING CHAT MODEL
#     # Load variables from .env file
#     load_dotenv()

#     # Get API key from environment
#     os.environ["GOOGLE_API_KEY"] = os.getenv("GOOGLE_API_KEY")

#     # Initialize model
#     model = init_chat_model("google_genai:gemini-2.5-flash-lite")

#     #LOADING EMBEDDINGS MODEL
#     # import getpass
#     # import os

#     if not os.environ.get("GOOGLE_API_KEY"):
#         os.environ["GOOGLE_API_KEY"] = getpass.getpass("Enter API key for Google Gemini: ")

#     # from langchain_google_genai import GoogleGenerativeAIEmbeddings

#     embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")

#     #SETTING UP THE VECTOR STORE:CHROMA
#     # from langchain_chroma import Chroma

#     vector_store = Chroma(
#         collection_name="example_collection", #A collection is like a folder inside the database.
#         embedding_function=embeddings, #Use this embedding model to convert text into vectors
#         persist_directory="./chroma_langchain_db",  # Where to save data locally, remove if not necessary
#     )

#     # 1. INDEXING
#     #1.1 :-We can use DocumentLoaders for this,In this case we’ll use the WebBaseLoader, which uses urllib to load HTML from web URLs and BeautifulSoup to parse it to text.

#     # import bs4
#     # from langchain_community.document_loaders import WebBaseLoader

#     # Only keep post title, headers, and content from the full HTML.
#     bs4_strainer = bs4.SoupStrainer(class_=("post-title", "post-header", "post-content"))
#     loader = WebBaseLoader(
#         web_paths=("https://lilianweng.github.io/posts/2023-06-23-agent/",),
#         bs_kwargs={"parse_only": bs4_strainer},
#     )
#     docs = loader.load()

#     # assert len(docs) == 1

#     # print(f"Total characters: {len(docs[0].page_content)}")
#     # print(docs[0].page_content[:500])

#     #1.2:- CHUNKING
#     # from langchain_text_splitters import RecursiveCharacterTextSplitter

#     text_splitter = RecursiveCharacterTextSplitter(
#         chunk_size=1000,  # chunk size (characters)
#         chunk_overlap=200,  # chunk overlap (characters)
#         add_start_index=True,  # track index in original document
#     )
#     all_splits = text_splitter.split_documents(docs)

#     # print(f"Split blog post into {len(all_splits)} sub-documents.")

#     #1.2:- INDEXING (Now we need to index our 66 text chunks so that we can search over them at runtime.)

#     document_ids = vector_store.add_documents(documents=all_splits)
#     # print(document_ids[:3])
#     print("Indexing completed successfully!")

#     return vector_store,model

# # Allows running main.py directly
# if __name__ == "__main__":
#     build_vector_store()

import os
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
import getpass
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings
import bs4
from langchain_community.document_loaders import WebBaseLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

# CHANGE 1: Added 'url' parameter with a default value so it still works if you run this file directly.
def build_vector_store(url="https://lilianweng.github.io/posts/2023-06-23-agent/"):
    #LOADING CHAT MODEL
    # Load variables from .env file
    load_dotenv()

    # Get API key from environment
    os.environ["GOOGLE_API_KEY"] = os.getenv("GOOGLE_API_KEY")

    # Initialize model
    model = init_chat_model("google_genai:gemini-1.5-flash") # changed to standard flash for better stability

    #LOADING EMBEDDINGS MODEL
    # import getpass
    # import os

    if not os.environ.get("GOOGLE_API_KEY"):
        os.environ["GOOGLE_API_KEY"] = getpass.getpass("Enter API key for Google Gemini: ")

    # from langchain_google_genai import GoogleGenerativeAIEmbeddings

    # CHANGE 2: Fixed the model name. "gemini-embedding-001" does not exist. 
    # "models/embedding-001" is the stable version.
    embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001")

    #SETTING UP THE VECTOR STORE:CHROMA
    # from langchain_chroma import Chroma

    vector_store = Chroma(
        collection_name="example_collection", #A collection is like a folder inside the database.
        embedding_function=embeddings, #Use this embedding model to convert text into vectors
        # persist_directory="./chroma_langchain_db",  # COMMENTED OUT: For a web app, it's safer to run in-memory so you don't get "Locked Database" errors when switching URLs.
    )

    # 1. INDEXING
    #1.1 :-We can use DocumentLoaders for this,In this case we’ll use the WebBaseLoader, which uses urllib to load HTML from web URLs and BeautifulSoup to parse it to text.

    # import bs4
    # from langchain_community.document_loaders import WebBaseLoader

    # Only keep post title, headers, and content from the full HTML.
    bs4_strainer = bs4.SoupStrainer(class_=("post-title", "post-header", "post-content", "content", "main")) # Added generic classes for other websites
    
    loader = WebBaseLoader(
        web_paths=(url,), # CHANGE 3: Used the dynamic 'url' variable here
        bs_kwargs={"parse_only": bs4_strainer},
    )
    docs = loader.load()

    # assert len(docs) == 1

    # print(f"Total characters: {len(docs[0].page_content)}")
    # print(docs[0].page_content[:500])

    #1.2:- CHUNKING
    # from langchain_text_splitters import RecursiveCharacterTextSplitter

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,  # chunk size (characters)
        chunk_overlap=200,  # chunk overlap (characters)
        add_start_index=True,  # track index in original document
    )
    all_splits = text_splitter.split_documents(docs)

    # print(f"Split blog post into {len(all_splits)} sub-documents.")

    #1.2:- INDEXING (Now we need to index our 66 text chunks so that we can search over them at runtime.)
    
    # We reset the collection to avoid mixing data from different URLs if the user switches websites
    vector_store.reset_collection()
    
    document_ids = vector_store.add_documents(documents=all_splits)
    # print(document_ids[:3])
    print("Indexing completed successfully!")

    return vector_store, model

# Allows running main.py directly
if __name__ == "__main__":
    build_vector_store()