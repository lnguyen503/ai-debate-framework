"""
AI Debate Demo - Comparing Single, Council, and Debating AI
"""
from flask import Flask, render_template, request, jsonify
from src.services.llm_service import LLMService, AVAILABLE_MODELS
from src.services.council_orchestrator import CouncilOrchestrator
from src.services.debate_orchestrator import DebateOrchestrator
import os

app = Flask(__name__)

# Global API keys (set by user via UI)
api_keys = {
    'anthropic': '',
    'google': ''
}


@app.route('/')
def index():
    """Main page with compact layout"""
    return render_template('index.html', models=AVAILABLE_MODELS)


@app.route('/api/set-keys', methods=['POST'])
def set_keys():
    """Set API keys"""
    data = request.json
    api_keys['anthropic'] = data.get('anthropic_key', '')
    api_keys['google'] = data.get('google_key', '')
    
    # Debug: Print key status (first 10 chars only for security)
    print(f"API Keys set - Anthropic: {api_keys['anthropic'][:10]}... Google: {api_keys['google'][:10]}...")
    
    return jsonify({
        'status': 'success',
        'anthropic_set': len(api_keys['anthropic']) > 0,
        'google_set': len(api_keys['google']) > 0
    })


@app.route('/api/check-keys', methods=['GET'])
def check_keys():
    """Check if API keys are set"""
    return jsonify({
        'anthropic_set': len(api_keys.get('anthropic', '')) > 0,
        'google_set': len(api_keys.get('google', '')) > 0,
        'anthropic_length': len(api_keys.get('anthropic', '')),
        'google_length': len(api_keys.get('google', ''))
    })


@app.route('/api/single', methods=['POST'])
def single_prompt():
    """Panel 1: Single AI prompt"""
    try:
        data = request.json
        question = data.get('question')
        model = data.get('model')
        
        if not question or not model:
            return jsonify({'error': 'Missing question or model'}), 400
        
        # Debug: Check if keys are set
        if not api_keys['anthropic']:
            return jsonify({'error': 'Anthropic API key not set. Please set API keys first.'}), 400
        
        print(f"Single prompt - Using Anthropic key: {api_keys['anthropic'][:10]}... (len: {len(api_keys['anthropic'])})")
        
        # Initialize LLM service
        llm = LLMService(
            anthropic_key=api_keys['anthropic'],
            google_key=api_keys['google']
        )
        
        # Get response
        response = llm.call_model(
            model=model,
            prompt=question,
            temperature=0.7
        )
        
        return jsonify({
            'question': question,
            'model': model,
            'response': response
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/council', methods=['POST'])
def council_ai():
    """Panel 2: Council AI with judge"""
    try:
        data = request.json
        question = data.get('question')
        agent_models = data.get('agent_models', [])
        judge_model = data.get('judge_model')
        
        if not question or len(agent_models) != 4 or not judge_model:
            return jsonify({'error': 'Invalid request. Need question, 4 agent models, and judge model'}), 400
        
        # Initialize LLM service
        llm = LLMService(
            anthropic_key=api_keys['anthropic'],
            google_key=api_keys['google']
        )
        
        # Run council
        orchestrator = CouncilOrchestrator(llm)
        agents = [{'model': model} for model in agent_models]
        result = orchestrator.run_council(question, agents, judge_model)
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/debate', methods=['POST'])
def debate_ai():
    """Panel 3: Debating AI"""
    try:
        data = request.json
        question = data.get('question')
        agent_configs = data.get('agents', [])
        max_rounds = data.get('max_rounds', 2)
        
        if not question or not agent_configs:
            return jsonify({'error': 'Missing question or agents'}), 400
        
        # Initialize LLM service
        llm = LLMService(
            anthropic_key=api_keys['anthropic'],
            google_key=api_keys['google']
        )
        
        # Run debate
        orchestrator = DebateOrchestrator(llm)
        result = orchestrator.run_debate(question, agent_configs, max_rounds)
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/meta-review', methods=['POST'])
def meta_review():
    """Panel 4: Meta review of all three outputs"""
    try:
        data = request.json
        question = data.get('question')
        single_output = data.get('single_output')
        council_output = data.get('council_output')
        debate_output = data.get('debate_output')
        review_model = data.get('review_model')
        
        if not all([question, single_output, council_output, debate_output, review_model]):
            return jsonify({'error': 'Missing required data. Please run all three panels first.'}), 400
        
        # Initialize LLM service
        llm = LLMService(
            anthropic_key=api_keys['anthropic'],
            google_key=api_keys['google']
        )
        
        # Create comprehensive review prompt
        review_prompt = f"""You are an expert AI evaluator tasked with reviewing and comparing three different AI interaction paradigms that all attempted to answer the same question.

ORIGINAL QUESTION:
{question}

---

OUTPUT 1 - SINGLE PROMPTING:
{single_output}

---

OUTPUT 2 - COUNCIL AI (4 agents + judge):
{council_output}

---

OUTPUT 3 - DEBATING AI (multi-agent debate):
{debate_output}

---

Please provide a comprehensive meta-review that includes:

1. **INDIVIDUAL RATINGS** (Rate each approach 1-10):
   - Single Prompting: [score]/10 - [brief verdict]
   - Council AI: [score]/10 - [brief verdict]
   - Debating AI: [score]/10 - [brief verdict]

2. **DETAILED CRITIQUE** of each approach:
   - What did each approach do well?
   - What were the weaknesses or limitations?
   - How appropriate was the approach for this question?

3. **COMPARATIVE ANALYSIS**:
   - Which approach provided the most accurate answer?
   - Which was most thorough?
   - Which had the best reasoning?
   - Any notable differences in perspectives?

4. **FINAL VERDICT**:
   - WINNER: [Single/Council/Debating]
   - REASONING: [2-3 sentences explaining why this approach won]

Be critical, fair, and specific. Use examples from the outputs to support your evaluation."""

        system_prompt = """You are an expert AI evaluator with deep knowledge of different AI interaction paradigms. 
You provide fair, balanced, and insightful critiques. You judge based on accuracy, thoroughness, reasoning quality, 
and appropriateness for the question type."""
        
        # Get meta review
        review = llm.call_model(
            model=review_model,
            prompt=review_prompt,
            system_prompt=system_prompt,
            temperature=0.4
        )
        
        return jsonify({
            'question': question,
            'review_model': review_model,
            'review': review
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True, port=5000)
