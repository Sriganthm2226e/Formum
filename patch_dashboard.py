"""
Patches templates/dashboard.html to add:
  1. YouTube Performance & Revenue panel
  2. Revenue Wallet panel
  3. Disclaimer footer
  4. JS for both panels
Run once: python patch_dashboard.py
"""
import re, os

BASE = os.path.dirname(os.path.abspath(__file__))
TMPL = os.path.join(BASE, 'templates', 'dashboard.html')

html = open(TMPL, encoding='utf-8').read()

# ── 1. Inject extra CSS into <style> block ─────────────────────────────────
EXTRA_CSS = """
        /* ── YouTube Panel ── */
        .yt-badge{display:inline-flex;align-items:center;gap:6px;font-size:.75rem;font-weight:700;
            padding:4px 10px;border-radius:20px;letter-spacing:1px;}
        .yt-badge.live{background:rgba(255,0,0,.15);color:#ff4444;border:1px solid rgba(255,0,0,.3);}
        .yt-badge.demo{background:rgba(255,215,0,.12);color:#ffd700;border:1px solid rgba(255,215,0,.3);}
        .yt-badge.off{background:rgba(148,163,184,.1);color:#94a3b8;border:1px solid rgba(148,163,184,.2);}
        .yt-stat-grid{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:14px 0;}
        .yt-stat{background:rgba(255,255,255,.03);border:1px solid rgba(255,255,255,.06);
            border-radius:14px;padding:10px 12px;text-align:center;}
        .yt-stat .val{font-size:1.15rem;font-weight:800;color:#fff;}
        .yt-stat .lbl{font-size:.68rem;color:#94a3b8;text-transform:uppercase;margin-top:3px;}
        .eng-ring{width:72px;height:72px;border-radius:50%;border:3px solid #ff4444;
            display:flex;flex-direction:column;align-items:center;justify-content:center;
            box-shadow:0 0 18px rgba(255,68,68,.3);flex-shrink:0;}
        .cpm-row{display:flex;align-items:center;gap:10px;margin-top:12px;}
        .cpm-input{background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.1);
            border-radius:10px;color:#fff;padding:6px 10px;width:80px;font-size:.9rem;font-weight:700;}
        .yt-rev-est{font-size:1.6rem;font-weight:800;color:#ff4444;
            text-shadow:0 0 20px rgba(255,68,68,.4);}
        .connect-form{display:none;flex-direction:column;gap:8px;margin-top:12px;}
        .connect-form input{background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.1);
            border-radius:10px;color:#fff;padding:8px 12px;font-size:.85rem;width:100%;}
        .btn-yt{padding:8px 16px;border-radius:10px;border:none;cursor:pointer;font-weight:700;
            font-size:.85rem;transition:all .3s;}
        .btn-yt.primary{background:#ff0000;color:#fff;}
        .btn-yt.primary:hover{background:#cc0000;box-shadow:0 0 15px rgba(255,0,0,.4);}
        .btn-yt.ghost{background:rgba(255,255,255,.06);color:#94a3b8;border:1px solid rgba(255,255,255,.1);}
        /* ── Wallet Panel ── */
        .wallet-balance{font-size:2.4rem;font-weight:800;color:#ffd700;
            text-shadow:0 0 25px rgba(255,215,0,.4);line-height:1;}
        .wallet-row{display:flex;justify-content:space-between;align-items:center;
            padding:8px 0;border-bottom:1px solid rgba(255,255,255,.05);}
        .tx-list{max-height:160px;overflow-y:auto;margin-top:10px;}
        .tx-item{display:flex;justify-content:space-between;align-items:center;
            padding:7px 0;border-bottom:1px solid rgba(255,255,255,.04);font-size:.82rem;}
        .tx-item .tx-id{color:#94a3b8;font-size:.72rem;}
        .tx-item .tx-amt.pos{color:#10b981;}
        .tx-item .tx-amt.neg{color:#ef4444;}
        .btn-wallet{padding:9px 18px;border-radius:12px;border:none;cursor:pointer;
            font-weight:700;font-size:.85rem;transition:all .3s;width:100%;margin-top:8px;}
        .btn-wallet.withdraw{background:linear-gradient(135deg,#ffd700,#f59e0b);color:#000;}
        .btn-wallet.withdraw:hover{box-shadow:0 0 20px rgba(255,215,0,.4);}
        .btn-wallet.add{background:rgba(16,185,129,.15);color:#10b981;
            border:1px solid rgba(16,185,129,.3);}
        .auto-toggle{display:flex;align-items:center;gap:8px;margin-top:10px;font-size:.82rem;color:#94a3b8;}
        .toggle-sw{width:36px;height:20px;background:rgba(255,255,255,.1);border-radius:10px;
            position:relative;cursor:pointer;transition:.3s;}
        .toggle-sw.on{background:#10b981;}
        .toggle-sw::after{content:'';position:absolute;top:3px;left:3px;width:14px;height:14px;
            background:#fff;border-radius:50%;transition:.3s;}
        .toggle-sw.on::after{left:19px;}
        /* ── Disclaimer ── */
        .disclaimer{grid-column:1/-1;text-align:center;font-size:.75rem;color:#475569;
            padding:12px;border-top:1px solid rgba(255,255,255,.04);}
"""

