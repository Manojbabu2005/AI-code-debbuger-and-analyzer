/* ─── State ─────────────────────────────────────────────── */
const state = {
  analyses: 0, errors: 0, fixes: 0,
  qualityHistory: [], errorHistory: [],
  chatHistory: []
};

/* ─── Editor Setup ─────────────────────────────────────── */
const editor = document.getElementById('code-editor');
editor.style.cssText = 'width:100%;height:100%;background:#0d1117;color:#e6edf3;border:none;padding:16px;font-family:"JetBrains Mono",monospace;font-size:14px;resize:none;outline:none;tab-size:4;line-height:1.6;';

editor.addEventListener('keydown', e => {
  if (e.key === 'Enter' && e.ctrlKey) { e.preventDefault(); runAnalysis(); }
  if (e.key === 'Tab') {
    e.preventDefault();
    const s = editor.selectionStart;
    editor.value = editor.value.substring(0, s) + '    ' + editor.value.substring(editor.selectionEnd);
    editor.selectionStart = editor.selectionEnd = s + 4;
  }
});

/* ─── Tab Switching ────────────────────────────────────── */
function switchTab(tab) {
  document.querySelectorAll('.nav-tab').forEach(t => t.classList.remove('active'));
  document.querySelector(`[data-tab="${tab}"]`).classList.add('active');
  document.querySelectorAll('.feature-panel').forEach(p => p.classList.remove('active'));
  document.getElementById('panel-' + tab).classList.add('active');
}

function updateLanguage() {
  document.getElementById('source-lang').value = document.getElementById('lang-selector').value;
}

function clearEditor() { editor.value = ''; }

/* ─── API Helper ───────────────────────────────────────── */
async function apiCall(endpoint, body) {
  const res = await fetch('/api/' + endpoint, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body)
  });
  return res.json();
}

function getCode() { return editor.value; }
function getLang() { return document.getElementById('lang-selector').value; }

function showLoading(container) {
  container.innerHTML = '<div class="loading"><div class="loading-spinner"></div><div class="loading-text">AI is thinking...</div></div>';
  container.style.display = 'block';
}

function showToast(msg, type = 'success') {
  const t = document.createElement('div');
  t.className = 'toast ' + type;
  t.textContent = msg;
  document.body.appendChild(t);
  setTimeout(() => t.remove(), 3000);
}

function copyText(text) {
  navigator.clipboard.writeText(text).then(() => showToast('Copied!')).catch(() => {});
}

function escapeHtml(t) {
  return t.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
}

