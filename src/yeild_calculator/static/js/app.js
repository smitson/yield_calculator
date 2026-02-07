/* ============================================================
   YieldVision Pro — Frontend Application
   ============================================================ */

(function () {
  'use strict';

  /* --- Loading messages ----------------------------------- */
  const LOADING_MESSAGES = [
    'Querying UK Police API...',
    'Checking Environment Agency flood data...',
    'Fetching EPC energy ratings...',
    'Searching DLUHC planning records...',
    'Querying HM Land Registry...',
    'Checking broadband availability...',
    'Searching Rightmove listings...',
    'Fetching Zoopla rental estimates...',
    'Calculating viability score...',
  ];

  /* --- DOM refs ------------------------------------------- */
  const form = document.getElementById('assess-form');
  const reportArea = document.getElementById('report-area');
  const overlay = document.getElementById('loading-overlay');
  const loadingText = document.getElementById('loading-text');
  const assessBtn = document.getElementById('assess-btn');

  /* --- Loading animation ---------------------------------- */
  let loadingInterval = null;

  function showLoading() {
    overlay.classList.add('active');
    let idx = 0;
    loadingText.textContent = LOADING_MESSAGES[0];
    loadingInterval = setInterval(function () {
      idx = (idx + 1) % LOADING_MESSAGES.length;
      loadingText.textContent = LOADING_MESSAGES[idx];
    }, 1800);
  }

  function hideLoading() {
    overlay.classList.remove('active');
    if (loadingInterval) clearInterval(loadingInterval);
  }

  /* --- Format helpers ------------------------------------- */
  function fmt(n) {
    if (n == null) return '—';
    return Number(n).toLocaleString('en-GB');
  }

  function fmtGBP(n) {
    if (n == null) return '—';
    return '\u00A3' + Number(n).toLocaleString('en-GB', { maximumFractionDigits: 0 });
  }

  function fmtPct(n) {
    if (n == null) return '—';
    return Number(n).toFixed(1) + '%';
  }

  function scoreClass(score) {
    if (score >= 7) return 'good';
    if (score >= 4) return 'medium';
    return 'poor';
  }

  function escapeHtml(str) {
    var div = document.createElement('div');
    div.appendChild(document.createTextNode(str));
    return div.innerHTML;
  }

  /* --- Score bar component -------------------------------- */
  function renderScoreBar(label, score, max) {
    max = max || 10;
    if (score == null) return '';
    var pct = Math.min((score / max) * 100, 100);
    var cls = scoreClass(score);
    return '<div class="score-bar-container">' +
      '<div class="score-bar-header">' +
        '<span class="score-bar-label">' + escapeHtml(label) + '</span>' +
        '<span class="score-bar-value">' + Number(score).toFixed(1) + '/' + max + '</span>' +
      '</div>' +
      '<div class="score-bar-track">' +
        '<div class="score-bar-fill ' + cls + '" style="width:' + pct + '%"></div>' +
      '</div>' +
    '</div>';
  }

  /* --- Data accordion ------------------------------------- */
  function renderAccordion(title, data) {
    if (!data) return '';
    return '<div class="data-accordion">' +
      '<button class="data-accordion-header" onclick="this.parentElement.classList.toggle(\'open\')">' +
        '<span>' + escapeHtml(title) + '</span>' +
        '<svg class="data-accordion-chevron" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path d="M6 9l6 6 6-6"/></svg>' +
      '</button>' +
      '<div class="data-accordion-body">' +
        '<pre class="json-display">' + escapeHtml(JSON.stringify(data, null, 2)) + '</pre>' +
      '</div>' +
    '</div>';
  }

  /* --- Render full report --------------------------------- */
  function renderReport(r) {
    var scores = r.scores || {};
    var market = r.market_comparison || {};
    var risks = r.risks || [];
    var opps = r.opportunities || [];

    var html = '';

    /* Verdict banner */
    html += '<div class="verdict-banner ' + (r.verdict || 'hold') + ' mb-8">';
    html += '<div class="verdict-score">' + (r.viability_score != null ? r.viability_score.toFixed(0) : '—') + '</div>';
    html += '<div class="verdict-label">' + escapeHtml((r.verdict || 'N/A').replace(/_/g, ' ')) + '</div>';
    html += '<div class="verdict-summary">' + escapeHtml(r.summary || '') + '</div>';
    html += '</div>';

    /* Scores */
    html += '<div class="card mb-8"><h2 style="font-size:var(--fs-xl);font-weight:var(--fw-bold);margin-bottom:var(--sp-6);">Detailed Scores</h2>';
    html += '<div class="scores-grid">';
    html += '<div class="card">' + renderScoreBar('Yield Attractiveness', scores.yield_score) + '</div>';
    html += '<div class="card">' + renderScoreBar('Safety (low crime)', scores.crime_score) + '</div>';
    html += '<div class="card">' + renderScoreBar('Flood Safety', scores.flood_risk_score) + '</div>';
    html += '<div class="card">' + renderScoreBar('Energy Efficiency (EPC)', scores.epc_score) + '</div>';
    html += '<div class="card">' + renderScoreBar('Broadband Quality', scores.broadband_score) + '</div>';
    html += '<div class="card">' + renderScoreBar('Planning Activity', scores.planning_activity_score) + '</div>';
    html += '<div class="card">' + renderScoreBar('Price Growth Trend', scores.price_growth_score) + '</div>';
    html += '</div></div>';

    /* Market comparison */
    html += '<div class="card mb-8"><h2 style="font-size:var(--fs-xl);font-weight:var(--fw-bold);margin-bottom:var(--sp-6);">Market Comparison</h2>';
    html += '<div class="market-grid">';
    html += '<div class="market-stat"><div class="market-stat-value">' + fmtGBP(market.average_sale_price) + '</div><div class="market-stat-label">Avg. Sale Price (Rightmove)</div></div>';
    html += '<div class="market-stat"><div class="market-stat-value">' + fmtGBP(market.average_monthly_rent) + '</div><div class="market-stat-label">Avg. Monthly Rent</div></div>';
    html += '<div class="market-stat"><div class="market-stat-value">' + fmtPct(market.rightmove_yield_estimate) + '</div><div class="market-stat-label">Rightmove Yield Est.</div></div>';
    html += '<div class="market-stat"><div class="market-stat-value">' + fmtPct(market.zoopla_yield_estimate) + '</div><div class="market-stat-label">Zoopla Yield Est.</div></div>';
    html += '<div class="market-stat"><div class="market-stat-value">' + fmtGBP(market.land_registry_avg_price) + '</div><div class="market-stat-label">Land Registry Avg.</div></div>';

    var posLabel = (market.price_vs_market || 'N/A').replace(/_/g, ' ');
    var posBadge = 'badge-info';
    if (market.price_vs_market === 'below_market') posBadge = 'badge-success';
    else if (market.price_vs_market === 'above_market') posBadge = 'badge-danger';
    html += '<div class="market-stat"><div class="market-stat-value"><span class="badge ' + posBadge + '" style="font-size:var(--fs-sm)">' + escapeHtml(posLabel) + '</span></div><div class="market-stat-label">Price vs Market</div></div>';
    html += '</div></div>';

    /* Risks */
    if (risks.length > 0) {
      html += '<div class="card mb-8"><h2 style="font-size:var(--fs-xl);font-weight:var(--fw-bold);margin-bottom:var(--sp-6);color:var(--c-danger);">Risks Identified</h2>';
      html += '<div class="risk-list">';
      for (var i = 0; i < risks.length; i++) {
        var rsk = risks[i];
        var riskCls = rsk.severity === 'high' ? '' : ' medium-risk';
        html += '<div class="risk-item' + riskCls + '">';
        html += '<div class="risk-severity">' + (rsk.severity === 'high' ? '!' : '~') + '</div>';
        html += '<div><strong>' + escapeHtml(rsk.category.replace(/_/g, ' ')) + '</strong> <span class="badge badge-' + (rsk.severity === 'high' ? 'danger' : 'warning') + '">' + escapeHtml(rsk.severity) + '</span>';
        html += '<br>' + escapeHtml(rsk.description);
        html += '<br><small style="color:var(--c-text-3)">Source: ' + escapeHtml(rsk.data_source) + '</small></div>';
        html += '</div>';
      }
      html += '</div></div>';
    }

    /* Opportunities */
    if (opps.length > 0) {
      html += '<div class="card mb-8"><h2 style="font-size:var(--fs-xl);font-weight:var(--fw-bold);margin-bottom:var(--sp-6);color:var(--c-success);">Opportunities</h2>';
      html += '<div class="opp-list">';
      for (var j = 0; j < opps.length; j++) {
        var opp = opps[j];
        var oppCls = opp.impact === 'high' ? '' : ' medium-opp';
        html += '<div class="opp-item' + oppCls + '">';
        html += '<div class="opp-impact">' + (opp.impact === 'high' ? '+' : '~') + '</div>';
        html += '<div><strong>' + escapeHtml(opp.category.replace(/_/g, ' ')) + '</strong> <span class="badge badge-' + (opp.impact === 'high' ? 'success' : 'info') + '">' + escapeHtml(opp.impact) + '</span>';
        html += '<br>' + escapeHtml(opp.description);
        html += '<br><small style="color:var(--c-text-3)">Source: ' + escapeHtml(opp.data_source) + '</small></div>';
        html += '</div>';
      }
      html += '</div></div>';
    }

    /* Raw data accordions */
    html += '<div class="card mb-8"><h2 style="font-size:var(--fs-xl);font-weight:var(--fw-bold);margin-bottom:var(--sp-6);">Raw Data from Sources</h2>';
    html += renderAccordion('UK Police Crime Data', r.crime_data);
    html += renderAccordion('Environment Agency Flood Risk', r.flood_data);
    html += renderAccordion('MHCLG EPC Energy Performance', r.epc_data);
    html += renderAccordion('DLUHC Planning Applications', r.planning_data);
    html += renderAccordion('HM Land Registry Price Paid', r.land_registry_data);
    html += renderAccordion('ThinkBroadband / Ofcom', r.broadband_data);
    html += renderAccordion('Rightmove Market Data', r.rightmove_data);
    html += renderAccordion('Zoopla Yield Estimates', r.zoopla_data);
    html += '</div>';

    /* New assessment button */
    html += '<div class="text-center mb-8">';
    html += '<button class="btn btn-secondary btn-lg" onclick="document.getElementById(\'report-area\').style.display=\'none\';document.getElementById(\'assess-card\').style.display=\'block\';window.scrollTo({top:0,behavior:\'smooth\'});">Run Another Assessment</button>';
    html += '</div>';

    return html;
  }

  /* --- Form submission ------------------------------------ */
  if (form) {
    form.addEventListener('submit', function (e) {
      e.preventDefault();

      var postcode = document.getElementById('postcode').value.trim();
      var purchase_price = parseFloat(document.getElementById('purchase_price').value);
      var property_type = document.getElementById('property_type').value;
      var bedrooms = parseInt(document.getElementById('bedrooms').value, 10);
      var monthly_rent_estimate = document.getElementById('monthly_rent_estimate').value;
      var refurbishment_cost = document.getElementById('refurbishment_cost').value;

      if (!postcode || !purchase_price || purchase_price <= 0) {
        alert('Please enter a valid postcode and purchase price.');
        return;
      }

      var payload = {
        postcode: postcode,
        purchase_price: purchase_price,
        property_type: property_type,
        bedrooms: bedrooms,
        refurbishment_cost: parseFloat(refurbishment_cost) || 0,
      };

      if (monthly_rent_estimate && parseFloat(monthly_rent_estimate) > 0) {
        payload.monthly_rent_estimate = parseFloat(monthly_rent_estimate);
      }

      assessBtn.disabled = true;
      showLoading();

      fetch('/api/viability/assess', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      })
        .then(function (res) {
          if (!res.ok) {
            return res.json().then(function (err) {
              throw new Error(err.error || 'Request failed');
            });
          }
          return res.json();
        })
        .then(function (data) {
          hideLoading();
          assessBtn.disabled = false;
          reportArea.innerHTML = renderReport(data);
          reportArea.style.display = 'block';
          document.getElementById('assess-card').style.display = 'none';
          reportArea.scrollIntoView({ behavior: 'smooth' });
        })
        .catch(function (err) {
          hideLoading();
          assessBtn.disabled = false;
          alert('Error: ' + err.message);
        });
    });
  }
})();