# Insert before closing </style>
html = html.replace('    </style>', EXTRA_CSS + '\n    </style>', 1)

# ── 2. New panels HTML — inserted before </div> that closes .dashboard-container ──
NEW_PANELS = """
        <!-- ═══════════════════════════════════════════════════════════════
             YOUTUBE PERFORMANCE PANEL
        ════════════════════════════════════════════════════════════════ -->
        <section style="grid-column:1/-1;display:grid;grid-template-columns:1fr 1fr;gap:24px;">

          <!-- YouTube Performance Card -->
          <div class="card" id="yt-panel">
            <div class="grid-overlay"></div>
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:18px;z-index:2;position:relative;">
              <div style="display:flex;align-items:center;gap:12px;">
                <div style="width:38px;height:38px;background:linear-gradient(135deg,#ff0000,#cc0000);
                     border-radius:10px;display:flex;align-items:center;justify-content:center;
                     box-shadow:0 0 20px rgba(255,0,0,.4);font-size:18px;">▶</div>
                <div>
                  <div style="font-size:.7rem;color:#94a3b8;letter-spacing:2px;text-transform:uppercase;">YouTube Channel</div>
                  <div id="yt-channel-name" style="font-size:1rem;font-weight:700;color:#fff;">@sriganthlegend438</div>
                </div>
              </div>
              <div style="display:flex;align-items:center;gap:8px;">
                <span id="yt-status-badge" class="yt-badge off">● DISCONNECTED</span>
                <button class="btn-yt ghost" id="yt-toggle-form-btn" onclick="toggleYtForm()">Connect</button>
              </div>
            </div>

            <!-- Connect Form -->
            <div class="connect-form" id="yt-connect-form">
              <input id="yt-api-key" type="password" placeholder="YouTube Data API v3 Key (leave blank for Demo Mode)">
              <input id="yt-channel-id" type="text" placeholder="Channel ID (e.g. UCxxxxxx) — blank = Demo Mode">
              <div style="display:flex;gap:8px;">
                <button class="btn-yt primary" onclick="connectYouTube()">▶ Connect / Demo Mode</button>
                <button class="btn-yt ghost" onclick="disconnectYouTube()">Disconnect</button>
              </div>
            </div>

            <!-- Stats Grid -->
            <div class="yt-stat-grid" id="yt-stats-grid" style="z-index:2;position:relative;">
              <div class="yt-stat"><div class="val" id="yt-subs">--</div><div class="lbl">Subscribers</div></div>
              <div class="yt-stat"><div class="val" id="yt-views-total">--</div><div class="lbl">Total Views</div></div>
              <div class="yt-stat"><div class="val" id="yt-views-24h">--</div><div class="lbl">Views 24h</div></div>
              <div class="yt-stat"><div class="val" id="yt-watch-time">--</div><div class="lbl">Watch Hours</div></div>
              <div class="yt-stat"><div class="val" id="yt-likes">--</div><div class="lbl">Likes 24h</div></div>
              <div class="yt-stat"><div class="val" id="yt-comments">--</div><div class="lbl">Comments 24h</div></div>
            </div>

            <!-- Engagement Score + Revenue -->
            <div style="display:flex;align-items:center;gap:18px;margin-top:14px;z-index:2;position:relative;">
              <div class="eng-ring">
                <span id="yt-eng-score" style="font-size:1.3rem;font-weight:800;color:#ff4444;">--</span>
                <span style="font-size:.6rem;color:#94a3b8;">SCORE</span>
              </div>
              <div style="flex:1;">
                <div style="font-size:.75rem;color:#94a3b8;text-transform:uppercase;letter-spacing:1px;">Est. Revenue (24h)</div>
                <div id="yt-rev-est" class="yt-rev-est">$--</div>
                <div class="cpm-row">
                  <span style="font-size:.78rem;color:#94a3b8;">CPM $</span>
                  <input class="cpm-input" id="yt-cpm" type="number" value="4.00" min="0.5" max="50" step="0.5" onchange="refreshYtMetrics()">
                  <span style="font-size:.72rem;color:#475569;">per 1K views</span>
                </div>
              </div>
            </div>

            <a href="https://www.youtube.com/@sriganthlegend438" target="_blank"
               style="display:inline-flex;align-items:center;gap:6px;margin-top:14px;font-size:.78rem;
                      color:#ff4444;text-decoration:none;z-index:2;position:relative;">
              <span>▶</span> Open Channel: youtube.com/@sriganthlegend438
            </a>
          </div>

          <!-- Revenue Wallet Card -->
          <div class="card" id="wallet-panel">
            <div class="grid-overlay"></div>
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:18px;z-index:2;position:relative;">
              <div style="display:flex;align-items:center;gap:12px;">
                <div style="width:38px;height:38px;background:linear-gradient(135deg,#ffd700,#f59e0b);
                     border-radius:10px;display:flex;align-items:center;justify-content:center;
                     font-size:18px;color:#000;">💰</div>
                <div>
                  <div style="font-size:.7rem;color:#94a3b8;letter-spacing:2px;text-transform:uppercase;">Revenue Wallet</div>
                  <div style="font-size:.85rem;font-weight:600;color:#ffd700;">Sriganth Legend</div>
                </div>
              </div>
              <div style="font-size:.72rem;color:#475569;text-align:right;">
                <div>API KEY</div>
                <div style="color:#94a3b8;font-family:monospace;">WALLET-DEMO-KEY-2024</div>
              </div>
            </div>

            <!-- Balance -->
            <div style="z-index:2;position:relative;">
              <div style="font-size:.75rem;color:#94a3b8;text-transform:uppercase;letter-spacing:2px;margin-bottom:4px;">Total Balance</div>
              <div id="wallet-balance" class="wallet-balance">$0.00</div>
              <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:14px;">
                <div style="background:rgba(16,185,129,.08);border:1px solid rgba(16,185,129,.2);border-radius:12px;padding:10px;">
                  <div style="font-size:.7rem;color:#94a3b8;">Daily Earnings</div>
                  <div id="wallet-daily" style="font-size:1.1rem;font-weight:800;color:#10b981;">$0.00</div>
                </div>
                <div style="background:rgba(245,158,11,.08);border:1px solid rgba(245,158,11,.2);border-radius:12px;padding:10px;">
                  <div style="font-size:.7rem;color:#94a3b8;">Pending Payouts</div>
                  <div id="wallet-pending" style="font-size:1.1rem;font-weight:800;color:#f59e0b;">$0.00</div>
                </div>
              </div>

              <!-- Buttons -->
              <button class="btn-wallet withdraw" onclick="doWithdraw()">⬇ Withdraw All</button>
              <button class="btn-wallet add" onclick="addYtRevenueToWallet()">+ Add YouTube Revenue to Wallet</button>

              <!-- Auto-withdraw toggle -->
              <div class="auto-toggle">
                <div class="toggle-sw" id="auto-toggle" onclick="toggleAutoWithdraw()"></div>
                <span>Auto-withdraw above $<span id="auto-threshold">500</span></span>
              </div>

              <!-- Transaction List -->
              <div style="margin-top:14px;">
                <div style="font-size:.75rem;color:#94a3b8;text-transform:uppercase;letter-spacing:1px;margin-bottom:6px;">Recent Transactions</div>
                <div class="tx-list" id="tx-list">
                  <div style="color:#475569;font-size:.82rem;text-align:center;padding:20px;">No transactions yet</div>
                </div>
              </div>
            </div>
          </div>
        </section>

        <!-- Disclaimer Footer -->
        <div class="disclaimer">
          ⚠️ All revenue values are estimates and for demonstration purposes only. Not financial advice.
          &nbsp;|&nbsp; YouTube metrics in Demo Mode use simulated data.
          &nbsp;|&nbsp; Channel: <a href="https://www.youtube.com/@sriganthlegend438" target="_blank" style="color:#ff4444;">@sriganthlegend438</a>
        </div>
"""

