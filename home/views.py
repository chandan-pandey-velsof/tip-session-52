from django.http import HttpResponse


def index(request):
    """Art Unit Predictor page — paste an invention description and predict USPTO group art units."""

    html = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Art Unit Predictor — TriangleIP</title>
<link rel='stylesheet' href='/static/tip_design.css'>
<style>
  .predictor-textarea {
    width: 100%;
    min-height: 200px;
    padding: 12px 16px;
    border: 1px solid var(--tip-border, #d1d5db);
    border-radius: 8px;
    font-family: 'Be Vietnam Pro', sans-serif;
    font-size: 14px;
    line-height: 1.6;
    resize: vertical;
    box-sizing: border-box;
    background: #fff;
    color: var(--tip-text, #1f2937);
    transition: border-color 0.2s;
  }
  .predictor-textarea:focus {
    outline: none;
    border-color: var(--tip-primary, #4f46e5);
    box-shadow: 0 0 0 3px rgba(79,70,229,0.12);
  }
  .predictor-textarea::placeholder {
    color: var(--tip-text-secondary, #6b7280);
  }
  .word-count {
    font-size: 13px;
    color: var(--tip-text-secondary, #6b7280);
    margin-top: 6px;
    text-align: right;
  }
  .word-count.warning { color: #d97706; }
  .word-count.ok { color: #059669; }
  .results-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 24px;
    margin-top: 24px;
  }
  @media (max-width: 768px) {
    .results-grid { grid-template-columns: 1fr; }
  }
  .confidence-bar-bg {
    width: 100%;
    height: 8px;
    background: #e5e7eb;
    border-radius: 4px;
    overflow: hidden;
  }
  .confidence-bar-fill {
    height: 100%;
    border-radius: 4px;
    transition: width 0.6s ease;
  }
  .rating-5 { background: #059669; }
  .rating-4 { background: #2563eb; }
  .rating-3 { background: #d97706; }
  .rating-2 { background: #ea580c; }
  .rating-1 { background: #dc2626; }
  .term-cloud {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-top: 12px;
  }
  .term-chip {
    display: inline-block;
    padding: 6px 14px;
    border-radius: 20px;
    font-size: 13px;
    font-weight: 500;
    background: rgba(79,70,229,0.08);
    color: var(--tip-primary, #4f46e5);
    border: 1px solid rgba(79,70,229,0.18);
    transition: transform 0.15s;
  }
  .term-chip:hover { transform: scale(1.05); }
  .placeholder-state {
    text-align: center;
    padding: 60px 20px;
    color: var(--tip-text-secondary, #6b7280);
  }
  .placeholder-state svg {
    width: 64px;
    height: 64px;
    margin-bottom: 16px;
    opacity: 0.4;
  }
  .gau-title {
    font-size: 12px;
    color: var(--tip-text-secondary, #6b7280);
    margin-top: 2px;
  }
  .allowance-rate-value {
    font-size: 20px;
    font-weight: 700;
    color: var(--tip-primary, #4f46e5);
  }
  .diagnostics-table td,
  .diagnostics-table th {
    padding: 6px 12px;
    font-size: 13px;
    vertical-align: top;
    border-bottom: 1px solid #e5e7eb;
  }
  .diagnostics-table th {
    text-align: left;
    font-weight: 600;
    color: var(--tip-text-secondary, #6b7280);
    width: 180px;
  }
  .spinner {
    display: inline-block;
    width: 20px;
    height: 20px;
    border: 2px solid rgba(79,70,229,0.2);
    border-top-color: var(--tip-primary, #4f46e5);
    border-radius: 50%;
    animation: spin 0.7s linear infinite;
    margin-right: 8px;
    vertical-align: middle;
  }
  @keyframes spin { to { transform: rotate(360deg); } }
  .section-label {
    font-size: 13px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: var(--tip-text-secondary, #6b7280);
    margin-bottom: 12px;
  }
</style>
</head>
<body>
<div class='tip-page'>

  <nav class='tip-navbar'>
    <a class='tip-navbar-brand' href='/'>TriangleIP</a>
    <span style="margin-left:auto; font-size:14px; color:var(--tip-text-secondary);">Art Unit Predictor</span>
  </nav>

  <h1 class='tip-page-title'>Art Unit Predictor</h1>
  <p style="color:var(--tip-text-secondary); margin-bottom:24px; max-width:720px;">
    Describe an invention in at least 50 words and the predictor will return the most likely
    USPTO Group Art Units, confidence ratings, allowance rates, and significant terms.
  </p>

  <!-- Input Card -->
  <div class='tip-card' style='margin-bottom:24px;'>
    <div class='section-label'>Invention Description</div>
    <textarea id="inventionText" class="predictor-textarea"
      placeholder="Paste your invention description here (at least 50 words). For example: A gas turbine engine airfoil having a leading edge, a trailing edge, pressure and suction sides extending therebetween. The airfoil includes an internal cooling circuit with serpentine passages configured to receive cooling air from a compressor bleed source. The cooling circuit further includes impingement cooling features near the leading edge and trailing edge film cooling holes along the pressure side for improved thermal management during high-temperature operation..."></textarea>
    <div id="wordCount" class="word-count warning">0 words — minimum 50 required</div>
    <div style="margin-top:16px; display:flex; align-items:center; gap:12px; flex-wrap:wrap;">
      <button id="predictBtn" class="tip-btn tip-btn-primary" onclick="runPrediction()" disabled>
        Predict Art Units
      </button>
      <label style="display:flex; align-items:center; gap:6px; font-size:14px; color:var(--tip-text-secondary); cursor:pointer;">
        <input type="radio" name="predictType" value="gau" checked style="accent-color:var(--tip-primary);"> GAU
      </label>
      <label style="display:flex; align-items:center; gap:6px; font-size:14px; color:var(--tip-text-secondary); cursor:pointer;">
        <input type="radio" name="predictType" value="cpc" style="accent-color:var(--tip-primary);"> CPC
      </label>
    </div>
  </div>

  <!-- Error Card (hidden by default) -->
  <div id="errorCard" class='tip-card' style='display:none; border-left:4px solid #dc2626; margin-bottom:24px;'>
    <div style="display:flex; align-items:center; gap:8px; margin-bottom:8px;">
      <span class="tip-tag tip-tag-error">Error</span>
      <strong style="color:#dc2626;">Prediction Failed</strong>
    </div>
    <p id="errorMessage" style="color:var(--tip-text-secondary); font-size:14px; margin:0;"></p>
  </div>

  <!-- Placeholder State -->
  <div id="placeholderState">
    <div class='tip-card'>
      <div class='placeholder-state'>
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
          <path stroke-linecap="round" stroke-linejoin="round" d="M9.75 3.104v5.714a2.25 2.25 0 0 1-.659 1.591L5 14.5M9.75 3.104c-.251.023-.501.05-.75.082m.75-.082a24.301 24.301 0 0 1 4.5 0m0 0v5.714c0 .597.237 1.17.659 1.591L19.8 15.3M14.25 3.104c.251.023.501.05.75.082M19.8 15.3l-1.57.393A9.065 9.065 0 0 1 12 15a9.065 9.065 0 0 0-6.23.693L5 14.5m14.8.8 1.402 1.402c1.232 1.232.65 3.318-1.067 3.611A48.309 48.309 0 0 1 12 21c-2.773 0-5.491-.235-8.135-.687-1.718-.293-2.3-2.379-1.067-3.61L5 14.5" />
        </svg>
        <p style="font-size:16px; font-weight:600; margin-bottom:4px;">No prediction yet</p>
        <p style="font-size:14px;">Paste an invention description above and click <strong>Predict Art Units</strong> to see results.</p>
      </div>
    </div>
  </div>

  <!-- Results (hidden by default) -->
  <div id="resultsArea" style="display:none;">
    <div class="results-grid">

      <!-- Left Column: Predicted Art Units -->
      <div>
        <div class='tip-card'>
          <div class='section-label'>Predicted Art Units by Confidence</div>
          <div id="ratingResults"></div>
        </div>

        <div class='tip-card' style="margin-top:24px;">
          <div class='section-label'>Allowance Rates</div>
          <div class='tip-table-wrap'>
            <table class='tip-table'>
              <thead>
                <tr>
                  <th>Art Unit</th>
                  <th>Class</th>
                  <th>Allowance Rate</th>
                </tr>
              </thead>
              <tbody id="allowanceTableBody">
              </tbody>
            </table>
          </div>
        </div>
      </div>

      <!-- Right Column: Significant Terms -->
      <div>
        <div class='tip-card'>
          <div class='section-label'>Significant Terms</div>
          <div id="termsCloud" class="term-cloud"></div>
        </div>

        <div class='tip-card' style="margin-top:24px;">
          <div class='section-label'>Art Unit Titles</div>
          <div class='tip-table-wrap'>
            <table class='tip-table'>
              <thead>
                <tr>
                  <th>Art Unit</th>
                  <th>Title</th>
                </tr>
              </thead>
              <tbody id="gauTitlesBody">
              </tbody>
            </table>
          </div>
        </div>
      </div>

    </div>
  </div>

  <!-- Diagnostics Panel -->
  <div class='tip-card' style='margin-top:32px;'>
    <details>
      <summary style="cursor:pointer; font-weight:600; font-size:15px; color:var(--tip-text-secondary);">Diagnostics</summary>
      <div style="margin-top:16px;">
        <table class='diagnostics-table' style="width:100%; border-collapse:collapse;">
          <tr>
            <th>Request</th>
            <td>Art Unit Predictor — paste an invention description (≥50 words), click Predict, and display predicted USPTO group art units ranked by confidence, allowance rates, and significant terms.</td>
          </tr>
          <tr>
            <th>API Call</th>
            <td id="diagApiCall">—</td>
          </tr>
          <tr>
            <th>Input Parameters</th>
            <td id="diagInputParams">—</td>
          </tr>
          <tr>
            <th>Output Parameters</th>
            <td id="diagOutputParams">—</td>
          </tr>
          <tr>
            <th>Field Mapping</th>
            <td id="diagFieldMapping">—</td>
          </tr>
        </table>
      </div>
    </details>
  </div>

</div>

<script>
(function() {
  const textarea = document.getElementById('inventionText');
  const wordCountEl = document.getElementById('wordCount');
  const predictBtn = document.getElementById('predictBtn');

  function countWords(text) {
    return text.trim().split(/\\s+/).filter(w => w.length > 0).length;
  }

  textarea.addEventListener('input', function() {
    const wc = countWords(this.value);
    wordCountEl.textContent = wc + ' words' + (wc < 50 ? ' — minimum 50 required' : ' — ready to predict');
    wordCountEl.className = 'word-count ' + (wc < 50 ? 'warning' : 'ok');
    predictBtn.disabled = wc < 50;
  });

  window.runPrediction = async function() {
    const text = textarea.value.trim();
    if (countWords(text) < 50) return;

    const predictType = document.querySelector('input[name="predictType"]:checked').value;

    // UI: loading state
    predictBtn.disabled = true;
    predictBtn.innerHTML = '<span class="spinner"></span>Predicting...';
    document.getElementById('errorCard').style.display = 'none';
    document.getElementById('placeholderState').style.display = 'none';
    document.getElementById('resultsArea').style.display = 'none';

    // Build multipart form data
    const formData = new FormData();
    formData.append('data_text', text);
    formData.append('type', predictType);

    const apiPath = '/tip-api/v1/predictor/predict';
    const startTime = performance.now();

    try {
      const resp = await fetch(apiPath, {
        method: 'POST',
        body: formData
      });

      const elapsed = Math.round(performance.now() - startTime);
      const json = await resp.json();

      // Update diagnostics — API call
      document.getElementById('diagApiCall').textContent =
        'POST ' + apiPath + ' → ' + resp.status + ' (' + elapsed + 'ms)';

      // Update diagnostics — input params
      document.getElementById('diagInputParams').textContent =
        'data_text: "' + text.substring(0, 80) + '..." (' + countWords(text) + ' words), type: ' + predictType;

      if (!resp.ok || !json.status) {
        throw new Error(json.message || 'API returned status ' + resp.status);
      }

      const data = json.data;

      // Update diagnostics — output params
      const ratingCount = (data.rating || []).length;
      const allowanceCount = (data.allowance || []).length;
      const termCount = (data.significant_terms && data.significant_terms.word_cloud ? data.significant_terms.word_cloud.length : 0);
      const gauTitleCount = Object.keys(data.gau_titles || {}).length;
      document.getElementById('diagOutputParams').textContent =
        'data.rating: ' + ratingCount + ' entries, ' +
        'data.allowance: ' + allowanceCount + ' entries, ' +
        'data.significant_terms.word_cloud: ' + termCount + ' terms, ' +
        'data.gau_titles: ' + gauTitleCount + ' entries';

      // Update diagnostics — field mapping
      document.getElementById('diagFieldMapping').innerHTML =
        '<table class="tip-table" style="font-size:12px;">' +
        '<tr><th style="padding:4px 8px;">Response Path</th><th style="padding:4px 8px;">UI Element</th></tr>' +
        '<tr><td style="padding:4px 8px;">data.rating[].rating</td><td style="padding:4px 8px;">Confidence rating badge</td></tr>' +
        '<tr><td style="padding:4px 8px;">data.rating[].group_art_units</td><td style="padding:4px 8px;">GAU list per rating tier</td></tr>' +
        '<tr><td style="padding:4px 8px;">data.allowance[].group_art</td><td style="padding:4px 8px;">Allowance table — Art Unit</td></tr>' +
        '<tr><td style="padding:4px 8px;">data.allowance[].class</td><td style="padding:4px 8px;">Allowance table — Class</td></tr>' +
        '<tr><td style="padding:4px 8px;">data.allowance[].allowance_rate</td><td style="padding:4px 8px;">Allowance table — Rate</td></tr>' +
        '<tr><td style="padding:4px 8px;">data.significant_terms.word_cloud[].text</td><td style="padding:4px 8px;">Term chip label</td></tr>' +
        '<tr><td style="padding:4px 8px;">data.significant_terms.word_cloud[].weight</td><td style="padding:4px 8px;">Term chip size</td></tr>' +
        '<tr><td style="padding:4px 8px;">data.gau_titles</td><td style="padding:4px 8px;">GAU Titles table</td></tr>' +
        '</table>';

      renderResults(data);

    } catch (err) {
      document.getElementById('errorCard').style.display = 'block';
      document.getElementById('errorMessage').textContent = err.message || 'An unexpected error occurred.';
      document.getElementById('placeholderState').style.display = 'none';
      document.getElementById('resultsArea').style.display = 'none';

      document.getElementById('diagApiCall').textContent = 'POST ' + apiPath + ' → FAILED';
      document.getElementById('diagInputParams').textContent = 'data_text: "' + text.substring(0, 80) + '..." (' + countWords(text) + ' words), type: ' + predictType;
      document.getElementById('diagOutputParams').textContent = 'Error: ' + (err.message || 'Unknown');
      document.getElementById('diagFieldMapping').textContent = '—';
    } finally {
      predictBtn.disabled = false;
      predictBtn.innerHTML = 'Predict Art Units';
      const wc = countWords(textarea.value);
      predictBtn.disabled = wc < 50;
    }
  };

  function renderResults(data) {
    // === Rating tiers ===
    const ratingContainer = document.getElementById('ratingResults');
    ratingContainer.innerHTML = '';

    const ratings = data.rating || [];
    if (ratings.length === 0) {
      ratingContainer.innerHTML = '<p style="color:var(--tip-text-secondary); font-size:14px;">No rating data returned.</p>';
    } else {
      ratings.forEach(function(item) {
        const ratingNum = parseInt(item.rating, 10);
        const gaus = (item.group_art_units || '').split(',').map(function(g) { return g.trim(); }).filter(Boolean);
        const barWidth = (ratingNum / 5) * 100;
        const tagClass = ratingNum >= 4 ? 'tip-tag-success' : ratingNum >= 3 ? 'tip-tag-warning' : 'tip-tag-error';

        const div = document.createElement('div');
        div.style.cssText = 'margin-bottom:20px;';
        div.innerHTML =
          '<div style="display:flex; align-items:center; gap:10px; margin-bottom:6px;">' +
            '<span class="tip-tag ' + tagClass + '">Rating ' + item.rating + '</span>' +
            '<div class="confidence-bar-bg" style="flex:1;">' +
              '<div class="confidence-bar-fill rating-' + ratingNum + '" style="width:' + barWidth + '%;"></div>' +
            '</div>' +
          '</div>' +
          '<div style="display:flex; flex-wrap:wrap; gap:6px;">' +
            gaus.map(function(gau) {
              const title = (data.gau_titles || {})[gau] || '';
              return '<span class="tip-tag tip-tag-default" title="' + title + '">' + gau + (title ? ' — ' + title : '') + '</span>';
            }).join('') +
          '</div>';
        ratingContainer.appendChild(div);
      });
    }

    // === Allowance rates table ===
    const allowanceBody = document.getElementById('allowanceTableBody');
    allowanceBody.innerHTML = '';

    const allowances = data.allowance || [];
    if (allowances.length === 0) {
      allowanceBody.innerHTML = '<tr><td colspan="3" style="color:var(--tip-text-secondary); text-align:center; padding:16px;">No allowance data returned.</td></tr>';
    } else {
      allowances.forEach(function(item) {
        const rate = parseFloat(item.allowance_rate);
        const rateTag = rate >= 70 ? 'tip-tag-success' : rate >= 40 ? 'tip-tag-warning' : 'tip-tag-error';
        const tr = document.createElement('tr');
        tr.innerHTML =
          '<td><strong>' + escapeHtml(item.group_art) + '</strong></td>' +
          '<td>' + escapeHtml(String(item.class)) + '</td>' +
          '<td><span class="tip-tag ' + rateTag + '">' + rate.toFixed(1) + '%</span></td>';
        allowanceBody.appendChild(tr);
      });
    }

    // === Significant terms cloud ===
    const termsCloud = document.getElementById('termsCloud');
    termsCloud.innerHTML = '';

    const wordCloud = (data.significant_terms && data.significant_terms.word_cloud) || [];
    if (wordCloud.length === 0) {
      termsCloud.innerHTML = '<p style="color:var(--tip-text-secondary); font-size:14px;">No significant terms returned.</p>';
    } else {
      // Find max weight for scaling
      const maxWeight = Math.max.apply(null, wordCloud.map(function(t) { return t.weight || 1; }));
      const minWeight = Math.min.apply(null, wordCloud.map(function(t) { return t.weight || 1; }));
      const range = maxWeight - minWeight || 1;

      wordCloud.forEach(function(term) {
        const w = term.weight || 1;
        const scale = 0.8 + ((w - minWeight) / range) * 0.6; // font scale 0.8 to 1.4
        const opacity = 0.6 + ((w - minWeight) / range) * 0.4;
        const chip = document.createElement('span');
        chip.className = 'term-chip';
        chip.style.fontSize = (scale * 14) + 'px';
        chip.style.opacity = opacity;
        chip.textContent = term.text;
        chip.title = 'Weight: ' + w;
        termsCloud.appendChild(chip);
      });
    }

    // === GAU Titles table ===
    const gauTitlesBody = document.getElementById('gauTitlesBody');
    gauTitlesBody.innerHTML = '';

    const gauTitles = data.gau_titles || {};
    const gauKeys = Object.keys(gauTitles);
    if (gauKeys.length === 0) {
      gauTitlesBody.innerHTML = '<tr><td colspan="2" style="color:var(--tip-text-secondary); text-align:center; padding:16px;">No GAU title data returned.</td></tr>';
    } else {
      gauKeys.forEach(function(key) {
        const tr = document.createElement('tr');
        tr.innerHTML =
          '<td><strong>' + escapeHtml(key) + '</strong></td>' +
          '<td>' + escapeHtml(gauTitles[key]) + '</td>';
        gauTitlesBody.appendChild(tr);
      });
    }

    // Show results
    document.getElementById('resultsArea').style.display = 'block';
  }

  function escapeHtml(str) {
    var div = document.createElement('div');
    div.appendChild(document.createTextNode(str));
    return div.innerHTML;
  }
})();
</script>
</body>
</html>"""
    return HttpResponse(html, content_type="text/html")
