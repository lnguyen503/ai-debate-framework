// AI Debate Demo - Compact Layout Version

// UI Helper Functions
function toggleSection(sectionId) {
    const section = document.getElementById(sectionId);
    const toggle = document.getElementById(sectionId.replace('-content', '-toggle'));
    if (section.style.display === 'none') {
        section.style.display = 'flex';
        toggle.textContent = '▼';
    } else {
        section.style.display = 'none';
        toggle.textContent = '▶';
    }
}

function togglePanel(panelName) {
    const panel = document.getElementById(`panel-${panelName}`);
    const toggle = document.getElementById(`toggle-${panelName}`);
    if (panel.classList.contains('collapsed')) {
        panel.classList.remove('collapsed');
        toggle.classList.remove('rotated');
    } else {
        panel.classList.add('collapsed');
        toggle.classList.add('rotated');
    }
}

function toggleConfig(configId) {
    const config = document.getElementById(configId);
    config.style.display = config.style.display === 'none' ? 'block' : 'none';
}

function updateStatus(statusId, message, type = 'info') {
    const statusBar = document.getElementById(statusId);
    statusBar.textContent = message;
    statusBar.className = 'status-bar';
    if (type) statusBar.classList.add(type);
}

function getMainQuestion() {
    return document.getElementById('main-question').value;
}

function runAll() {
    const question = getMainQuestion();
    if (!question) {
        alert('Please enter a question first');
        return;
    }
    
    // Run all three approaches
    runSingle();
    setTimeout(() => runCouncil(), 500);
    setTimeout(() => runDebate(), 1000);
}

function clearAll() {
    document.getElementById('main-question').value = '';
    document.getElementById('single-response').innerHTML = 'Click "Run" to get a single AI response...';
    document.getElementById('council-responses').innerHTML = 'Click "Run" to see 4 agents provide answers...';
    document.getElementById('council-judge-result').innerHTML = 'Waiting for judge evaluation...';
    document.getElementById('debate-history').innerHTML = 'Click "Run" to start the debate...';
    document.getElementById('debate-consensus').innerHTML = 'Waiting for consensus...';
    document.getElementById('meta-review-result').innerHTML = 'Run all three approaches above, then click "Review" for comprehensive analysis...';
    document.getElementById('review-summary').style.display = 'none';
    
    updateStatus('status-single', 'Ready');
    updateStatus('status-council', 'Ready');
    updateStatus('status-debate', 'Ready');
    updateStatus('status-review', 'Ready - Run all three approaches first');
}

// Debug function to check if keys are stored on server
async function checkKeys() {
    try {
        const response = await fetch('/api/check-keys');
        const data = await response.json();
        console.log('Server key status:', data);
        alert(`Server Key Status:\nAnthropic: ${data.anthropic_set} (length: ${data.anthropic_length})\nGoogle: ${data.google_set} (length: ${data.google_length})`);
    } catch (error) {
        console.error('Error checking keys:', error);
        alert('Error checking keys: ' + error.message);
    }
}

// Configure marked.js for markdown rendering
marked.setOptions({
    highlight: function(code, lang) {
        if (lang && hljs.getLanguage(lang)) {
            return hljs.highlight(code, { language: lang }).value;
        }
        return hljs.highlightAuto(code).value;
    },
    breaks: true,
    gfm: true
});