# Insert before the closing </div> of .dashboard-container
html = html.replace('    </div>\n\n    <script>', NEW_PANELS + '\n    </div>\n\n    <script>', 1)

# ── 3. Inject YouTube + Wallet JavaScript before </script> ─────────────────
YT_WALLET_JS = """
        // ═══════════════════════════════════════════════════════════════
        // YOUTUBE INTEGRATION
        // ═══════════════════════════════════════════════════════════════
        let ytConnected = false;
        let ytDemoMode = true;
        let ytRefreshTimer = null;

        function fmt(n) {
            if (n >= 1e6) return (n/1e6).toFixed(2)+'M';
            if (n >= 1e3) return (n/1e3).toFixed(1)+'K';
            return n.toLocaleString();
        }

        function toggleYtForm() {
            const f = document.getElementById('yt-connect-form');
            f.style.display = f.style.display === 'flex' ? 'none' : 'flex';
        }

        async function connectYouTube() {
            const apiKey = document.getElementById('yt-api-key').value.trim();
            const channelId = document.getElementById('yt-channel-id').value.trim();
            try {
                const r = await fetch('/api/youtube/connect', {
                    method:'POST', headers:{'Content-Type':'application/json'},
                    body: JSON.stringify({api_key: apiKey, channel_id: channelId})
                });
                const d = await r.json();
                ytConnected = true;
                ytDemoMode = d.demo_mode;
                document.getElementById('yt-channel-name').textContent =
                    (d.channel_name || 'Sriganth Legend') + (d.demo_mode ? ' [DEMO]' : '');
                updateYtBadge();
                document.getElementById('yt-connect-form').style.display = 'none';
                refreshYtMetrics();
                if (ytRefreshTimer) clearInterval(ytRefreshTimer);
                ytRefreshTimer = setInterval(refreshYtMetrics, 30000);
            } catch(e) { console.error(e); }
        }

        async function disconnectYouTube() {
            await fetch('/api/youtube/connect', {
                method:'POST', headers:{'Content-Type':'application/json'},
                body: JSON.stringify({action:'disconnect'})
            });
            ytConnected = false; ytDemoMode = true;
            if (ytRefreshTimer) clearInterval(ytRefreshTimer);
            updateYtBadge();
            ['yt-subs','yt-views-total','yt-views-24h','yt-watch-time','yt-likes','yt-comments']
                .forEach(id => document.getElementById(id).textContent = '--');
            document.getElementById('yt-eng-score').textContent = '--';
            document.getElementById('yt-rev-est').textContent = '$--';
            document.getElementById('yt-connect-form').style.display = 'none';
        }

        function updateYtBadge() {
            const b = document.getElementById('yt-status-badge');
            if (!ytConnected) { b.className='yt-badge off'; b.textContent='● DISCONNECTED'; return; }
            if (ytDemoMode)   { b.className='yt-badge demo'; b.textContent='★ DEMO MODE'; }
            else              { b.className='yt-badge live'; b.textContent='● LIVE'; }
        }

        async function refreshYtMetrics() {
            if (!ytConnected) return;
            const cpm = parseFloat(document.getElementById('yt-cpm').value) || 4.0;
            try {
                const r = await fetch('/api/youtube/metrics?cpm=' + cpm);
                const d = await r.json();
                if (!d.connected) return;
                const m = d.metrics;
                document.getElementById('yt-subs').textContent        = fmt(m.subscribers);
                document.getElementById('yt-views-total').textContent = fmt(m.total_views);
                document.getElementById('yt-views-24h').textContent   = fmt(m.views_24h);
                document.getElementById('yt-watch-time').textContent  = fmt(m.watch_time_hours)+'h';
                document.getElementById('yt-likes').textContent       = fmt(m.likes_24h);
                document.getElementById('yt-comments').textContent    = fmt(m.comments_24h);
                document.getElementById('yt-eng-score').textContent   = d.engagement_score;
                animateWalletVal('yt-rev-est', d.estimated_revenue, '$');
            } catch(e) { console.error(e); }
        }

        // Auto-connect in Demo Mode on page load
        window.addEventListener('load', () => {
            fetch('/api/youtube/connect', {
                method:'POST', headers:{'Content-Type':'application/json'},
                body: JSON.stringify({api_key:'', channel_id:''})
            }).then(r=>r.json()).then(d=>{
                ytConnected=true; ytDemoMode=d.demo_mode;
                document.getElementById('yt-channel-name').textContent =
                    (d.channel_name||'Sriganth Legend') + ' [DEMO]';
                updateYtBadge();
                refreshYtMetrics();
                ytRefreshTimer = setInterval(refreshYtMetrics, 30000);
            });
            loadWallet();
        });

        // ═══════════════════════════════════════════════════════════════
        // WALLET INTEGRATION
        // ═══════════════════════════════════════════════════════════════
        let autoWithdrawEnabled = false;

        function animateWalletVal(id, value, prefix='$') {
            const el = document.getElementById(id);
            const start = parseFloat(el.textContent.replace(/[^0-9.]/g,'')) || 0;
            const dur = 600; let t0 = null;
            const step = t => {
                if (!t0) t0 = t;
                const p = Math.min((t-t0)/dur, 1);
                el.textContent = prefix + (start + p*(value-start)).toFixed(2);
                if (p < 1) requestAnimationFrame(step);
            };
            requestAnimationFrame(step);
        }

        async function loadWallet() {
            try {
                const r = await fetch('/api/wallet/status');
                const d = await r.json();
                animateWalletVal('wallet-balance', d.balance);
                animateWalletVal('wallet-daily', d.daily_earnings);
                animateWalletVal('wallet-pending', d.pending_payouts);
                autoWithdrawEnabled = d.auto_withdraw_enabled;
                document.getElementById('auto-threshold').textContent = d.auto_withdraw_threshold;
                const tog = document.getElementById('auto-toggle');
                tog.className = 'toggle-sw' + (autoWithdrawEnabled ? ' on' : '');
                renderTxList(d.transactions);
            } catch(e) { console.error(e); }
        }

        function renderTxList(txs) {
            const el = document.getElementById('tx-list');
            if (!txs || txs.length === 0) {
                el.innerHTML = '<div style="color:#475569;font-size:.82rem;text-align:center;padding:20px;">No transactions yet</div>';
                return;
            }
            el.innerHTML = txs.map(tx => {
                const pos = tx.amount >= 0;
                const ts = new Date(tx.timestamp).toLocaleTimeString();
                return `<div class="tx-item">
                    <div>
                        <div style="color:#fff;font-weight:600;">${tx.source}</div>
                        <div class="tx-id">${tx.id} · ${ts}</div>
                    </div>
                    <div class="tx-amt ${pos?'pos':'neg'}">${pos?'+':''}$${Math.abs(tx.amount).toFixed(2)}</div>
                </div>`;
            }).join('');
        }

        async function doWithdraw() {
            try {
                const r = await fetch('/api/wallet/withdraw', {
                    method:'POST', headers:{'Content-Type':'application/json'},
                    body: JSON.stringify({wallet_address:'sriganthlegend438-wallet'})
                });
                const d = await r.json();
                if (d.error) { alert(d.error); return; }
                animateWalletVal('wallet-balance', d.balance);
                loadWallet();
            } catch(e) { console.error(e); }
        }

        async function addYtRevenueToWallet() {
            const revText = document.getElementById('yt-rev-est').textContent;
            const amount = parseFloat(revText.replace(/[^0-9.]/g,''));
            if (!amount || amount <= 0) { alert('Connect YouTube first to get a revenue estimate.'); return; }
            try {
                const r = await fetch('/api/wallet/add-revenue', {
                    method:'POST', headers:{'Content-Type':'application/json'},
                    body: JSON.stringify({amount: amount, source:'YouTube (@sriganthlegend438)'})
                });
                const d = await r.json();
                animateWalletVal('wallet-balance', d.balance);
                animateWalletVal('wallet-daily', d.daily_earnings);
                loadWallet();
            } catch(e) { console.error(e); }
        }

        async function toggleAutoWithdraw() {
            autoWithdrawEnabled = !autoWithdrawEnabled;
            const tog = document.getElementById('auto-toggle');
            tog.className = 'toggle-sw' + (autoWithdrawEnabled ? ' on' : '');
            await fetch('/api/wallet/settings', {
                method:'POST', headers:{'Content-Type':'application/json'},
                body: JSON.stringify({auto_withdraw_enabled: autoWithdrawEnabled})
            });
        }

        // Also add YouTube revenue to wallet after each prediction
        const _origPerformPrediction = performPrediction;
        // Hook: after prediction, add campaign revenue to wallet silently
        async function performPredictionWithWallet() {
            await _origPerformPrediction();
            // We'll let the user manually add via button — no auto-add on prediction
        }
"""

html = html.replace('        performPrediction();\n    </script>', 
                    '        performPrediction();\n' + YT_WALLET_JS + '\n    </script>')

open(TMPL, 'w', encoding='utf-8').write(html)
print("✅ Dashboard patched successfully!")
print(f"   New size: {len(html)} bytes, {html.count(chr(10))} lines")
