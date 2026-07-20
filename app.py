import os
import gradio as gr
import database
import ai_engine
from datetime import datetime

# Initialize Database
database.init_db()

# Custom CSS for Modern Premium UI
CUSTOM_CSS = """
/* Global Container Styling */
.gradio-container {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 50%, #0f172a 100%);
    color: #f8fafc;
    max-width: 1400px !important;
    margin: 0 auto !important;
}

/* Header Banner */
.app-header {
    text-align: center;
    padding: 2.5rem 1rem 1.5rem 1rem;
    background: rgba(30, 41, 59, 0.7);
    backdrop-filter: blur(16px);
    border-radius: 16px;
    border: 1px solid rgba(255, 255, 255, 0.1);
    margin-bottom: 2rem;
    box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.3), 0 10px 10px -5px rgba(0, 0, 0, 0.2);
}

.app-title {
    font-size: 2.5rem;
    font-weight: 800;
    background: linear-gradient(135deg, #38bdf8 0%, #818cf8 50%, #c084fc 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 0.5rem;
    letter-spacing: -0.025em;
}

.app-subtitle {
    color: #94a3b8;
    font-size: 1.1rem;
    font-weight: 400;
}

/* Social Card Preview Styles */
.social-card {
    background: #1e293b;
    border-radius: 16px;
    padding: 1.5rem;
    border: 1px solid #334155;
    box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.3);
    margin-top: 1rem;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.social-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.4);
}

.card-header {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 12px;
}

.avatar-placeholder {
    width: 44px;
    height: 44px;
    border-radius: 50%;
    background: linear-gradient(135deg, #6366f1, #a855f7);
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: bold;
    color: white;
    font-size: 1.1rem;
}

.user-info .user-name {
    font-weight: 700;
    color: #f8fafc;
    font-size: 0.95rem;
    display: flex;
    align-items: center;
    gap: 6px;
}

.user-info .user-handle {
    color: #64748b;
    font-size: 0.85rem;
}

.platform-badge {
    padding: 4px 10px;
    border-radius: 20px;
    font-size: 0.75rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin-left: auto;
}

.badge-instagram { background: rgba(236, 72, 153, 0.2); color: #f472b6; border: 1px solid rgba(236, 72, 153, 0.4); }
.badge-linkedin { background: rgba(59, 130, 246, 0.2); color: #60a5fa; border: 1px solid rgba(59, 130, 246, 0.4); }
.badge-twitter { background: rgba(14, 165, 233, 0.2); color: #38bdf8; border: 1px solid rgba(14, 165, 233, 0.4); }
.badge-tiktok { background: rgba(168, 85, 247, 0.2); color: #c084fc; border: 1px solid rgba(168, 85, 247, 0.4); }
.badge-facebook { background: rgba(37, 99, 235, 0.2); color: #93c5fd; border: 1px solid rgba(37, 99, 235, 0.4); }
.badge-default { background: rgba(100, 116, 139, 0.2); color: #cbd5e1; border: 1px solid rgba(100, 116, 139, 0.4); }

.card-content {
    font-size: 0.95rem;
    line-height: 1.6;
    color: #e2e8f0;
    white-space: pre-wrap;
    margin-bottom: 12px;
}

.card-hashtags {
    color: #38bdf8;
    font-weight: 500;
    font-size: 0.9rem;
    margin-bottom: 12px;
}

.card-image-box {
    background: #0f172a;
    border-radius: 12px;
    padding: 1rem;
    border: 1px dashed #475569;
    text-align: center;
    color: #94a3b8;
    font-size: 0.85rem;
    margin-top: 10px;
}

/* Custom Buttons & Inputs */
button.primary-btn {
    background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%) !important;
    border: none !important;
    color: white !important;
    font-weight: 600 !important;
    border-radius: 10px !important;
    transition: all 0.2s ease !important;
}

button.primary-btn:hover {
    opacity: 0.95 !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 12px rgba(99, 102, 241, 0.4) !important;
}
"""