// Render markdown with copy buttons for code blocks
function renderMarkdown(text) {
    // Parse markdown
    let html = marked.parse(text);
    
    // Wrap code blocks with copy button
    const wrapper = document.createElement('div');
    wrapper.innerHTML = html;
    
    // Find all pre > code blocks and add copy buttons
    const codeBlocks = wrapper.querySelectorAll('pre code');
    codeBlocks.forEach((codeBlock, index) => {
        const pre = codeBlock.parentElement;
        const language = codeBlock.className.match(/language-(\w+)/)?.[1] || 'text';
        
        // Create wrapper for code block
        const codeWrapper = document.createElement('div');
        codeWrapper.className = 'code-block-wrapper';
        
        // Create copy button
        const copyBtn = document.createElement('button');
        copyBtn.className = 'copy-code-btn';
        copyBtn.textContent = 'Copy';
        copyBtn.setAttribute('data-code-index', index);
        copyBtn.onclick = () => copyCode(codeBlock.textContent, copyBtn);
        
        // Wrap the pre element
        pre.parentNode.insertBefore(codeWrapper, pre);
        codeWrapper.appendChild(copyBtn);
        codeWrapper.appendChild(pre);
    });
    
    return wrapper.innerHTML;
}

// Copy code to clipboard
function copyCode(code, button) {
    navigator.clipboard.writeText(code).then(() => {
        // Visual feedback
        const originalText = button.textContent;
        button.textContent = 'Copied!';
        button.classList.add('copied');
        
        setTimeout(() => {
            button.textContent = originalText;
            button.classList.remove('copied');
        }, 2000);
    }).catch(err => {
        console.error('Failed to copy:', err);
        alert('Failed to copy code');
    });
}

// Set API Keys
async function setAPIKeys() {
    const anthropicKey = document.getElementById('anthropic-key').value;
    const googleKey = document.getElementById('google-key').value;
    
    if (!anthropicKey || !googleKey) {
        alert('Please provide both API keys');
        return;
    }
    
    try {
        const response = await fetch('/api/set-keys', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                anthropic_key: anthropicKey,
                google_key: googleKey
            })
        });
        
        if (response.ok) {
            const result = await response.json();
            console.log('Keys set result:', result);
            document.getElementById('key-status').textContent = `✓ Keys set successfully! (Anthropic: ${result.anthropic_set}, Google: ${result.google_set})`;
            document.getElementById('key-status').style.color = 'green';
        } else {
            throw new Error('Failed to set keys');
        }
    } catch (error) {
        alert('Error setting keys: ' + error.message);
        document.getElementById('key-status').textContent = '✗ Error setting keys';
        document.getElementById('key-status').style.color = 'red';
    }
}

// Panel 1: Single Prompting
async function runSingle() {
    const question = getMainQuestion();
    const model = document.getElementById('single-model').value;
    const responseBox = document.getElementById('single-response');
    
    if (!question) {
        alert('Please enter a question in the main question box');
        return;
    }
    
    // Check if API keys are set
    const keyStatus = document.getElementById('key-status').textContent;
    if (!keyStatus.includes('successfully')) {
        alert('Please set your API keys first (expand the API Keys section at the top)');
        return;
    }
    
    // Show loading
    updateStatus('status-single', 'Generating response...', 'loading');
    responseBox.innerHTML = '<p>Loading...</p>';
    
    try {
        const response = await fetch('/api/single', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({question, model})
        });
        
        const data = await response.json();
        
        if (response.ok) {
            responseBox.innerHTML = renderMarkdown(data.response);
            updateStatus('status-single', 'Complete ✓', 'success');
        } else {
            responseBox.innerHTML = '<p class="error">Error: ' + data.error + '</p>';
            updateStatus('status-single', 'Error ✗', 'error');
        }
    } catch (error) {
        responseBox.innerHTML = '<p class="error">Error: ' + error.message + '</p>';
        updateStatus('status-single', 'Error ✗', 'error');
    }
}

