from langchain_astradb import AstraDBVectorStore
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_openai import ChatOpenAI
from langchain.chains.retrieval_qa.base import RetrievalQA
from dotenv import load_dotenv
import os

load_dotenv()

from datasets import load_dataset

# Use HuggingFace embeddings (free, no API key needed)
myEmbedding = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

myCassandraVStore = AstraDBVectorStore(
    embedding=myEmbedding,
    api_endpoint=os.getenv("ASTRA_DB_API_ENDPOINT"),
    token=os.getenv("ASTRA_DB_APPLICATION_TOKEN"),
    namespace=os.getenv("ASTRA_DB_KEYSPACE"),
    collection_name="vector_data_embedding_trial",
)

print("loading data from hugging face")
myDataset = load_dataset("Biddls/Onion_News", split="train")
headlines = myDataset["text"][:50]

print("\n generate embedding and storing to astraDB")
myCassandraVStore.add_texts(headlines)

print("inserted %i" % len(headlines))

# Setup OpenRouter LLM
llm = ChatOpenAI(
    model="meta-llama/llama-3.1-8b-instruct:free",  # Free model on OpenRouter
    openai_api_key=os.getenv("OPENROUTER_API_KEY"),
    openai_api_base="https://openrouter.ai/api/v1",
)

# Create a retrieval QA chain
qa_chain = RetrievalQA.from_chain_type(
    llm=llm,
    chain_type="stuff",
    retriever=myCassandraVStore.as_retriever(search_kwargs={"k": 4}),
)

first_question = True
while True:
    if first_question:
        query_text = input("Enter your question (or type 'exit' to quit): ")
        first_question = False
    else:
        query_text = input("Enter your next question (or type 'exit' to quit): ")
    if query_text.lower() == "exit":
        break
    print("Question: \"%s\"" % query_text)
    
    response = qa_chain.invoke(query_text)
    print("Answer: \"%s\"" % response["result"])

    print("\nDocs by relevance:")
    for doc, score in myCassandraVStore.similarity_search_with_score(query_text, k=4):
        print("%0.4f %s" % (score, doc.page_content[:60]))