/* ─── Analysis ─────────────────────────────────────────── */
async function runAnalysis() {
  const code = getCode();
  if (!code.trim()) { showToast('Please enter some code first', 'error'); return; }

  const el = document.getElementById('analyze-results');
  const empty = document.getElementById('analyze-empty');
  empty.style.display = 'none';
  showLoading(el);

  try {
    const r = await apiCall('analyze', { code, language: getLang() });
    if (r.error && !r.errors) {
      el.innerHTML = `<div class="card"><div class="card-title"><span class="icon">⚠️</span>Error</div><p>${escapeHtml(r.error)}</p></div>`;
      return;
    }
    state.analyses++;
    const errors = r.errors || [];
    const suggestions = r.suggestions || [];
    const quality = r.quality || {};
    const complexity = r.complexity || {};
    const summary = r.summary || {};

    state.errors += (summary.total_errors || errors.length);
    state.qualityHistory.push(quality.score || 7);
    state.errorHistory.push(summary.total_errors || errors.length);
    updateDashboard();

    let html = '';

    // Summary stats
    html += `<div class="summary-stats">
      <div class="stat-card"><div class="stat-value errors">${summary.total_errors || errors.filter(e=>e.severity==='error').length}</div><div class="stat-label">Errors</div></div>
      <div class="stat-card"><div class="stat-value warnings">${summary.total_warnings || errors.filter(e=>e.severity==='warning').length}</div><div class="stat-label">Warnings</div></div>
      <div class="stat-card"><div class="stat-value suggestions">${summary.total_suggestions || suggestions.length}</div><div class="stat-label">Suggestions</div></div>
    </div>`;

    // Overall
    if (summary.overall_assessment) {
      html += `<div class="card"><div class="card-title"><span class="icon">📋</span>Summary</div><p style="font-size:13px;color:var(--text-secondary)">${escapeHtml(summary.overall_assessment)}</p></div>`;
    }

    // Errors
    if (errors.length > 0) {
      html += `<div class="card"><div class="card-title"><span class="icon">🚨</span>Issues Found</div>`;
      errors.forEach(e => {
        const sev = e.severity || 'error';
        html += `<div class="error-item ${sev}">
          <div class="error-line">Line ${e.line || '?'}</div>
          <div class="error-msg">${escapeHtml(e.message || String(e))}<br><div class="error-fix">💡 ${escapeHtml(e.fix || '')}</div></div>
        </div>`;
      });
      html += '</div>';
    }

    // Quality
    if (quality.score !== undefined) {
      const pct = (quality.score / 10) * 100;
      html += `<div class="card"><div class="card-title"><span class="icon">⭐</span>Code Quality — ${quality.score}/10</div>
        <div class="quality-score"><div class="score-circle" style="--score:${pct}"><span class="score-value">${quality.score}</span></div></div>
        <div class="quality-metrics">
          <div class="metric-item"><div class="metric-label">Naming</div><div class="metric-value">${escapeHtml(quality.naming || 'N/A')}</div></div>
          <div class="metric-item"><div class="metric-label">Structure</div><div class="metric-value">${escapeHtml(quality.structure || 'N/A')}</div></div>
          <div class="metric-item"><div class="metric-label">Duplication</div><div class="metric-value">${escapeHtml(quality.duplication || 'N/A')}</div></div>
          <div class="metric-item"><div class="metric-label">Maintainability</div><div class="metric-value">${escapeHtml(quality.maintainability || 'N/A')}</div></div>
        </div></div>`;
    }

    // Complexity
    if (complexity.time) {
      html += `<div class="card"><div class="card-title"><span class="icon">⏱️</span>Complexity Analysis</div>
        <div class="complexity-badges">
          <div class="complexity-badge">Time: ${escapeHtml(complexity.time)}</div>
          <div class="complexity-badge">Space: ${escapeHtml(complexity.space || 'O(1)')}</div>
        </div>
        <p style="margin-top:10px;font-size:12px;color:var(--text-secondary)">${escapeHtml(complexity.explanation || '')}</p></div>`;
    }

    // Suggestions
    if (suggestions.length > 0) {
      html += `<div class="card"><div class="card-title"><span class="icon">💡</span>Suggestions</div>`;
      suggestions.forEach(s => {
        html += `<div class="error-item info">
          <div class="error-line">${s.line ? 'Line ' + s.line : '—'}</div>
          <div class="error-msg">${escapeHtml(s.message || String(s))}</div>
        </div>`;
      });
      html += '</div>';
    }

    // Fixed code
    if (r.fixed_code) {
      html += `<div class="card"><div class="card-title"><span class="icon">🛠️</span>Fixed Code</div>
        <div class="code-block"><button class="copy-btn" onclick="copyText(document.getElementById('fixed-code').textContent)">📋 Copy</button>
        <pre id="fixed-code">${escapeHtml(r.fixed_code)}</pre></div>
        <button class="toolbar-btn" style="margin-top:8px" onclick="editor.value=document.getElementById('fixed-code').textContent;showToast('Fixed code applied!')">✅ Apply Fix</button></div>`;
    }

    el.innerHTML = html;
  } catch (err) {
    el.innerHTML = `<div class="card"><p>Error: ${escapeHtml(err.message)}</p></div>`;
  }
}

/* ─── Chat ─────────────────────────────────────────────── */
async function sendChat() {
  const input = document.getElementById('chat-input');
  const q = input.value.trim();
  if (!q) return;
  input.value = '';

  const msgs = document.getElementById('chat-messages');
  msgs.innerHTML += `<div class="chat-msg user">${escapeHtml(q)}</div>`;
  msgs.innerHTML += '<div class="chat-msg ai" id="chat-loading"><div class="loading-spinner" style="width:20px;height:20px;border-width:2px"></div></div>';
  msgs.scrollTop = msgs.scrollHeight;

  const historyStr = state.chatHistory.map(h => `User: ${h.q}\nAI: ${h.a}`).join('\n');

  try {
    const r = await apiCall('chat', { code: getCode(), question: q, history: historyStr, language: getLang() });
    document.getElementById('chat-loading').remove();
    const resp = r.response || r.error || 'No response';
    state.chatHistory.push({ q, a: resp });
    msgs.innerHTML += `<div class="chat-msg ai">${formatMarkdown(resp)}</div>`;
  } catch (err) {
    document.getElementById('chat-loading')?.remove();
    msgs.innerHTML += `<div class="chat-msg ai">Error: ${escapeHtml(err.message)}</div>`;
  }
  msgs.scrollTop = msgs.scrollHeight;
}