// Panel 2: Council AI
async function runCouncil() {
    const question = getMainQuestion();
    const agentModels = [
        document.getElementById('council-model-1').value,
        document.getElementById('council-model-2').value,
        document.getElementById('council-model-3').value,
        document.getElementById('council-model-4').value
    ];
    const judgeModel = document.getElementById('council-judge').value;
    
    if (!question) {
        alert('Please enter a question in the main question box');
        return;
    }
    
    // Check if API keys are set
    const keyStatus = document.getElementById('key-status').textContent;
    if (!keyStatus.includes('successfully')) {
        alert('Please set your API keys first (expand the API Keys section at the top)');
        return;
    }
    
    // Show loading
    const responsesBox = document.getElementById('council-responses');
    const judgeBox = document.getElementById('council-judge-result');
    updateStatus('status-council', 'Running council (4 agents + judge)...', 'loading');
    responsesBox.innerHTML = '<p>Loading council responses...</p>';
    judgeBox.innerHTML = '<p>Waiting for responses...</p>';
    
    try {
        const response = await fetch('/api/council', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                question,
                agent_models: agentModels,
                judge_model: judgeModel
            })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            displayCouncilResults(data);
            updateStatus('status-council', 'Complete ✓', 'success');
        } else {
            responsesBox.innerHTML = '<p class="error">Error: ' + data.error + '</p>';
            judgeBox.innerHTML = '<p>Error occurred</p>';
            updateStatus('status-council', 'Error ✗', 'error');
        }
    } catch (error) {
        responsesBox.innerHTML = '<p class="error">Error: ' + error.message + '</p>';
        judgeBox.innerHTML = '<p>Error occurred</p>';
        updateStatus('status-council', 'Error ✗', 'error');
    }
}

function displayCouncilResults(data) {
    // Display agent responses
    const responsesBox = document.getElementById('council-responses');
    responsesBox.innerHTML = '';
    
    data.responses.forEach((resp, index) => {
        const agentDiv = document.createElement('div');
        agentDiv.className = 'agent-response';
        if (resp.agent_id === data.judge.winner_id) {
            agentDiv.classList.add('winner');
        }
        
        agentDiv.innerHTML = `
            <h4>Agent ${resp.agent_id} ${resp.agent_id === data.judge.winner_id ? '🏆 WINNER' : ''}</h4>
            <p><strong>Model:</strong> ${resp.model}</p>
            <div class="agent-response-content">${renderMarkdown(resp.response)}</div>
        `;
        
        responsesBox.appendChild(agentDiv);
    });
    
    // Display judge evaluation
    const judgeBox = document.getElementById('council-judge-result');
    judgeBox.innerHTML = renderMarkdown(data.judge.evaluation);
}

// Panel 3: Debating AI
async function runDebate() {
    const question = getMainQuestion();
    const agents = [
        {
            name: document.getElementById('debate-name-1').value,
            model: document.getElementById('debate-model-1').value
        },
        {
            name: document.getElementById('debate-name-2').value,
            model: document.getElementById('debate-model-2').value
        }
    ];
    const maxRounds = parseInt(document.getElementById('debate-rounds').value);
    
    if (!question) {
        alert('Please enter a question in the main question box');
        return;
    }
    
    // Check if API keys are set
    const keyStatus = document.getElementById('key-status').textContent;
    if (!keyStatus.includes('successfully')) {
        alert('Please set your API keys first (expand the API Keys section at the top)');
        return;
    }
    
    // Show loading
    const historyBox = document.getElementById('debate-history');
    const consensusBox = document.getElementById('debate-consensus');
    updateStatus('status-debate', 'Running debate (Pro vs Con)...', 'loading');
    historyBox.innerHTML = '<p>Running debate...</p>';
    consensusBox.innerHTML = '<p>Waiting for consensus...</p>';
    
    try {
        const response = await fetch('/api/debate', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                question,
                agents,
                max_rounds: maxRounds
            })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            displayDebateResults(data);
            updateStatus('status-debate', 'Complete ✓', 'success');
        } else {
            historyBox.innerHTML = '<p class="error">Error: ' + data.error + '</p>';
            consensusBox.innerHTML = '<p>Error occurred</p>';
            updateStatus('status-debate', 'Error ✗', 'error');
        }
    } catch (error) {
        historyBox.innerHTML = '<p class="error">Error: ' + error.message + '</p>';
        consensusBox.innerHTML = '<p>Error occurred</p>';
        updateStatus('status-debate', 'Error ✗', 'error');
    }
}

