from llama_index.core import VectorStoreIndex, SimpleDirectoryReader, StorageContext
from llama_index.core.vector_stores import ChromaVectorStore
from llama_index.core.storage.index_store import SimpleIndexStore
from chromadb import HttpClient
import os

# For local persistence of RAG memory per session/tenant
class RAGContextStore:
    def __init__(self, tenant_id: str, session_id: str = None):
        self.tenant_id = tenant_id
        self.session_id = session_id or "global"
        self.namespace = f"agentix_rag_{tenant_id}_{self.session_id}"

        self.client = HttpClient(host="localhost", port=8000)  # Or your chroma service config
        self.vector_store = ChromaVectorStore(
            chroma_collection_name=self.namespace,
            client=self.client
        )
        self.storage_context = StorageContext.from_defaults(
            vector_store=self.vector_store,
            index_store=SimpleIndexStore()
        )
        self.index = None

    def build_index_from_documents(self, docs_path: str):
        documents = SimpleDirectoryReader(docs_path).load_data()
        self.index = VectorStoreIndex.from_documents(documents, storage_context=self.storage_context)

    def query(self, query_str: str) -> str:
        if not self.index:
            self.index = VectorStoreIndex.from_vector_store(self.vector_store, storage_context=self.storage_context)
        query_engine = self.index.as_query_engine()
        return query_engine.query(query_str).response

    def insert_text_chunk(self, text: str, metadata: dict = {}):
        from llama_index.core.schema import TextNode
        node = TextNode(text=text, metadata=metadata)
        self.index.insert_nodes([node])

    def reset_memory(self):
        self.client.get_collection(self.namespace).delete(where={})