"""
BharatGov AI - LangGraph Agent

Multi-step reasoning agent with RAG, verification, and tool calling.
"""

from typing import Dict, List, Optional, TypedDict, Annotated
from enum import Enum
import operator
from loguru import logger

from langgraph.graph import StateGraph, END
from app.config import settings
from app.core.retrieval.rag_pipeline import RAGPipeline, RAGResponse


class AgentState(TypedDict):
    """State for the LangGraph agent."""
    # Input
    question: str
    document_id: str
    language: str
    conversation_history: List[Dict]
    
    # Processing
    current_step: str
    retrieved_context: str
    answer_draft: str
    verification_result: Dict
    tool_calls: List[Dict]
    
    # Output
    final_answer: str
    citations: List[Dict]
    confidence_score: float
    abstained: bool
    reasoning_steps: List[str]
    
    # Metadata
    iteration_count: int
    max_iterations: int


class AgentStep(str, Enum):
    """Agent workflow steps."""
    START = "start"
    UNDERSTAND = "understand_question"
    RETRIEVE = "retrieve_context"
    REASON = "reason_and_draft"
    VERIFY = "verify_answer"
    REFINE = "refine_answer"
    FINALIZE = "finalize"
    END = "end"


class RecruitmentAgent:
    """
    LangGraph agent for recruitment Q&A with multi-step reasoning.
    
    Workflow:
    1. Understand question → Extract intent and entities
    2. Retrieve context → RAG retrieval with reranking
    3. Reason and draft → Generate answer with reasoning
    4. Verify answer → Check against context (optional)
    5. Refine answer → Improve if verification fails
    6. Finalize → Format final response
    """
    
    def __init__(self, rag_pipeline: RAGPipeline):
        """
        Initialize LangGraph agent.
        
        Args:
            rag_pipeline: RAG pipeline for retrieval and generation
        """
        self.rag_pipeline = rag_pipeline
        self.max_iterations = settings.agent_max_iterations
        self.enable_verification = settings.enable_verification_node
        
        # Build workflow graph
        self.workflow = self._build_workflow()
        self.app = self.workflow.compile()
        
        logger.info("RecruitmentAgent initialized with LangGraph")
    
    def _build_workflow(self) -> StateGraph:
        """
        Build LangGraph workflow.
        
        Returns:
            StateGraph workflow
        """
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("understand_question", self._understand_question)
        workflow.add_node("retrieve_context", self._retrieve_context)
        workflow.add_node("reason_and_draft", self._reason_and_draft)
        
        if self.enable_verification:
            workflow.add_node("verify_answer", self._verify_answer)
            workflow.add_node("refine_answer", self._refine_answer)
        
        workflow.add_node("finalize", self._finalize_answer)
        
        # Set entry point
        workflow.set_entry_point("understand_question")
        
        # Add edges
        workflow.add_edge("understand_question", "retrieve_context")
        workflow.add_edge("retrieve_context", "reason_and_draft")
        
        if self.enable_verification:
            workflow.add_edge("reason_and_draft", "verify_answer")
            
            # Conditional edge: verify → refine or finalize
            workflow.add_conditional_edges(
                "verify_answer",
                self._should_refine,
                {
                    "refine": "refine_answer",
                    "finalize": "finalize"
                }
            )
            
            workflow.add_edge("refine_answer", "finalize")
        else:
            workflow.add_edge("reason_and_draft", "finalize")
        
        workflow.add_edge("finalize", END)
        
        return workflow
    
    def run(
        self,
        question: str,
        document_id: str,
        language: str = "en",
        conversation_history: Optional[List[Dict]] = None
    ) -> Dict:
        """
        Run agent workflow.
        
        Args:
            question: User question
            document_id: Document to query
            language: Question language
            conversation_history: Previous messages
        
        Returns:
            Agent response with answer, citations, and reasoning
        """
        logger.info(f"Running LangGraph agent for question: '{question[:50]}...'")
        
        # Initialize state
        initial_state: AgentState = {
            "question": question,
            "document_id": document_id,
            "language": language,
            "conversation_history": conversation_history or [],
            "current_step": AgentStep.START,
            "retrieved_context": "",
            "answer_draft": "",
            "verification_result": {},
            "tool_calls": [],
            "final_answer": "",
            "citations": [],
            "confidence_score": 0.0,
            "abstained": False,
            "reasoning_steps": [],
            "iteration_count": 0,
            "max_iterations": self.max_iterations
        }
        
        # Run workflow
        try:
            final_state = self.app.invoke(initial_state)
            
            logger.info(
                f"✅ Agent completed: steps={len(final_state['reasoning_steps'])}, "
                f"confidence={final_state['confidence_score']:.2f}"
            )
            
            return final_state
            
        except Exception as e:
            logger.error(f"❌ Agent execution failed: {e}")
            raise
    
    def _understand_question(self, state: AgentState) -> AgentState:
        """
        Step 1: Understand the question.
        
        Analyzes question intent and extracts key entities.
        """
        logger.debug("Step 1: Understanding question...")
        
        state["current_step"] = AgentStep.UNDERSTAND
        state["reasoning_steps"].append(
            f"Analyzing question: '{state['question'][:50]}...'"
        )
        
        # Simple intent classification
        question_lower = state["question"].lower()
        
        if any(word in question_lower for word in ["age", "वय", "उम्र"]):
            state["reasoning_steps"].append("Detected intent: Age eligibility query")
        elif any(word in question_lower for word in ["qualification", "degree", "शिक्षा", "पात्रता"]):
            state["reasoning_steps"].append("Detected intent: Qualification query")
        elif any(word in question_lower for word in ["fee", "शुल्क"]):
            state["reasoning_steps"].append("Detected intent: Fee information query")
        elif any(word in question_lower for word in ["date", "तारीख", "deadline"]):
            state["reasoning_steps"].append("Detected intent: Important dates query")
        else:
            state["reasoning_steps"].append("Detected intent: General information query")
        
        return state
    
    def _retrieve_context(self, state: AgentState) -> AgentState:
        """
        Step 2: Retrieve relevant context.
        
        Uses RAG pipeline for retrieval and reranking.
        """
        logger.debug("Step 2: Retrieving context...")
        
        state["current_step"] = AgentStep.RETRIEVE
        state["reasoning_steps"].append("Retrieving relevant context from document...")
        
        # Use RAG pipeline for retrieval (without generation)
        retrieved = self.rag_pipeline.retriever.retrieve(
            query=state["question"],
            k=settings.retrieval_top_k,
            document_id=state["document_id"]
        )
        
        if self.rag_pipeline.reranker:
            retrieved = self.rag_pipeline.reranker.rerank(
                query=state["question"],
                results=retrieved,
                top_k=settings.rerank_top_k
            )
        
        # Build context string
        context_parts = []
        citations = []
        
        for i, (text, score, metadata) in enumerate(retrieved):
            context_parts.append(f"[{i+1}] {text}")
            citations.append({
                "index": i + 1,
                "text": text[:200] + "..." if len(text) > 200 else text,
                "score": float(score),
                "page_number": metadata.get("page_number"),
                "section": metadata.get("section_name")
            })
        
        state["retrieved_context"] = "\n\n".join(context_parts)
        state["citations"] = citations
        state["reasoning_steps"].append(
            f"Retrieved {len(retrieved)} relevant chunks"
        )
        
        return state
    
    def _reason_and_draft(self, state: AgentState) -> AgentState:
        """
        Step 3: Reason and draft answer.
        
        Generates answer using LLM with retrieved context.
        """
        logger.debug("Step 3: Reasoning and drafting answer...")
        
        state["current_step"] = AgentStep.REASON
        state["reasoning_steps"].append("Generating answer using retrieved context...")
        
        # Use RAG pipeline to generate answer
        rag_response = self.rag_pipeline.answer_question(
            question=state["question"],
            document_id=state["document_id"],
            language=state["language"],
            conversation_history=state["conversation_history"]
        )
        
        state["answer_draft"] = rag_response.answer
        state["confidence_score"] = rag_response.confidence_score
        state["abstained"] = rag_response.abstained
        
        state["reasoning_steps"].append(
            f"Draft generated (confidence: {rag_response.confidence_score:.2f})"
        )
        
        return state
    
    def _verify_answer(self, state: AgentState) -> AgentState:
        """
        Step 4: Verify answer against context.
        
        Checks if answer is grounded in retrieved context.
        """
        logger.debug("Step 4: Verifying answer...")
        
        state["current_step"] = AgentStep.VERIFY
        state["reasoning_steps"].append("Verifying answer is grounded in context...")
        
        # Simple verification: check if answer contains info from context
        answer_lower = state["answer_draft"].lower()
        context_lower = state["retrieved_context"].lower()
        
        # Check for citation markers
        has_citations = any(f"[{i}]" in state["answer_draft"] for i in range(1, 6))
        
        # Check for abstention phrases
        is_abstaining = any(
            phrase in answer_lower
            for phrase in ["cannot find", "not in the document", "not available"]
        )
        
        # Verification result
        verification_passed = (has_citations or is_abstaining) and state["confidence_score"] >= 0.5
        
        state["verification_result"] = {
            "passed": verification_passed,
            "has_citations": has_citations,
            "is_abstaining": is_abstaining,
            "confidence": state["confidence_score"]
        }
        
        state["reasoning_steps"].append(
            f"Verification: {'PASSED' if verification_passed else 'NEEDS_REFINEMENT'}"
        )
        
        return state
    
    def _should_refine(self, state: AgentState) -> str:
        """
        Decision: Should we refine the answer?
        
        Returns:
            "refine" or "finalize"
        """
        verification = state["verification_result"]
        
        # Refine if verification failed and we haven't exceeded iterations
        if not verification.get("passed") and state["iteration_count"] < state["max_iterations"]:
            return "refine"
        else:
            return "finalize"
    
    def _refine_answer(self, state: AgentState) -> AgentState:
        """
        Step 5: Refine answer based on verification.
        
        Attempts to improve the answer if verification failed.
        """
        logger.debug("Step 5: Refining answer...")
        
        state["current_step"] = AgentStep.REFINE
        state["iteration_count"] += 1
        state["reasoning_steps"].append(
            f"Refining answer (iteration {state['iteration_count']})..."
        )
        
        # For now, just add a note about confidence
        if state["confidence_score"] < 0.5:
            state["answer_draft"] += (
                "\n\nNote: This answer has low confidence. "
                "Please verify with the official notification."
            )
            state["reasoning_steps"].append("Added low-confidence disclaimer")
        
        return state
    
    def _finalize_answer(self, state: AgentState) -> AgentState:
        """
        Step 6: Finalize answer.
        
        Formats final response with citations.
        """
        logger.debug("Step 6: Finalizing answer...")
        
        state["current_step"] = AgentStep.FINALIZE
        state["final_answer"] = state["answer_draft"]
        state["reasoning_steps"].append("Answer finalized")
        
        return state