function displayDebateResults(data) {
    // Display debate history
    const historyBox = document.getElementById('debate-history');
    historyBox.innerHTML = '';
    
    data.debate_history.forEach(entry => {
        const roundDiv = document.createElement('div');
        roundDiv.className = 'debate-round';
        
        if (entry.type === 'initial_responses') {
            roundDiv.innerHTML = `<h4>Round ${entry.round}: Initial Responses</h4>`;
            
            entry.responses.forEach(resp => {
                const respDiv = document.createElement('div');
                respDiv.className = 'debater-response';
                respDiv.innerHTML = `
                    <span class="debater-name">${resp.agent}:</span><br>
                    ${renderMarkdown(resp.response)}
                `;
                roundDiv.appendChild(respDiv);
            });
        } else if (entry.type === 'critiques') {
            roundDiv.innerHTML = `<h4>Round ${entry.round}: Critiques & Refinements</h4>`;
            
            entry.critiques.forEach(crit => {
                const critDiv = document.createElement('div');
                critDiv.className = 'debater-response';
                critDiv.innerHTML = `
                    <span class="debater-name">${crit.agent}:</span><br>
                    ${renderMarkdown(crit.critique)}
                `;
                roundDiv.appendChild(critDiv);
            });
        }
        
        historyBox.appendChild(roundDiv);
    });
    
    // Display final consensus
    const consensusBox = document.getElementById('debate-consensus');
    consensusBox.innerHTML = renderMarkdown(data.final_answer);
    
    // Add round count info
    const infoDiv = document.createElement('div');
    infoDiv.style.marginTop = '10px';
    infoDiv.style.fontStyle = 'italic';
    infoDiv.style.color = '#666';
    infoDiv.textContent = `Consensus reached after ${data.total_rounds} rounds`;
    consensusBox.appendChild(infoDiv);
}

// Panel 4: Meta Review
async function runMetaReview() {
    const reviewModel = document.getElementById('review-model').value;
    const reviewBox = document.getElementById('meta-review-result');
    const summaryDiv = document.getElementById('review-summary');
    
    // Get outputs from all three panels (preserve markdown/code by getting innerText)
    const singleResponse = document.getElementById('single-response').innerText;
    
    // Get FULL council output (all agents + judge)
    const councilAgentsText = document.getElementById('council-responses').innerText;
    const councilJudgeText = document.getElementById('council-judge-result').innerText;
    const councilResponse = `AGENT RESPONSES:\n${councilAgentsText}\n\nJUDGE VERDICT:\n${councilJudgeText}`;
    
    const debateConsensus = document.getElementById('debate-consensus').innerText;
    
    // Get the question from main question box
    const question = getMainQuestion();
    
    if (!question) {
        alert('Please enter a question in the main question box first');
        return;
    }
    
    // Check if API keys are set
    const keyStatus = document.getElementById('key-status').textContent;
    if (!keyStatus.includes('successfully')) {
        alert('Please set your API keys first (expand the API Keys section at the top)');
        return;
    }
    
    if (!singleResponse || singleResponse.includes('Click "Run"') ||
        !councilResponse || councilResponse.includes('Waiting for') ||
        !debateConsensus || debateConsensus.includes('Waiting for')) {
        alert('Please run all three panels first to generate outputs for comparison');
        return;
    }
    
    // Show loading
    updateStatus('status-review', 'Analyzing all three outputs (30-60 sec)...', 'loading');
    reviewBox.innerHTML = '<p>Analyzing all three outputs... This may take 30-60 seconds...</p>';
    summaryDiv.style.display = 'none';
    
    try {
        const response = await fetch('/api/meta-review', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                question: question,
                single_output: singleResponse,
                council_output: councilResponse,
                debate_output: debateConsensus,
                review_model: reviewModel
            })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            reviewBox.innerHTML = renderMarkdown(data.review);
            parseMetaReview(data.review);
            updateStatus('status-review', 'Complete ✓', 'success');
        } else {
            reviewBox.innerHTML = '<p class="error">Error: ' + data.error + '</p>';
            updateStatus('status-review', 'Error ✗', 'error');
        }
    } catch (error) {
        reviewBox.innerHTML = '<p class="error">Error: ' + error.message + '</p>';
        updateStatus('status-review', 'Error ✗', 'error');
    }
}

