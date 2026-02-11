"""
Debate Orchestrator - manages multi-agent debates
Simplified version inspired by legal-ai project
"""
from typing import List, Dict, Any, Optional
from .llm_service import LLMService
import json
import re


class DebateOrchestrator:
    """Orchestrates multi-agent debates to reach consensus"""
    
    def __init__(self, llm_service: LLMService):
        self.llm = llm_service
        self.debate_history = []
    
    def run_debate(
        self, 
        question: str, 
        agents: List[Dict[str, str]], 
        max_rounds: int = 2
    ) -> Dict[str, Any]:
        """
        Run a debate between multiple agents
        
        Args:
            question: The question to debate
            agents: List of agent configs [{"name": "Agent1", "model": "claude-3-5-sonnet-20241022"}, ...]
            max_rounds: Maximum debate rounds
            
        Returns:
            Dict with debate results including history and consensus
        """
        self.debate_history = []
        
        # Round 1: Initial responses
        initial_responses = self._get_initial_responses(question, agents)
        
        # Store initial round
        self.debate_history.append({
            "round": 1,
            "type": "initial_responses",
            "responses": initial_responses
        })
        
        # Debate rounds
        for round_num in range(2, max_rounds + 2):
            # Each agent reviews others' responses and provides critique
            critiques = self._get_critiques(question, agents, initial_responses, round_num)
            
            self.debate_history.append({
                "round": round_num,
                "type": "critiques",
                "critiques": critiques
            })
            
            # Check if consensus is reached
            consensus_check = self._check_consensus(question, agents, self.debate_history)
            
            if consensus_check["has_consensus"]:
                break
        
        # Final consensus
        final_answer = self._generate_consensus(question, agents, self.debate_history)
        
        return {
            "question": question,
            "debate_history": self.debate_history,
            "final_answer": final_answer,
            "total_rounds": len(self.debate_history)
        }
    
    def _get_initial_responses(self, question: str, agents: List[Dict[str, str]]) -> List[Dict[str, str]]:
        """Get initial responses from all agents"""
        responses = []
        
        for i, agent in enumerate(agents):
            # For 2 debaters, assign pro/con perspectives if names suggest it
            if len(agents) == 2:
                if 'pro' in agent['name'].lower():
                    system_prompt = f"""You are {agent['name']}, participating in a debate.
Your role is to present arguments IN FAVOR of or SUPPORTING the position in the question.
Provide thoughtful, well-reasoned arguments for the affirmative position.
Be open to valid counterpoints but defend your position strongly."""
                elif 'con' in agent['name'].lower():
                    system_prompt = f"""You are {agent['name']}, participating in a debate.
Your role is to present arguments AGAINST or OPPOSING the position in the question.
Provide thoughtful, well-reasoned arguments for the negative position.
Be open to valid counterpoints but defend your position strongly."""
                else:
                    # Generic for custom names
                    perspective = "one perspective" if i == 0 else "an alternative perspective"
                    system_prompt = f"""You are {agent['name']}, a helpful AI assistant participating in a debate.
Your goal is to provide {perspective} on the question.
Be thoughtful and well-reasoned, and be open to revising your view based on the other debater's input."""
            else:
                # For 3+ debaters (flexible design)
                system_prompt = f"""You are {agent['name']}, a helpful AI assistant participating in a collaborative debate.
Your goal is to provide a thoughtful, well-reasoned answer to the user's question.
Consider multiple perspectives and be open to revising your view based on other agents' input."""
            
            response = self.llm.call_model(
                model=agent['model'],
                prompt=question,
                system_prompt=system_prompt,
                temperature=0.7
            )
            
            responses.append({
                "agent": agent['name'],
                "model": agent['model'],
                "response": response
            })
        
        return responses
    
    def _get_critiques(
        self, 
        question: str, 
        agents: List[Dict[str, str]], 
        initial_responses: List[Dict[str, str]],
        round_num: int
    ) -> List[Dict[str, str]]:
        """Each agent critiques other responses and refines their answer"""
        critiques = []
        
        for i, agent in enumerate(agents):
            # Gather other agents' responses
            other_responses = [r for j, r in enumerate(initial_responses) if j != i]
            other_responses_text = "\n\n".join([
                f"**{r['agent']}** ({r['model']}):\n{r['response']}" 
                for r in other_responses
            ])
            
            # For 2 debaters, use debate-style language
            if len(agents) == 2:
                other_label = "opponent's" if len(other_responses) == 1 else "other debaters'"
                critique_prompt = f"""Original Question: {question}

Your previous argument:
{initial_responses[i]['response']}

{other_label.capitalize()} argument:
{other_responses_text}

Please review the opposing argument and:
1. Acknowledge any valid points made by your opponent
2. Identify weaknesses, gaps, or flaws in their reasoning
3. Provide your refined argument, addressing their points while strengthening your position

Format your response as:
ACKNOWLEDGMENTS: [Valid points from opponent]
COUNTERARGUMENTS: [Weaknesses in opponent's position]
REFINED_ARGUMENT: [Your strengthened position]"""
            else:
                critique_prompt = f"""Original Question: {question}

Your previous answer:
{initial_responses[i]['response']}

Other agents' answers:
{other_responses_text}

Please review the other agents' answers and:
1. Identify any strong points they made that you may have missed
2. Point out any weaknesses or gaps in their reasoning
3. Provide your refined answer, incorporating the best ideas from all responses

Format your response as:
STRENGTHS: [What others got right]
WEAKNESSES: [What others missed or got wrong]
REFINED_ANSWER: [Your improved answer]"""
            
            system_prompt = f"""You are {agent['name']}, engaging in round {round_num} of a collaborative debate.
Be constructive but critical. Steel-man other arguments (present their best case) before critiquing.
Focus on truth-seeking and finding the best answer."""
            
            response = self.llm.call_model(
                model=agent['model'],
                prompt=critique_prompt,
                system_prompt=system_prompt,
                temperature=0.6
            )
            
            critiques.append({
                "agent": agent['name'],
                "model": agent['model'],
                "critique": response
            })
        
        return critiques
    
    def _check_consensus(
        self, 
        question: str, 
        agents: List[Dict[str, str]], 
        history: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Check if agents have reached consensus"""
        # Use first agent to analyze consensus
        history_text = self._format_history(history)
        
        consensus_prompt = f"""Question: {question}

Debate History:
{history_text}

Have the agents reached substantial agreement (75%+ consensus) on the answer?
Answer with JSON format:
{{"has_consensus": true/false, "reasoning": "brief explanation"}}"""
        
        response = self.llm.call_model(
            model=agents[0]['model'],
            prompt=consensus_prompt,
            system_prompt="You are an impartial judge evaluating whether consensus has been reached.",
            temperature=0.3
        )
        
        try:
            # Extract JSON from response
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
            else:
                return {"has_consensus": False, "reasoning": "Could not parse consensus check"}
        except:
            return {"has_consensus": False, "reasoning": "Error checking consensus"}
    
    def _generate_consensus(
        self, 
        question: str, 
        agents: List[Dict[str, str]], 
        history: List[Dict[str, Any]]
    ) -> str:
        """Generate final consensus answer from debate history"""
        history_text = self._format_history(history)
        
        consensus_prompt = f"""Question: {question}

Complete Debate History:
{history_text}

Based on the entire debate, synthesize the best answer that incorporates:
- The strongest arguments from all agents
- Resolution of any disagreements
- A balanced, well-reasoned conclusion

Provide a clear, concise final answer."""
        
        final_answer = self.llm.call_model(
            model=agents[0]['model'],  # Use first agent's model for consensus
            prompt=consensus_prompt,
            system_prompt="You are synthesizing the best insights from a multi-agent debate into a final answer.",
            temperature=0.5
        )
        
        return final_answer
    
    def _format_history(self, history: List[Dict[str, Any]]) -> str:
        """Format debate history as readable text"""
        formatted = []
        
        for entry in history:
            if entry['type'] == 'initial_responses':
                formatted.append(f"=== Round {entry['round']}: Initial Responses ===")
                for resp in entry['responses']:
                    formatted.append(f"\n**{resp['agent']}**:\n{resp['response']}\n")
            
            elif entry['type'] == 'critiques':
                formatted.append(f"\n=== Round {entry['round']}: Critiques & Refinements ===")
                for crit in entry['critiques']:
                    formatted.append(f"\n**{crit['agent']}**:\n{crit['critique']}\n")
        
        return "\n".join(formatted)