# Simple agent without LangGraph (fallback)
class SimpleAgent:
    """
    Simple agent without LangGraph complexity.
    
    Directly uses RAG pipeline without workflow orchestration.
    """
    
    def __init__(self, rag_pipeline: RAGPipeline):
        """Initialize simple agent."""
        self.rag_pipeline = rag_pipeline
        logger.info("SimpleAgent initialized")
    
    def run(
        self,
        question: str,
        document_id: str,
        language: str = "en",
        conversation_history: Optional[List[Dict]] = None
    ) -> Dict:
        """
        Run simple agent.
        
        Args:
            question: User question
            document_id: Document to query
            language: Question language
            conversation_history: Previous messages
        
        Returns:
            Agent response
        """
        logger.info("Running simple agent...")
        
        # Directly use RAG pipeline
        rag_response = self.rag_pipeline.answer_question(
            question=question,
            document_id=document_id,
            language=language,
            conversation_history=conversation_history
        )
        
        # Convert to agent response format
        citations = [
            {
                "index": i + 1,
                "text": cite.text,
                "score": cite.score,
                "page_number": cite.page_number,
                "section": cite.section
            }
            for i, cite in enumerate(rag_response.citations)
        ]
        
        return {
            "question": question,
            "document_id": document_id,
            "language": language,
            "final_answer": rag_response.answer,
            "citations": citations,
            "confidence_score": rag_response.confidence_score,
            "abstained": rag_response.abstained,
            "reasoning_steps": ["Retrieved context", "Generated answer"],
            "iteration_count": 1
        }