def build_social_card_html(platform, caption, hashtags, topic):
    badge_class = f"badge-{platform.lower().split()[0].replace('/', '')}"
    if badge_class not in ["badge-instagram", "badge-linkedin", "badge-twitter", "badge-tiktok", "badge-facebook"]:
        badge_class = "badge-default"
        
    initial = platform[0] if platform else "S"
    
    html = f"""
    <div class="social-card">
        <div class="card-header">
            <div class="avatar-placeholder">{initial}</div>
            <div class="user-info">
                <div class="user-name">Your Brand / Creator <span style="color: #38bdf8;">✓</span></div>
                <div class="user-handle">@yourbrand • Just now</div>
            </div>
            <div class="platform-badge {badge_class}">{platform}</div>
        </div>
        <div class="card-content">{caption}</div>
        <div class="card-hashtags">{hashtags}</div>
        <div class="card-image-box">
            🖼️ <strong>Visual Visualizer:</strong> AI Image Recommended for topic <em>"{topic}"</em>
        </div>
    </div>
    """
    return html

# Preset prompt structures
PRESETS = {
    "✨ Product Launch": {
        "topic": "Introducing our revolutionary new AI Productivity Assistant tool",
        "tone": "Promotional",
        "cta": "Click Link"
    },
    "💡 Quick Tip": {
        "topic": "3 common mistakes developers make when building REST APIs and how to fix them",
        "tone": "Educational",
        "cta": "Save"
    },
    "📈 Case Study": {
        "topic": "How we scaled our organic traffic by 300% in 90 days using semantic SEO",
        "tone": "Storytelling",
        "cta": "Engage"
    },
    "🔥 Motivational": {
        "topic": "Why failure is just raw feedback on your journey to building a business",
        "tone": "Inspiring",
        "cta": "Share"
    }
}

# --- Core App Function Handlers ---

def apply_preset(preset_name):
    if preset_name in PRESETS:
        p = PRESETS[preset_name]
        return p["topic"], p["tone"], p["cta"]
    return "", "Professional", "Engage"

def handle_generate_post(topic, platform, tone, audience, use_emojis, cta_type, api_key):
    if not topic or not topic.strip():
        return (
            "⚠️ Please enter a topic or prompt for your post.",
            "",
            "",
            "",
            "",
            "⚠️ Missing topic",
            "<div style='padding: 1rem; color: #f87171;'>Please enter a topic to generate post preview.</div>",
            None
        )
    
    res = ai_engine.generate_post(
        topic=topic.strip(),
        platform=platform,
        tone=tone,
        audience=audience,
        use_emojis=use_emojis,
        cta_type=cta_type,
        api_key=api_key
    )
    
    hooks_str = "\n".join([f"• {h}" for h in res.get("hooks", [])])
    caption = res.get("caption", "")
    hashtags = res.get("hashtags", "")
    cta = res.get("cta", "")
    image_prompt = res.get("image_prompt", "")
    strategy = res.get("strategy_notes", "")
    
    card_html = build_social_card_html(platform, caption, hashtags, topic)
    
    # Pack result dictionary for saving
    post_data = {
        "topic": topic,
        "platform": platform,
        "tone": tone,
        "hook": res.get("selected_hook", ""),
        "caption": caption,
        "hashtags": hashtags,
        "cta": cta,
        "image_prompt": image_prompt
    }
    
    return (
        hooks_str,
        caption,
        hashtags,
        cta,
        image_prompt,
        strategy,
        card_html,
        post_data
    )

def handle_save_post(post_data):
    if not post_data or not isinstance(post_data, dict):
        return "⚠️ No post content generated to save yet!"
    
    post_id = database.save_post(
        topic=post_data.get("topic", "Untitled"),
        platform=post_data.get("platform", "General"),
        tone=post_data.get("tone", "Professional"),
        hook=post_data.get("hook", ""),
        caption=post_data.get("caption", ""),
        hashtags=post_data.get("hashtags", ""),
        cta=post_data.get("cta", ""),
        image_prompt=post_data.get("image_prompt", "")
    )
    
    return f"✅ Post successfully saved to SQLite Library! (Post ID: #{post_id})"