function formatMarkdown(text) {
  let h = escapeHtml(text);
  h = h.replace(/```(\w*)\n([\s\S]*?)```/g, '<pre><code>$2</code></pre>');
  h = h.replace(/`([^`]+)`/g, '<code style="background:var(--bg-tertiary);padding:2px 5px;border-radius:3px;font-size:12px">$1</code>');
  h = h.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
  h = h.replace(/\n/g, '<br>');
  return h;
}

/* ─── Converter ────────────────────────────────────────── */
async function convertCode() {
  const code = getCode();
  if (!code.trim()) { showToast('Enter code first', 'error'); return; }
  const el = document.getElementById('converter-results');
  showLoading(el);

  try {
    const r = await apiCall('convert', {
      code, source_lang: document.getElementById('source-lang').value,
      target_lang: document.getElementById('target-lang').value
    });
    if (r.error) { el.innerHTML = `<div class="card"><p>⚠️ ${escapeHtml(r.error)}</p></div>`; return; }
    let html = `<div class="converter-output"><button class="copy-btn" style="position:absolute;top:8px;right:8px;z-index:1" onclick="copyText(document.getElementById('converted-code').textContent)">📋 Copy</button>
      <pre id="converted-code" style="position:relative">${escapeHtml(r.converted_code || '')}</pre></div>`;
    if (r.notes && r.notes.length) {
      html += `<div class="card" style="margin-top:12px"><div class="card-title"><span class="icon">📝</span>Conversion Notes</div><ul class="conversion-notes">`;
      r.notes.forEach(n => { html += `<li>${escapeHtml(n)}</li>`; });
      html += '</ul></div>';
    }
    if (r.explanation) {
      html += `<div class="card"><div class="card-title"><span class="icon">📖</span>Explanation</div><p style="font-size:13px;color:var(--text-secondary);line-height:1.6">${escapeHtml(r.explanation)}</p></div>`;
    }
    html += `<button class="toolbar-btn" style="margin-top:8px" onclick="editor.value=document.getElementById('converted-code').textContent;showToast('Converted code applied!')">✅ Use Converted Code</button>`;
    el.innerHTML = html;
  } catch (err) {
    el.innerHTML = `<div class="card"><p>Error: ${escapeHtml(err.message)}</p></div>`;
  }
}

/* ─── Explain ──────────────────────────────────────────── */
async function explainCode() {
  const code = getCode();
  if (!code.trim()) { showToast('Enter code first', 'error'); return; }
  const el = document.getElementById('explain-results');
  document.getElementById('explain-empty').style.display = 'none';
  showLoading(el);
  try {
    const r = await apiCall('explain', { code, language: getLang() });
    if (r.error) { el.innerHTML = `<div class="card"><p>⚠️ ${escapeHtml(r.error)}</p></div>`; return; }
    el.innerHTML = `<div class="card explanation-content">${formatMarkdown(r.explanation || '')}</div>`;
  } catch (err) {
    el.innerHTML = `<div class="card"><p>Error: ${escapeHtml(err.message)}</p></div>`;
  }
}

/* ─── Debug ────────────────────────────────────────────── */
async function debugCode() {
  const code = getCode();
  if (!code.trim()) { showToast('Enter code first', 'error'); return; }
  const el = document.getElementById('debug-results');
  document.getElementById('debug-empty').style.display = 'none';
  showLoading(el);
  try {
    const r = await apiCall('debug', { code, language: getLang() });
    if (r.error) { el.innerHTML = `<div class="card"><p>⚠️ ${escapeHtml(r.error)}</p></div>`; return; }
    let html = '<div class="card"><div class="card-title"><span class="icon">🐛</span>Execution Trace</div>';
    (r.steps || []).forEach(s => {
      const vars = s.variables ? Object.entries(s.variables).map(([k,v]) => `${k}=${v}`).join(', ') : '';
      html += `<div class="debug-step">
        <div class="step-num">#${s.step}</div>
        <div><div>Line ${s.line}: ${escapeHtml(s.action || '')}</div>
        ${vars ? `<div class="step-vars">📦 ${escapeHtml(vars)}</div>` : ''}
        ${s.output ? `<div style="color:var(--accent-yellow);font-size:11px;margin-top:2px">→ ${escapeHtml(s.output)}</div>` : ''}
        </div></div>`;
    });
    if (r.final_output) html += `<div style="margin-top:12px;padding:10px;background:var(--bg-tertiary);border-radius:8px;font-family:'JetBrains Mono',monospace;font-size:12px"><strong>Output:</strong><br>${escapeHtml(r.final_output)}</div>`;
    html += '</div>';
    el.innerHTML = html;
  } catch (err) {
    el.innerHTML = `<div class="card"><p>Error: ${escapeHtml(err.message)}</p></div>`;
  }
}

/* ─── Test Cases ───────────────────────────────────────── */
async function generateTests() {
  const code = getCode();
  if (!code.trim()) { showToast('Enter code first', 'error'); return; }
  const el = document.getElementById('testcases-results');
  document.getElementById('testcases-empty').style.display = 'none';
  showLoading(el);
  try {
    const r = await apiCall('testcases', { code, language: getLang() });
    if (r.error) { el.innerHTML = `<div class="card"><p>⚠️ ${escapeHtml(r.error)}</p></div>`; return; }
    let html = '<div class="card"><div class="card-title"><span class="icon">🧪</span>Generated Test Cases</div>';
    (r.test_cases || []).forEach(tc => {
      html += `<div class="test-case">
        <span class="test-type ${tc.type || 'normal'}">${tc.type || 'test'}</span>
        <div style="font-weight:500;margin-bottom:4px">${escapeHtml(tc.name || '')}</div>
        <div style="font-size:12px;color:var(--text-secondary)">Input: ${escapeHtml(tc.input || 'N/A')}</div>
        <div style="font-size:12px;color:var(--accent-green)">Expected: ${escapeHtml(tc.expected_output || 'N/A')}</div>
        <div style="font-size:11px;color:var(--text-muted);margin-top:4px">${escapeHtml(tc.reasoning || '')}</div>
      </div>`;
    });
    html += '</div>';
    if (r.test_code) {
      html += `<div class="card"><div class="card-title"><span class="icon">📝</span>Test Code</div>
        <div class="code-block"><button class="copy-btn" onclick="copyText(this.nextElementSibling.textContent)">📋 Copy</button>
        <pre>${escapeHtml(r.test_code)}</pre></div></div>`;
    }
    el.innerHTML = html;
  } catch (err) {
    el.innerHTML = `<div class="card"><p>Error: ${escapeHtml(err.message)}</p></div>`;
  }
}

/* ─── Interview ────────────────────────────────────────── */
async function interviewMode() {
  const code = getCode();
  if (!code.trim()) { showToast('Enter code first', 'error'); return; }
  const el = document.getElementById('interview-results');
  document.getElementById('interview-empty').style.display = 'none';
  showLoading(el);
  try {
    const r = await apiCall('interview', { code, language: getLang() });
    if (r.error) { el.innerHTML = `<div class="card"><p>⚠️ ${escapeHtml(r.error)}</p></div>`; return; }
    let html = '';
    (r.questions || []).forEach((q, i) => {
      html += `<div class="question-card">
        <div class="question-text">Q${i+1}: ${escapeHtml(q.question || '')}</div>
        <div class="question-meta">
          <span class="difficulty-badge ${q.difficulty || 'medium'}">${q.difficulty || 'medium'}</span>
          <span style="color:var(--text-muted)">${escapeHtml(q.topic || '')}</span>
        </div>
        ${q.hint ? `<div style="font-size:11px;color:var(--accent-yellow);margin-top:6px">💡 Hint: ${escapeHtml(q.hint)}</div>` : ''}
        <button class="reveal-btn" onclick="this.nextElementSibling.classList.toggle('show');this.textContent=this.textContent==='Show Answer'?'Hide Answer':'Show Answer'">Show Answer</button>
        <div class="answer-text">${escapeHtml(q.answer || '')}</div>
      </div>`;
    });
    el.innerHTML = html;
  } catch (err) {
    el.innerHTML = `<div class="card"><p>Error: ${escapeHtml(err.message)}</p></div>`;
  }
}

/* ─── Plagiarism ───────────────────────────────────────── */
async function checkPlagiarism() {
  const code = getCode();
  if (!code.trim()) { showToast('Enter code first', 'error'); return; }
  const el = document.getElementById('plagiarism-results');
  document.getElementById('plagiarism-empty').style.display = 'none';
  showLoading(el);
  try {
    const r = await apiCall('plagiarism', { code, language: getLang() });
    if (r.error) { el.innerHTML = `<div class="card"><p>⚠️ ${escapeHtml(r.error)}</p></div>`; return; }
    const score = r.similarity_score || 0;
    const color = score > 70 ? 'var(--accent-red)' : score > 40 ? 'var(--accent-yellow)' : 'var(--accent-green)';
    let html = `<div class="card">
      <div class="card-title"><span class="icon">🔎</span>Originality Report</div>
      <div class="similarity-score" style="color:${color}">${score}%</div>
      <div style="text-align:center;font-size:12px;color:var(--text-muted);margin-bottom:8px">Similarity Score</div>
      <div class="similarity-meter"><div class="similarity-fill" style="width:${score}%;background:${score > 70 ? 'var(--gradient-3)' : 'var(--gradient-2)'}"></div></div>
      <p style="font-size:13px;color:var(--text-secondary);margin-top:12px">${escapeHtml(r.assessment || '')}</p>
    </div>`;
    if (r.common_patterns && r.common_patterns.length) {
      html += '<div class="card"><div class="card-title"><span class="icon">🔗</span>Common Patterns Found</div>';
      r.common_patterns.forEach(p => {
        html += `<div class="error-item warning"><div class="error-line">${escapeHtml(p.lines || '')}</div><div class="error-msg">${escapeHtml(p.pattern || '')} <br><span style="font-size:11px;color:var(--text-muted)">${escapeHtml(p.source || '')}</span></div></div>`;
      });
      html += '</div>';
    }
    if (r.recommendation) {
      html += `<div class="card"><div class="card-title"><span class="icon">💡</span>Recommendation</div><p style="font-size:13px">${escapeHtml(r.recommendation)}</p></div>`;
    }
    el.innerHTML = html;
  } catch (err) {
    el.innerHTML = `<div class="card"><p>Error: ${escapeHtml(err.message)}</p></div>`;
  }
}

/* ─── Format ───────────────────────────────────────────── */
async function formatCode() {
  const code = getCode();
  if (!code.trim()) return;
  try {
    const r = await apiCall('format', { code, language: getLang() });
    if (r.formatted_code) {
      editor.value = r.formatted_code;
      showToast('Code formatted! ✨');
    }
  } catch (err) {
    showToast('Format failed: ' + err.message, 'error');
  }
}

/* ─── API Key Modal ────────────────────────────────────── */
function showApiKeyModal() { document.getElementById('api-modal').classList.remove('hidden'); }
function hideApiKeyModal() { document.getElementById('api-modal').classList.add('hidden'); }

async function saveApiKey() {
  const key = document.getElementById('api-key-input').value.trim();
  if (!key) { showToast('Please enter a key', 'error'); return; }
  try {
    const r = await fetch('/api/set-key', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ key })
    }).then(r => r.json());
    if (r.status === 'ok') {
      showToast('API key saved! AI features enabled ✨');
      document.getElementById('ai-status').className = 'status-badge online';
      document.getElementById('ai-status').textContent = '● AI Online';
      hideApiKeyModal();
    } else {
      showToast(r.error || 'Failed', 'error');
    }
  } catch (err) { showToast('Failed to save key', 'error'); }
}

/* ─── Dashboard ────────────────────────────────────────── */
function updateDashboard() {
  document.getElementById('dash-analyses').textContent = state.analyses;
  document.getElementById('dash-errors').textContent = state.errors;
  document.getElementById('dash-fixes').textContent = state.fixes;
  drawCharts();
}

function drawCharts() {
  drawBarChart('chart-history', state.errorHistory, 'Errors per Analysis', 'rgba(248,81,73,0.6)');
  drawBarChart('chart-quality', state.qualityHistory, 'Quality Score', 'rgba(88,166,255,0.6)');
}

function drawBarChart(id, data, label, color) {
  const canvas = document.getElementById(id);
  if (!canvas || !data.length) return;
  const ctx = canvas.getContext('2d');
  canvas.width = canvas.offsetWidth * 2;
  canvas.height = 300;
  ctx.clearRect(0, 0, canvas.width, canvas.height);

  const max = Math.max(...data, 1);
  const barW = Math.min(40, (canvas.width - 40) / data.length - 4);
  const startX = 20;

  data.forEach((val, i) => {
    const h = (val / max) * (canvas.height - 60);
    const x = startX + i * (barW + 4);
    const y = canvas.height - 30 - h;

    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.roundRect(x, y, barW, h, 4);
    ctx.fill();

    ctx.fillStyle = '#8b949e';
    ctx.font = '18px Inter';
    ctx.textAlign = 'center';
    ctx.fillText(val, x + barW / 2, y - 8);
  });

  ctx.fillStyle = '#6e7681';
  ctx.font = '16px Inter';
  ctx.fillText(label, canvas.width / 2, canvas.height - 6);
}

/* ─── Init ─────────────────────────────────────────────── */
(async function init() {
  try {
    const r = await fetch('/api/status').then(r => r.json());
    if (r.ai_enabled) {
      document.getElementById('ai-status').className = 'status-badge online';
      document.getElementById('ai-status').textContent = '● AI Online';
    }
  } catch (e) {}
})();
