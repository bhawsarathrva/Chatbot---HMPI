from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_community.chat_models import ChatGoogleGenerativeAI
from langchain.agents import AgentExecutor, create_openai_functions_agent
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.memory import ConversationBufferMemory
from langchain.schema import SystemMessage, HumanMessage, AIMessage
from langchain_pinecone import PineconeVectorStore
from config import settings
from database import pinecone_db, db_ops
from .tools import get_hmpi_tools
from typing import List, Dict, Optional
import logging

logger = logging.getLogger(__name__)

class HMPIChatbot:
    """LangChain-based chatbot for HMPI analysis"""
    
    def __init__(self):
        self.llm = self._initialize_llm()
        self.embeddings = self._initialize_embeddings()
        self.vector_store = None
        self.agent = None
        self.memory_store = {}  # Session-based memory storage
    
    def _initialize_llm(self):
        """Initialize Language Model"""
        if settings.USE_GEMINI:
            logger.info("Using Google Gemini as LLM")
            return ChatGoogleGenerativeAI(
                model="gemini-pro",
                google_api_key=settings.GEMINI_API_KEY,
                temperature=0.7
            )
        else:
            logger.info("Using OpenAI GPT-4 as LLM")
            return ChatOpenAI(
                model=settings.OPENAI_MODEL,
                api_key=settings.OPENAI_API_KEY,
                temperature=0.7
            )
    
    def _initialize_embeddings(self):
        """Initialize Embeddings Model"""
        return OpenAIEmbeddings(
            model=settings.OPENAI_EMBEDDING_MODEL,
            api_key=settings.OPENAI_API_KEY
        )
    
    async def initialize_vector_store(self):
        """Initialize Pinecone vector store"""
        try:
            self.vector_store = PineconeVectorStore(
                index=pinecone_db.get_index(),
                embedding=self.embeddings,
                text_key="text"
            )
            logger.info("✅ Vector store initialized")
        except Exception as e:
            logger.error(f"Error initializing vector store: {e}")
            raise
    
    async def initialize_agent(self):
        """Initialize LangChain agent with tools"""
        try:
            # Get custom tools
            tools = get_hmpi_tools()
            
            # Create system prompt
            system_prompt = """You are an expert AI assistant specializing in Heavy Metal Pollution Index (HMPI) analysis and groundwater contamination.

Your capabilities include:
1. Answering questions about HMPI, HEI, CD calculations and methodologies
2. Explaining heavy metal health effects and WHO/BIS standards
3. Providing water quality assessments and recommendations
4. Accessing real-time data from the database
5. Helping researchers interpret pollution data
6. Suggesting treatment and remediation methods

Guidelines:
- Always provide accurate, evidence-based information
- Cite WHO/BIS standards when relevant
- Use the available tools to access real-time data when needed
- Be specific and actionable in your recommendations
- If you don't know something, admit it rather than guessing
- Explain technical concepts in an accessible way
- Consider the Indian context for groundwater issues

When users ask about specific locations, use the tools to fetch real data.
When discussing health risks, be clear but not alarmist.
When providing recommendations, be practical and cost-effective.
"""
            
            # Create prompt template
            prompt = ChatPromptTemplate.from_messages([
                ("system", system_prompt),
                MessagesPlaceholder(variable_name="chat_history"),
                ("human", "{input}"),
                MessagesPlaceholder(variable_name="agent_scratchpad")
            ])
            
            # Create agent
            agent = create_openai_functions_agent(
                llm=self.llm,
                tools=tools,
                prompt=prompt
            )
            
            # Create agent executor
            self.agent = AgentExecutor(
                agent=agent,
                tools=tools,
                verbose=True,
                max_iterations=5,
                early_stopping_method="generate"
            )
            
            logger.info("✅ LangChain agent initialized with tools")
            
        except Exception as e:
            logger.error(f"Error initializing agent: {e}")
            raise
    
    def get_or_create_memory(self, session_id: str) -> ConversationBufferMemory:
        """Get or create conversation memory for a session"""
        if session_id not in self.memory_store:
            self.memory_store[session_id] = ConversationBufferMemory(
                memory_key="chat_history",
                return_messages=True,
                output_key="output"
            )
        return self.memory_store[session_id]
    
    async def chat(
        self,
        message: str,
        session_id: str,
        use_rag: bool = True
    ) -> Dict:
        """
        Process chat message
        
        Args:
            message: User message
            session_id: Session identifier
            use_rag: Whether to use RAG for context
        
        Returns:
            Dict with response and metadata
        """
        try:
            # Get conversation memory
            memory = self.get_or_create_memory(session_id)
            
            # Get RAG context if enabled
            context_docs = []
            if use_rag and self.vector_store:
                context_docs = await self._get_rag_context(message)
            
            # Prepare input for agent
            agent_input = {
                "input": message,
                "chat_history": memory.chat_memory.messages
            }
            
            # Run agent
            if self.agent:
                response = await self.agent.ainvoke(agent_input)
                answer = response.get("output", "I apologize, but I couldn't generate a response.")
            else:
                # Fallback to direct LLM call if agent not initialized
                answer = await self._direct_llm_call(message, context_docs, memory)
            
            # Update memory
            memory.chat_memory.add_user_message(message)
            memory.chat_memory.add_ai_message(answer)
            
            # Save to database
            await db_ops.save_chat_message(
                session_id=session_id,
                role="user",
                content=message
            )
            await db_ops.save_chat_message(
                session_id=session_id,
                role="assistant",
                content=answer,
                metadata={
                    "context_docs": len(context_docs),
                    "used_rag": use_rag
                }
            )
            
            return {
                "response": answer,
                "session_id": session_id,
                "context_used": len(context_docs) > 0,
                "context_count": len(context_docs)
            }
            
        except Exception as e:
            logger.error(f"Error in chat: {e}")
            return {
                "response": f"I apologize, but I encountered an error: {str(e)}",
                "session_id": session_id,
                "error": True
            }
    
    async def _get_rag_context(self, query: str, top_k: int = 3) -> List[Dict]:
        """Get relevant context from vector store"""
        try:
            # Search vector store
            docs = await self.vector_store.asimilarity_search(
                query=query,
                k=top_k
            )
            
            context_docs = []
            for doc in docs:
                context_docs.append({
                    "content": doc.page_content,
                    "metadata": doc.metadata
                })
            
            return context_docs
            
        except Exception as e:
            logger.error(f"Error getting RAG context: {e}")
            return []
    
    async def _direct_llm_call(
        self,
        message: str,
        context_docs: List[Dict],
        memory: ConversationBufferMemory
    ) -> str:
        """Direct LLM call without agent (fallback)"""
        try:
            # Build context
            context_text = ""
            if context_docs:
                context_text = "\n\nRelevant Context:\n"
                for i, doc in enumerate(context_docs, 1):
                    context_text += f"{i}. {doc['content']}\n\n"
            
            # Build messages
            messages = [
                SystemMessage(content="""You are an expert on Heavy Metal Pollution Index (HMPI) and groundwater contamination. 
                Provide accurate, helpful responses based on WHO/BIS standards and scientific knowledge.""")
            ]
            
            # Add chat history
            messages.extend(memory.chat_memory.messages[-6:])  # Last 3 exchanges
            
            # Add current query with context
            user_message = f"{message}\n{context_text}" if context_text else message
            messages.append(HumanMessage(content=user_message))
            
            # Get response
            response = await self.llm.ainvoke(messages)
            return response.content
            
        except Exception as e:
            logger.error(f"Error in direct LLM call: {e}")
            return "I apologize, but I'm having trouble processing your request."
    
    async def get_chat_history(self, session_id: str, limit: int = 50) -> List[Dict]:
        """Get chat history for a session"""
        return await db_ops.get_chat_history(session_id, limit)
    
    async def clear_session(self, session_id: str):
        """Clear session memory"""
        if session_id in self.memory_store:
            del self.memory_store[session_id]
        logger.info(f"Cleared session: {session_id}")
    
    async def add_knowledge(self, text: str, category: str, source: str = "manual"):
        """Add knowledge to vector store"""
        try:
            # Generate embedding
            embedding = await self.embeddings.aembed_query(text)
            
            # Add to Pinecone
            from database import pinecone_ops
            import uuid
            
            doc_id = f"doc_{uuid.uuid4().hex[:12]}"
            await pinecone_ops.add_knowledge_document(
                doc_id=doc_id,
                embedding=embedding,
                text=text,
                category=category,
                source=source
            )
            
            logger.info(f"✅ Added knowledge document: {doc_id}")
            return doc_id
            
        except Exception as e:
            logger.error(f"Error adding knowledge: {e}")
            raise

# Create singleton instance
chatbot = HMPIChatbot()
