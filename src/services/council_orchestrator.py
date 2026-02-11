"""
Council Orchestrator - manages council AI with judge
Multiple agents provide answers, then a judge picks the best one
"""
from typing import List, Dict, Any
from .llm_service import LLMService


class CouncilOrchestrator:
    """Orchestrates council AI with multiple agents and a judge"""
    
    def __init__(self, llm_service: LLMService):
        self.llm = llm_service
    
    def run_council(
        self, 
        question: str, 
        agents: List[Dict[str, str]], 
        judge_model: str
    ) -> Dict[str, Any]:
        """
        Run a council where multiple agents answer, then a judge picks best
        
        Args:
            question: The question to answer
            agents: List of agent configs [{"model": "claude-3-5-sonnet-20241022"}, ...]
            judge_model: Model to use as judge
            
        Returns:
            Dict with all responses and judge's decision
        """
        # Get responses from all council members
        responses = []
        for i, agent in enumerate(agents):
            response = self.llm.call_model(
                model=agent['model'],
                prompt=question,
                system_prompt="You are a helpful AI assistant. Provide a clear, well-reasoned answer.",
                temperature=0.7
            )
            
            responses.append({
                "agent_id": i + 1,
                "model": agent['model'],
                "response": response
            })
        
        # Judge evaluates all responses
        judge_result = self._judge_responses(question, responses, judge_model)
        
        return {
            "question": question,
            "responses": responses,
            "judge": judge_result
        }
    
    def _judge_responses(
        self, 
        question: str, 
        responses: List[Dict[str, str]], 
        judge_model: str
    ) -> Dict[str, Any]:
        """Judge picks the best response"""
        # Format all responses for judge
        responses_text = "\n\n".join([
            f"**Agent {r['agent_id']}** ({r['model']}):\n{r['response']}" 
            for r in responses
        ])
        
        judge_prompt = f"""Question: {question}

The following agents have provided answers:

{responses_text}

Please evaluate each response and:
1. Score each response (1-10) on accuracy, completeness, and clarity
2. Select the BEST response
3. Explain your reasoning

Format your response as:
SCORES:
Agent 1: [score]/10 - [brief reason]
Agent 2: [score]/10 - [brief reason]
Agent 3: [score]/10 - [brief reason]
Agent 4: [score]/10 - [brief reason]

BEST ANSWER: Agent [number]
REASONING: [Why this answer is best]"""
        
        judge_response = self.llm.call_model(
            model=judge_model,
            prompt=judge_prompt,
            system_prompt="You are an impartial judge evaluating AI responses. Be critical and fair.",
            temperature=0.3
        )
        
        # Parse judge response to extract winner
        winner = self._extract_winner(judge_response)
        
        return {
            "model": judge_model,
            "evaluation": judge_response,
            "winner_id": winner
        }
    
    def _extract_winner(self, judge_response: str) -> int:
        """Extract winner agent ID from judge response"""
        # Look for "BEST ANSWER: Agent X" pattern
        import re
        match = re.search(r'BEST ANSWER:\s*Agent\s*(\d+)', judge_response, re.IGNORECASE)
        if match:
            return int(match.group(1))
        
        # Fallback: look for any "Agent X" mention after "best"
        match = re.search(r'best.*?agent\s*(\d+)', judge_response, re.IGNORECASE | re.DOTALL)
        if match:
            return int(match.group(1))
        
        return 1  # Default to first agent if can't parse