def handle_repurpose(source_text, target_platforms, tone, api_key):
    if not source_text or not source_text.strip():
        return "<div style='padding: 1rem; color: #f87171;'>Please provide text or an article snippet to repurpose.</div>"
    
    if not target_platforms:
        target_platforms = ["LinkedIn", "Twitter / X", "Instagram"]
        
    results = ai_engine.repurpose_content(source_text.strip(), target_platforms, tone, api_key)
    
    html_out = "<div style='display: flex; flex-direction: column; gap: 1rem;'>"
    for plat, pdata in results.items():
        html_out += build_social_card_html(
            platform=plat,
            caption=f"🎯 Hook: {pdata.get('hook', '')}\n\n{pdata.get('caption', '')}",
            hashtags=pdata.get("hashtags", ""),
            topic="Repurposed Content"
        )
    html_out += "</div>"
    return html_out

def handle_generate_lab(topic, platform, api_key):
    if not topic or not topic.strip():
        return "Please enter a topic", "", "", ""
    
    res = ai_engine.generate_hooks_and_hashtags(topic.strip(), platform, count=5, api_key=api_key)
    hooks_fmt = "\n".join([f"{i+1}. {h}" for i, h in enumerate(res.get("hooks", []))])
    
    return (
        hooks_fmt,
        res.get("reach_hashtags", ""),
        res.get("niche_hashtags", ""),
        res.get("trending_hashtags", "")
    )

def load_history(search_query="", platform_filter="All", favorites_only=False):
    posts = database.get_posts(search_query, platform_filter, favorites_only)
    if not posts:
        return "<div style='padding: 2rem; text-align: center; color: #94a3b8;'>No saved posts found matching criteria.</div>"
    
    html = "<div style='display: flex; flex-direction: column; gap: 1.5rem;'>"
    for p in posts:
        fav_icon = "⭐ Favorited" if p['is_favorite'] else "☆ Mark Favorite"
        fav_btn_color = "#eab308" if p['is_favorite'] else "#94a3b8"
        
        html += f"""
        <div style="background: #1e293b; border-radius: 12px; padding: 1.25rem; border: 1px solid #334155;">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
                <span style="font-weight: 700; color: #38bdf8; font-size: 1.1rem;">#{p['id']} - {p['topic']}</span>
                <span style="background: #334155; color: #cbd5e1; padding: 3px 8px; border-radius: 6px; font-size: 0.8rem;">{p['platform']} • {p['tone']}</span>
            </div>
            <div style="color: #94a3b8; font-size: 0.8rem; margin-bottom: 12px;">Saved on {p['created_at']}</div>
            
            <div style="background: #0f172a; padding: 1rem; border-radius: 8px; font-size: 0.95rem; color: #e2e8f0; white-space: pre-wrap; margin-bottom: 10px;">
{p['caption']}
            </div>
            
            <div style="color: #38bdf8; font-size: 0.85rem; margin-bottom: 8px;">{p['hashtags']}</div>
            {f'<div style="color: #a855f7; font-size: 0.85rem;"><strong>CTA:</strong> {p["cta"]}</div>' if p['cta'] else ''}
            {f'<div style="color: #64748b; font-size: 0.8rem; margin-top: 4px;"><strong>AI Image Prompt:</strong> {p["image_prompt"]}</div>' if p['image_prompt'] else ''}
        </div>
        """
    html += "</div>"
    return html

def export_csv_action():
    filepath = database.export_to_csv()
    return f"✅ Database exported successfully to: {os.path.basename(filepath)}"

