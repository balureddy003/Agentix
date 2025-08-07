from llama_index.core import VectorStoreIndex, SimpleDirectoryReader, StorageContext, load_index_from_storage
from llama_index.core.memory import ChatMemoryBuffer
from llama_index.core.indices.vector_store.retrievers import VectorIndexRetriever
from llama_index.core.vector_stores import SimpleVectorStore
import os
from pathlib import Path

MEMORY_DIR = "memory_store"

class LlamaMemoryManager:
    def __init__(self, session_id: str):
        self.session_id = session_id
        self.storage_path = Path(MEMORY_DIR) / session_id
        self.vector_index = None
        self.retriever = None

    def get_or_create_index(self):
        if self.storage_path.exists():
            storage_context = StorageContext.from_defaults(persist_dir=str(self.storage_path))
            self.vector_index = load_index_from_storage(storage_context)
        else:
            vector_store = SimpleVectorStore()
            self.vector_index = VectorStoreIndex.from_documents([],
                storage_context=StorageContext.from_defaults(vector_store=vector_store),
            )
            self.vector_index.storage_context.persist(persist_dir=str(self.storage_path))
        self.retriever = VectorIndexRetriever(index=self.vector_index, similarity_top_k=3)
        return self.vector_index

    def add_memory(self, text: str):
        self.get_or_create_index()
        self.vector_index.insert(text)
        self.vector_index.storage_context.persist(persist_dir=str(self.storage_path))

    def get_relevant_memory(self, query: str):
        self.get_or_create_index()
        if self.retriever:
            nodes = self.retriever.retrieve(query)
            return "\n".join([str(n.node.get_content()) for n in nodes])
        return ""