// Parse the meta review to extract ratings and winner
function parseMetaReview(reviewText) {
    const summaryDiv = document.getElementById('review-summary');
    
    // Extract ratings using regex
    const singleMatch = reviewText.match(/Single Prompting[:\s]+(\d+)\/10/i);
    const councilMatch = reviewText.match(/Council AI[:\s]+(\d+)\/10/i);
    const debateMatch = reviewText.match(/Debating AI[:\s]+(\d+)\/10/i);
    
    // Extract winner
    const winnerMatch = reviewText.match(/WINNER[:\s]+(Single|Council|Debating)/i);
    const reasonMatch = reviewText.match(/REASONING[:\s]+([^\n]+(?:\n(?!#)[^\n]+)*)/i);
    
    if (singleMatch) {
        const singleRatingEl = document.getElementById('single-rating');
        if (singleRatingEl) {
            singleRatingEl.textContent = singleMatch[1] + '/10';
            highlightRatingValue('single-rating', parseInt(singleMatch[1]));
        }
    }
    
    if (councilMatch) {
        const councilRatingEl = document.getElementById('council-rating');
        if (councilRatingEl) {
            councilRatingEl.textContent = councilMatch[1] + '/10';
            highlightRatingValue('council-rating', parseInt(councilMatch[1]));
        }
    }
    
    if (debateMatch) {
        const debateRatingEl = document.getElementById('debate-rating');
        if (debateRatingEl) {
            debateRatingEl.textContent = debateMatch[1] + '/10';
            highlightRatingValue('debate-rating', parseInt(debateMatch[1]));
        }
    }
    
    if (winnerMatch) {
        let winnerName = winnerMatch[1];
        if (winnerName.toLowerCase() === 'single') winnerName = 'Single Prompting';
        else if (winnerName.toLowerCase() === 'council') winnerName = 'Council AI';
        else if (winnerName.toLowerCase() === 'debating') winnerName = 'Debating AI';
        
        const winnerNameEl = document.getElementById('winner-name');
        if (winnerNameEl) {
            winnerNameEl.textContent = winnerName;
        }
        
        if (reasonMatch) {
            const winnerReasonEl = document.getElementById('winner-reason');
            if (winnerReasonEl) {
                winnerReasonEl.textContent = reasonMatch[1].trim();
            }
        }
    }
    
    // Show summary cards
    summaryDiv.style.display = 'grid';
}

// Highlight rating based on score
function highlightRatingValue(ratingId, score) {
    const ratingDiv = document.getElementById(ratingId);
    
    if (!ratingDiv) {
        console.warn(`Element with id '${ratingId}' not found`);
        return;
    }
    
    if (score >= 8) {
        ratingDiv.style.color = '#28a745'; // Green
    } else if (score >= 6) {
        ratingDiv.style.color = '#ffc107'; // Yellow/Orange
    } else {
        ratingDiv.style.color = '#dc3545'; // Red
    }
}

// Auto-set default model selections for variety
window.addEventListener('DOMContentLoaded', () => {
    // Council defaults: mix of models
    const councilModels = document.querySelectorAll('.council-select');
    const modelOptions = Array.from(councilModels[0].options).map(opt => opt.value);
    
    councilModels.forEach((select, index) => {
        if (modelOptions[index]) {
            select.value = modelOptions[index];
        }
    });
    
    // Debate defaults: different models (2 debaters)
    if (modelOptions.length >= 2) {
        document.getElementById('debate-model-2').value = modelOptions[1];
    }
});