def check_api_status(api_key):
    is_valid, msg = ai_engine.test_gemini_key(api_key)
    color = "#22c55e" if is_valid else "#f59e0b"
    return f"<div style='padding: 10px 16px; background: rgba(30,41,59,0.9); border-radius: 8px; border: 1px solid {color}; color: {color}; font-weight: 600;'>{msg}</div>"


# --- Gradio Interface Layout ---

with gr.Blocks(title="Social Media Post & Caption Generator", css=CUSTOM_CSS, theme=gr.themes.Soft(primary_hue="indigo", dark_mode=True)) as demo:
    
    # Header Banner
    with gr.Column(elem_classes=["app-header"]):
        gr.Markdown("<div class='app-title'>✨ Social Media Post & Caption Generator</div>")
        gr.Markdown("<div class='app-subtitle'>AI-Powered Copywriting, Viral Hooks, Strategic Hashtags & Social Preview Cards</div>")
    
    # Global state for generated post data
    current_post_state = gr.State(value=None)
    
    with gr.Tabs():
        
        # --- TAB 1: POST GENERATOR ---
        with gr.TabItem("🚀 Post & Caption Generator"):
            with gr.Row():
                # Left Column: Controls
                with gr.Column(scale=5):
                    gr.Markdown("### 📝 Post Parameters")
                    
                    with gr.Row():
                        preset_btn1 = gr.Button("✨ Product Launch", size="sm")
                        preset_btn2 = gr.Button("💡 Quick Tip", size="sm")
                        preset_btn3 = gr.Button("📈 Case Study", size="sm")
                        preset_btn4 = gr.Button("🔥 Motivational", size="sm")
                    
                    topic_input = gr.Textbox(
                        label="Post Topic / Core Message",
                        placeholder="e.g. 5 essential tips for remote software developers to maintain work-life balance...",
                        lines=3
                    )
                    
                    with gr.Row():
                        platform_select = gr.Dropdown(
                            label="Target Platform",
                            choices=["Instagram", "LinkedIn", "Twitter / X", "TikTok", "Facebook", "Threads", "Pinterest"],
                            value="Instagram"
                        )
                        tone_select = gr.Dropdown(
                            label="Tone of Voice",
                            choices=["Professional", "Witty/Humorous", "Inspiring", "Educational", "Promotional", "Storytelling", "Bold & Energetic"],
                            value="Professional"
                        )
                    
                    with gr.Row():
                        audience_input = gr.Textbox(
                            label="Target Audience",
                            value="General Professional Audience",
                            placeholder="e.g. Startup founders, Gen Z, Tech enthusiasts..."
                        )
                        cta_select = gr.Dropdown(
                            label="Call to Action Type",
                            choices=["Engage", "Save", "Share", "Click Link"],
                            value="Engage"
                        )
                        
                    use_emojis_check = gr.Checkbox(label="Include Emojis Strategically", value=True)
                    
                    api_key_input_gen = gr.Textbox(
                        label="Gemini API Key (Optional - Smart Demo Mode used if empty)",
                        placeholder="AIzaSy...",
                        type="password"
                    )
                    
                    generate_btn = gr.Button("⚡ Generate Social Media Post", elem_classes=["primary-btn"], size="lg")
                    save_btn = gr.Button("💾 Save Post to SQLite Library", size="md")
                    save_status_output = gr.Markdown("")

                # Right Column: Output & Social Preview
                with gr.Column(scale=7):
                    gr.Markdown("### 📱 Live Preview & Generated Outputs")
                    
                    card_preview_html = gr.HTML(
                        value="<div style='padding: 2rem; text-align: center; color: #64748b; background: #1e293b; border-radius: 12px;'>Fill in details on the left and click 'Generate Social Media Post' to see live preview.</div>"
                    )
                    
                    with gr.Accordion("🎯 Alternative Hooks Options", open=False):
                        hooks_output = gr.Textbox(label="Hook Variations", lines=4)
                        
                    caption_output = gr.Textbox(label="Main Caption Copy (Ready to Copy)", lines=6, show_copy_button=True)
                    hashtags_output = gr.Textbox(label="Strategic Hashtags", lines=2, show_copy_button=True)
                    
                    with gr.Row():
                        cta_output = gr.Textbox(label="Call to Action", lines=1)
                        strategy_output = gr.Textbox(label="Platform Strategy Note", lines=1)
                        
                    image_prompt_output = gr.Textbox(label="🎨 Recommended AI Image Generation Prompt", lines=2, show_copy_button=True)

        # --- TAB 2: CONTENT REPURPOSER ---
        with gr.TabItem("🔄 Content Repurposer"):
            gr.Markdown("### 🔄 Transform Long-Form Text into Multi-Platform Social Media Posts")
            gr.Markdown("Paste a blog post, article excerpt, newsletter, or transcript below to automatically convert it into optimized posts.")
            
            with gr.Row():
                with gr.Column(scale=5):
                    repurpose_input = gr.Textbox(
                        label="Source Content (Blog / Article / Video Transcript)",
                        placeholder="Paste article text here...",
                        lines=10
                    )
                    platforms_check = gr.CheckboxGroup(
                        label="Target Platforms",
                        choices=["LinkedIn", "Twitter / X", "Instagram", "Facebook", "TikTok"],
                        value=["LinkedIn", "Twitter / X", "Instagram"]
                    )
                    repurpose_tone = gr.Dropdown(
                        label="Target Tone",
                        choices=["Professional", "Conversational", "Educational", "Inspiring"],
                        value="Professional"
                    )
                    api_key_input_rep = gr.Textbox(label="Gemini API Key (Optional)", type="password")
                    repurpose_btn = gr.Button("🔄 Repurpose Into Multi-Platform Posts", elem_classes=["primary-btn"], size="lg")
                
                with gr.Column(scale=7):
                    repurpose_output_html = gr.HTML(
                        value="<div style='padding: 2rem; text-align: center; color: #64748b;'>Repurposed platform cards will appear here.</div>"
                    )

        # --- TAB 3: HOOK & HASHTAG LAB ---
        with gr.TabItem("🎣 Hook & Hashtag Lab"):
            gr.Markdown("### 🎣 Viral Hooks & Categorized Hashtag Engine")
            
            with gr.Row():
                with gr.Column(scale=5):
                    lab_topic = gr.Textbox(label="Topic or Niche", placeholder="e.g. Remote Work Productivity, SaaS Marketing...", lines=2)
                    lab_platform = gr.Dropdown(label="Platform", choices=["Instagram", "LinkedIn", "Twitter / X", "TikTok"], value="Instagram")
                    api_key_input_lab = gr.Textbox(label="Gemini API Key (Optional)", type="password")
                    lab_btn = gr.Button("✨ Generate Viral Hooks & Hashtags", elem_classes=["primary-btn"])
                    
                with gr.Column(scale=7):
                    lab_hooks_out = gr.Textbox(label="⚡ 5 High-Converting Hook Formulas", lines=6, show_copy_button=True)
                    lab_reach_out = gr.Textbox(label="🌐 High-Reach Hashtags (Broad)", lines=2, show_copy_button=True)
                    lab_niche_out = gr.Textbox(label="🎯 Niche & Targeted Hashtags", lines=2, show_copy_button=True)
                    lab_trend_out = gr.Textbox(label="🔥 Trending Hashtags", lines=2, show_copy_button=True)

        # --- TAB 4: SAVED LIBRARY & HISTORY ---
        with gr.TabItem("📚 Saved Posts & History"):
            gr.Markdown("### 📚 Saved Social Media Post Library (SQLite Database)")
            
            with gr.Row():
                search_input = gr.Textbox(label="Search Keywords", placeholder="Filter by topic or keyword...", scale=4)
                platform_filter = gr.Dropdown(label="Filter Platform", choices=["All", "Instagram", "LinkedIn", "Twitter / X", "TikTok", "Facebook", "Threads"], value="All", scale=2)
                fav_filter = gr.Checkbox(label="Favorites Only", value=False, scale=2)
                refresh_history_btn = gr.Button("🔍 Search & Refresh", scale=2)
                export_btn = gr.Button("📥 Export CSV", scale=2)

            export_status = gr.Markdown("")
            history_display_html = gr.HTML()

        # --- TAB 5: SETTINGS & API CONFIG ---
        with gr.TabItem("⚙️ Settings & API Config"):
            gr.Markdown("### ⚙️ Gemini API Configuration & Database Status")
            
            with gr.Row():
                with gr.Column():
                    api_key_setting = gr.Textbox(
                        label="Google Gemini API Key",
                        placeholder="Enter API key...",
                        value=os.getenv("GEMINI_API_KEY", ""),
                        type="password"
                    )
                    test_key_btn = gr.Button("🔌 Test API Connection", elem_classes=["primary-btn"])
                    status_badge = gr.HTML(value=check_api_status(os.getenv("GEMINI_API_KEY", "")))
                
                with gr.Column():
                    gr.Markdown("#### 📊 System Stats")
                    db_stats_html = gr.HTML(
                        value=f"""
                        <div style="background: #1e293b; padding: 1.5rem; border-radius: 12px; border: 1px solid #334155;">
                            <p style="margin: 0; color: #94a3b8;">Database File: <code>social_media.db</code></p>
                            <p style="margin: 8px 0; color: #38bdf8; font-weight: 600;">Status: Active & Connected</p>
                        </div>
                        """
                    )

    # --- Event Bindings ---
    
    # Preset handlers
    preset_btn1.click(fn=lambda: apply_preset("✨ Product Launch"), outputs=[topic_input, tone_select, cta_select])
    preset_btn2.click(fn=lambda: apply_preset("💡 Quick Tip"), outputs=[topic_input, tone_select, cta_select])
    preset_btn3.click(fn=lambda: apply_preset("📈 Case Study"), outputs=[topic_input, tone_select, cta_select])
    preset_btn4.click(fn=lambda: apply_preset("🔥 Motivational"), outputs=[topic_input, tone_select, cta_select])

    # Post generation click
    generate_btn.click(
        fn=handle_generate_post,
        inputs=[topic_input, platform_select, tone_select, audience_input, use_emojis_check, cta_select, api_key_input_gen],
        outputs=[hooks_output, caption_output, hashtags_output, cta_output, image_prompt_output, strategy_output, card_preview_html, current_post_state]
    )
    
    # Save post click
    save_btn.click(
        fn=handle_save_post,
        inputs=[current_post_state],
        outputs=[save_status_output]
    )

    # Repurpose click
    repurpose_btn.click(
        fn=handle_repurpose,
        inputs=[repurpose_input, platforms_check, repurpose_tone, api_key_input_rep],
        outputs=[repurpose_output_html]
    )

    # Hook & Hashtag lab click
    lab_btn.click(
        fn=handle_generate_lab,
        inputs=[lab_topic, lab_platform, api_key_input_lab],
        outputs=[lab_hooks_out, lab_reach_out, lab_niche_out, lab_trend_out]
    )

    # History refresh & filter
    refresh_history_btn.click(
        fn=load_history,
        inputs=[search_input, platform_filter, fav_filter],
        outputs=[history_display_html]
    )
    
    demo.load(
        fn=load_history,
        inputs=[search_input, platform_filter, fav_filter],
        outputs=[history_display_html]
    )

    # Export CSV click
    export_btn.click(
        fn=export_csv_action,
        outputs=[export_status]
    )

    # API test connection click
    test_key_btn.click(
        fn=check_api_status,
        inputs=[api_key_setting],
        outputs=[status_badge]
    )

if __name__ == "__main__":
    demo.launch(server_name="127.0.0.1", server_port=7861, share=False)
