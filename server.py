import http.server
import socketserver
import urllib.parse
import json
import os
import database
import ai_engine

PORT = 7860
database.init_db()

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Social Media Post & Caption Generator</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700;800&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg-color: #0f172a;
            --card-bg: #1e293b;
            --accent: #6366f1;
            --accent-gradient: linear-gradient(135deg, #38bdf8 0%, #818cf8 50%, #c084fc 100%);
            --text-main: #f8fafc;
            --text-muted: #94a3b8;
            --border-color: #334155;
        }

        * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Inter', sans-serif; }
        body { background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 50%, #0f172a 100%); color: var(--text-main); min-height: 100vh; padding: 2rem 1rem; }

        .container { max-width: 1200px; margin: 0 auto; }

        header { text-align: center; margin-bottom: 2.5rem; background: rgba(30, 41, 59, 0.7); backdrop-filter: blur(12px); padding: 2rem; border-radius: 16px; border: 1px solid var(--border-color); }
        h1 { font-size: 2.5rem; font-weight: 800; background: var(--accent-gradient); -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin-bottom: 0.5rem; }
        p.subtitle { color: var(--text-muted); font-size: 1.1rem; }

        .tabs { display: flex; gap: 10px; margin-bottom: 1.5rem; border-bottom: 2px solid var(--border-color); padding-bottom: 8px; }
        .tab-btn { background: none; border: none; color: var(--text-muted); font-size: 1rem; font-weight: 600; padding: 10px 20px; cursor: pointer; border-radius: 8px; transition: all 0.2s; }
        .tab-btn.active, .tab-btn:hover { color: #fff; background: rgba(99, 102, 241, 0.2); }

        .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 2rem; }
        @media (max-width: 900px) { .grid { grid-template-columns: 1fr; } }

        .card { background: var(--card-bg); border-radius: 16px; padding: 1.5rem; border: 1px solid var(--border-color); box-shadow: 0 10px 25px -5px rgba(0,0,0,0.3); }

        .form-group { margin-bottom: 1.2rem; }
        label { display: block; font-size: 0.9rem; font-weight: 600; color: #cbd5e1; margin-bottom: 6px; }
        input[type="text"], select, textarea { width: 100%; background: #0f172a; border: 1px solid var(--border-color); color: #fff; padding: 12px; border-radius: 8px; font-size: 0.95rem; outline: none; }
        input[type="text"]:focus, select:focus, textarea:focus { border-color: #818cf8; }

        .btn-primary { width: 100%; background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%); color: #fff; border: none; padding: 14px; border-radius: 10px; font-weight: 700; font-size: 1rem; cursor: pointer; transition: transform 0.2s, opacity 0.2s; margin-top: 10px; }
        .btn-primary:hover { opacity: 0.95; transform: translateY(-1px); }

        .social-card-preview { background: #1e293b; border-radius: 14px; padding: 1.25rem; border: 1px solid #475569; margin-top: 1rem; }
        .card-header { display: flex; align-items: center; gap: 12px; margin-bottom: 12px; }
        .avatar { width: 40px; height: 40px; border-radius: 50%; background: linear-gradient(135deg, #6366f1, #a855f7); display: flex; align-items: center; justify-content: center; font-weight: bold; }
        .platform-badge { margin-left: auto; background: rgba(56, 189, 248, 0.2); color: #38bdf8; padding: 4px 10px; border-radius: 20px; font-size: 0.75rem; font-weight: 700; }
        .card-content { white-space: pre-wrap; font-size: 0.95rem; line-height: 1.6; margin-bottom: 10px; }
        .card-hashtags { color: #38bdf8; font-size: 0.9rem; }

        .copy-btn { background: #334155; color: #fff; border: none; padding: 6px 12px; border-radius: 6px; font-size: 0.8rem; cursor: pointer; float: right; }
        .copy-btn:hover { background: #475569; }

        .history-item { background: #0f172a; padding: 1rem; border-radius: 10px; margin-bottom: 1rem; border: 1px solid var(--border-color); }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>✨ Social Media Post & Caption Generator</h1>
            <p class="subtitle">AI-Powered Copywriting, Viral Hooks, Strategic Hashtags & Social Preview Cards</p>
        </header>

        <div class="grid">
            <!-- Left Panel: Inputs -->
            <div class="card">
                <h2 style="margin-bottom: 1rem; font-size: 1.3rem;">🚀 Create Post</h2>
                <form id="postForm">
                    <div class="form-group">
                        <label>Post Topic / Prompt</label>
                        <textarea id="topic" rows="3" placeholder="e.g. 5 essential tips for remote developers..." required></textarea>
                    </div>

                    <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px;">
                        <div class="form-group">
                            <label>Target Platform</label>
                            <select id="platform">
                                <option>Instagram</option>
                                <option>LinkedIn</option>
                                <option>Twitter / X</option>
                                <option>TikTok</option>
                                <option>Facebook</option>
                                <option>Threads</option>
                            </select>
                        </div>
                        <div class="form-group">
                            <label>Tone of Voice</label>
                            <select id="tone">
                                <option>Professional</option>
                                <option>Witty/Humorous</option>
                                <option>Inspiring</option>
                                <option>Educational</option>
                                <option>Promotional</option>
                                <option>Storytelling</option>
                            </select>
                        </div>
                    </div>

                    <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px;">
                        <div class="form-group">
                            <label>Target Audience</label>
                            <input type="text" id="audience" value="General Professional Audience">
                        </div>
                        <div class="form-group">
                            <label>Call to Action</label>
                            <select id="cta">
                                <option>Engage</option>
                                <option>Save</option>
                                <option>Share</option>
                                <option>Click Link</option>
                            </select>
                        </div>
                    </div>

                    <div class="form-group">
                        <label>Gemini API Key (Optional)</label>
                        <input type="password" id="apiKey" placeholder="Leave empty for Smart Demo mode">
                    </div>

                    <button type="submit" class="btn-primary" id="genBtn">⚡ Generate Social Post</button>
                </form>
            </div>

            <!-- Right Panel: Outputs & Social Card Preview -->
            <div class="card">
                <h2 style="margin-bottom: 1rem; font-size: 1.3rem;">📱 Live Social Card Preview</h2>
                
                <div id="previewCard" class="social-card-preview">
                    <div class="card-header">
                        <div class="avatar" id="avatarIcon">I</div>
                        <div>
                            <div style="font-weight: 700;" id="brandName">Your Brand ✓</div>
                            <div style="font-size: 0.8rem; color: #64748b;">@yourbrand • Just now</div>
                        </div>
                        <div class="platform-badge" id="badgePlatform">Instagram</div>
                    </div>
                    <div class="card-content" id="captionOut">Click 'Generate Social Post' on the left to create copy.</div>
                    <div class="card-hashtags" id="hashtagsOut">#socialmedia #marketing</div>
                </div>

                <div style="margin-top: 1.5rem;">
                    <label>🎨 AI Image Generation Prompt <button class="copy-btn" onclick="copyText('imagePromptOut')">Copy</button></label>
                    <textarea id="imagePromptOut" rows="2" readonly></textarea>
                </div>

                <div style="margin-top: 1rem; display: flex; gap: 10px;">
                    <button class="btn-primary" style="background: #22c55e;" onclick="saveCurrentPost()">💾 Save to Library</button>
                </div>
                <div id="statusMsg" style="margin-top: 10px; color: #38bdf8; font-size: 0.9rem;"></div>
            </div>
        </div>

        <!-- Saved History Section -->
        <div class="card" style="margin-top: 2rem;">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem;">
                <h2>📚 Saved Library & History</h2>
                <button class="copy-btn" onclick="loadHistory()">🔄 Refresh History</button>
            </div>
            <div id="historyList">Loading history...</div>
        </div>
    </div>

    <script>
        let currentPost = null;

        document.getElementById('postForm').addEventListener('submit', async (e) => {
            e.preventDefault();
            const btn = document.getElementById('genBtn');
            btn.innerText = "⏳ Generating Post...";
            btn.disabled = true;

            const payload = {
                topic: document.getElementById('topic').value,
                platform: document.getElementById('platform').value,
                tone: document.getElementById('tone').value,
                audience: document.getElementById('audience').value,
                cta: document.getElementById('cta').value,
                api_key: document.getElementById('apiKey').value
            };

            try {
                const res = await fetch('/api/generate', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(payload)
                });
                const data = await res.json();
                currentPost = data;
                
                document.getElementById('captionOut').innerText = data.caption;
                document.getElementById('hashtagsOut').innerText = data.hashtags;
                document.getElementById('imagePromptOut').value = data.image_prompt;
                document.getElementById('badgePlatform').innerText = data.platform;
                document.getElementById('avatarIcon').innerText = data.platform[0];
                document.getElementById('statusMsg').innerText = "✨ Generated successfully!";
            } catch (err) {
                alert("Error generating post: " + err.message);
            } finally {
                btn.innerText = "⚡ Generate Social Post";
                btn.disabled = false;
            }
        });

        async function saveCurrentPost() {
            if (!currentPost) {
                alert("Please generate a post first!");
                return;
            }
            const res = await fetch('/api/save', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(currentPost)
            });
            const data = await res.json();
            document.getElementById('statusMsg').innerText = "✅ Saved to SQLite database! Post ID #" + data.id;
            loadHistory();
        }

        async function loadHistory() {
            const res = await fetch('/api/history');
            const posts = await res.json();
            const container = document.getElementById('historyList');
            if (posts.length === 0) {
                container.innerHTML = "<p style='color:#94a3b8;'>No posts saved in history yet.</p>";
                return;
            }
            container.innerHTML = posts.map(p => `
                <div class="history-item">
                    <div style="display:flex; justify-content:space-between; margin-bottom:6px;">
                        <strong style="color:#38bdf8;">#${p.id} - ${p.topic}</strong>
                        <span style="color:#94a3b8; font-size:0.85rem;">${p.platform} • ${p.created_at}</span>
                    </div>
                    <div style="white-space:pre-wrap; font-size:0.9rem; margin-bottom:6px;">${p.caption}</div>
                    <div style="color:#38bdf8; font-size:0.85rem;">${p.hashtags}</div>
                </div>
            `).join('');
        }

        function copyText(id) {
            const el = document.getElementById(id);
            navigator.clipboard.writeText(el.value || el.innerText);
            alert("Copied to clipboard!");
        }

        loadHistory();
    </script>
</body>
</html>
"""

class RequestHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            self.send_response(200)
            self.send_header("Content-type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(HTML_TEMPLATE.encode("utf-8"))
        elif self.path == "/api/history":
            posts = database.get_posts()
            self.send_response(200)
            self.send_header("Content-type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(posts).encode("utf-8"))
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length)
        data = json.loads(body.decode("utf-8")) if body else {}

        if self.path == "/api/generate":
            result = ai_engine.generate_post(
                topic=data.get("topic", ""),
                platform=data.get("platform", "Instagram"),
                tone=data.get("tone", "Professional"),
                audience=data.get("audience", "General Public"),
                use_emojis=True,
                cta_type=data.get("cta", "Engage"),
                api_key=data.get("api_key", None)
            )
            result["topic"] = data.get("topic")
            result["platform"] = data.get("platform")
            result["tone"] = data.get("tone")
            self.send_response(200)
            self.send_header("Content-type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(result).encode("utf-8"))
        elif self.path == "/api/save":
            post_id = database.save_post(
                topic=data.get("topic", "Untitled"),
                platform=data.get("platform", "General"),
                tone=data.get("tone", "Professional"),
                hook=data.get("selected_hook", ""),
                caption=data.get("caption", ""),
                hashtags=data.get("hashtags", ""),
                cta=data.get("cta", ""),
                image_prompt=data.get("image_prompt", "")
            )
            self.send_response(200)
            self.send_header("Content-type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "success", "id": post_id}).encode("utf-8"))
        else:
            self.send_response(404)
            self.end_headers()

if __name__ == "__main__":
    print(f"Starting Social Media Post Generator Server on http://localhost:{PORT}")
    with socketserver.TCPServer(("127.0.0.1", PORT), RequestHandler) as httpd:
        httpd.serve_forever()
