import os
import json
import re
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# Platform formatting rules
PLATFORM_RULES = {
    "Instagram": "Include visual hooks, line breaks with bullet points or emojis, engaging storytelling, 10-15 strategic hashtags, and a clear call to action (e.g., 'Save this for later' or 'Link in bio').",
    "LinkedIn": "Professional tone, strong opening hook without fluff, bold bullet points, insightful analysis, 3-5 professional hashtags, and ask a thought-provoking question at the end.",
    "Twitter / X": "Concise, punchy, under 280 characters (or a 3-tweet thread format), 2-3 trending hashtags, high impact hook.",
    "TikTok": "Snappy, energetic, conversational caption, short duration hook script, viral hashtags, strong trend callout.",
    "Facebook": "Friendly, community-oriented, interactive question, clean layout, moderate emoji use, clear link/engagement prompt.",
    "Threads": "Casual, authentic, conversational, short & spicy, invite opinions.",
    "Pinterest": "Keyword-rich description, clear benefit-driven summary, actionable DIY/guide vibe, search-optimized tags."
}

def get_effective_api_key(passed_key=None):
    if passed_key and passed_key.strip():
        return passed_key.strip()
    return os.getenv("GEMINI_API_KEY", "").strip()

def _call_gemini_api(prompt, api_key=None):
    key = get_effective_api_key(api_key)
    if not key:
        return None
    
    # Try latest google-genai SDK first
    try:
        from google import genai
        client = genai.Client(api_key=key)
        # Try gemini-2.5-flash or gemini-1.5-flash
        for model_name in ["gemini-2.5-flash", "gemini-1.5-flash", "gemini-pro"]:
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt
                )
                if response and response.text:
                    return response.text
            except Exception as e:
                continue
    except ImportError:
        pass

    # Try legacy google.generativeai SDK as fallback
    try:
        import google.generativeai as genai_legacy
        genai_legacy.configure(api_key=key)
        for model_name in ["gemini-1.5-flash", "gemini-1.5-pro", "gemini-pro"]:
            try:
                model = genai_legacy.GenerativeModel(model_name)
                response = model.generate_content(prompt)
                if response and response.text:
                    return response.text
            except Exception as e:
                continue
    except ImportError:
        pass

    return None

def test_gemini_key(api_key=None):
    key = get_effective_api_key(api_key)
    if not key:
        return False, "No Gemini API key provided. Operating in Smart Demo Mode."
    
    res = _call_gemini_api("Hello! Respond with 'OK' if you are active.", key)
    if res:
        return True, "Gemini API Connection Successful! (Active Model Connected)"
    else:
        return False, "Failed to connect to Gemini API. Please check your API key."

def parse_json_response(raw_text):
    if not raw_text:
        return None
    try:
        # Clean markdown codeblocks if present
        clean_text = re.sub(r"```json\s*", "", raw_text)
        clean_text = re.sub(r"```\s*$", "", clean_text).strip()
        return json.loads(clean_text)
    except Exception:
        return None

def generate_post(topic, platform="Instagram", tone="Professional", audience="General Public", use_emojis=True, cta_type="Engage", api_key=None):
    platform_rule = PLATFORM_RULES.get(platform, "Create an engaging post for social media.")
    
    system_prompt = f"""
You are an expert Social Media Strategist & Content Creator.
Create a complete social media post package for the topic: "{topic}".

Parameters:
- Target Platform: {platform}
- Desired Tone: {tone}
- Target Audience: {audience}
- Emojis Allowed: {"Yes, use relevant emojis strategically" if use_emojis else "No, keep it text-only"}
- Call to Action Type: {cta_type}
- Guidelines for {platform}: {platform_rule}

You MUST return your output strictly in JSON format with the following exact keys:
{{
    "hooks": ["Hook option 1 (curiosity)", "Hook option 2 (bold statement)", "Hook option 3 (question)"],
    "selected_hook": "The best overall hook among the three",
    "caption": "The main post caption content, formatted perfectly for {platform}",
    "hashtags": "#tag1 #tag2 #tag3 #tag4 #tag5 #tag6 #tag7 #tag8",
    "cta": "Clear call to action string",
    "image_prompt": "Detailed AI image generation prompt (Midjourney/Imagen style) to accompany this post",
    "strategy_notes": "A quick 1-2 sentence tip on why this post will perform well on {platform}"
}}
Return ONLY valid JSON.
"""

    raw_response = _call_gemini_api(system_prompt, api_key)
    parsed = parse_json_response(raw_response)
    
    if parsed and "caption" in parsed:
        return parsed
    
    # Fallback Smart Demo Mode generator if API key is not configured or fails
    return _generate_demo_post(topic, platform, tone, audience, use_emojis, cta_type)

def _generate_demo_post(topic, platform, tone, audience, use_emojis, cta_type):
    emoji_prefix = "🚀 " if use_emojis else ""
    fire_emoji = "🔥 " if use_emojis else ""
    point_emoji = "👉 " if use_emojis else "- "
    
    hooks = [
        f"Stop scrolling! Here is the truth about {topic} nobody is talking about.",
        f"3 game-changing secrets to master {topic} in 2026 {fire_emoji}",
        f"Are you struggling with {topic}? Here is your step-by-step roadmap."
    ]
    
    selected_hook = hooks[0]
    
    caption_body = f"""{selected_hook}

{topic.capitalize()} is evolving faster than ever, and if you're aiming for {audience}, you need to stay ahead of the curve.

Here are 3 key principles you need to keep in mind:

{point_emoji}Principle 1: Consistency beats intensity every single time.
{point_emoji}Principle 2: Focus on creating value before asking for engagement.
{point_emoji}Principle 3: Adapt your messaging specifically for {platform} users.

{emoji_prefix}Whether you are just getting started or scaling up, mastering {topic} will set you apart from 99% of your competitors.

What's your take on this? Let's discuss in the comments below!"""

    if platform == "Twitter / X":
        caption_body = f"🧵 {topic.capitalize()}: The ultimate playbook for {audience}.\n\n1/ {hooks[1]}\n\n2/ Focus on consistent value delivery.\n\n3/ Share & Bookmark if helpful!"

    formatted_topic_tag = re.sub(r'[^a-zA-Z0-9]', '', topic).lower()
    hashtags = f"#{formatted_topic_tag} #SocialMediaMarketing #{platform.replace(' ', '').replace('/', '')} #ContentStrategy #{tone.lower()} #DigitalGrowth #TipsAndTricks"
    
    cta_map = {
        "Engage": f"💬 Leave your thoughts in the comments below!",
        "Save": f"📌 Save this post so you don't lose it!",
        "Share": f"🔁 Share this with someone who needs to hear it!",
        "Click Link": f"🔗 Click the link in bio for full details!"
    }
    
    return {
        "hooks": hooks,
        "selected_hook": selected_hook,
        "caption": caption_body,
        "hashtags": hashtags,
        "cta": cta_map.get(cta_type, "Drop your thoughts below!"),
        "image_prompt": f"A vibrant modern digital illustration representing {topic}, sleek 3D isometric graphics, studio lighting, highly detailed, photorealistic render for {platform} feed.",
        "strategy_notes": f"Designed with a strong hook to boost 3-second retention on {platform}. Optimized for {tone.lower()} audience response."
    }

def repurpose_content(source_text, target_platforms=["LinkedIn", "Twitter / X", "Instagram"], tone="Professional", api_key=None):
    prompt = f"""
You are an expert social media content repurposer.
Repurpose the following long-form text into engaging posts tailored for each of these platforms: {', '.join(target_platforms)}.
Tone: {tone}

Source Text:
\"\"\"
{source_text[:3000]}
\"\"\"

Return your response strictly in JSON format mapping each platform name to its post dictionary:
{{
    "LinkedIn": {{
        "hook": "Strong professional hook",
        "caption": "In-depth LinkedIn post layout with bullet points",
        "hashtags": "#tag1 #tag2 #tag3"
    }},
    "Twitter / X": {{
        "hook": "Punchy tweet hook",
        "caption": "Tweet thread or standalone high-impact tweet",
        "hashtags": "#tag1 #tag2"
    }},
    "Instagram": {{
        "hook": "Visual caption hook",
        "caption": "Instagram caption with emojis and carousel slide structure",
        "hashtags": "#tag1 #tag2 #tag3 #tag4 #tag5"
    }}
}}
Return ONLY valid JSON.
"""
    raw_response = _call_gemini_api(prompt, api_key)
    parsed = parse_json_response(raw_response)
    if parsed:
        return parsed
    
    # Fallback repurposer
    results = {}
    snippet = source_text[:200] if source_text else "Repurposed insight"
    for plat in target_platforms:
        results[plat] = {
            "hook": f"Key takeaway on {plat}: {snippet[:50]}...",
            "caption": f"💡 Essential Summary for {plat}:\n\n{source_text[:400]}\n\n✨ Takeaway: Always adapt your strategy to your audience!",
            "hashtags": f"#ContentRepurposing #{plat.replace(' ', '').replace('/', '')} #Productivity #Insights"
        }
    return results

def generate_hooks_and_hashtags(topic, platform="Instagram", count=5, api_key=None):
    prompt = f"""
Generate {count} viral high-converting hooks and categorized hashtags for the topic "{topic}" on {platform}.

Return strictly in JSON format:
{{
    "hooks": ["Hook 1", "Hook 2", "Hook 3", "Hook 4", "Hook 5"],
    "reach_hashtags": "#broad1 #broad2 #broad3",
    "niche_hashtags": "#niche1 #niche2 #niche3",
    "trending_hashtags": "#trend1 #trend2 #trend3"
}}
"""
    raw_response = _call_gemini_api(prompt, api_key)
    parsed = parse_json_response(raw_response)
    if parsed and "hooks" in parsed:
        return parsed
    
    clean_topic = re.sub(r'[^a-zA-Z0-9]', '', topic).lower()
    return {
        "hooks": [
            f"The #1 mistake people make when it comes to {topic}.",
            f"Here is why {topic} will change everything for you this year.",
            f"Unpopular opinion about {topic} that needs to be said.",
            f"How to master {topic} in under 5 minutes a day.",
            f"If I had to restart learning {topic} from scratch, here is what I'd do."
        ],
        "reach_hashtags": f"#{clean_topic} #marketing #business #growth #success",
        "niche_hashtags": f"#{clean_topic}tips #{clean_topic}hacks #{clean_topic}101 #{clean_topic}strategy",
        "trending_hashtags": "#viral2026 #explorepage #trendingtopic #futureofwork"
    }

if __name__ == "__main__":
    print("Testing AI Engine...")
    post = generate_post("Artificial Intelligence in Content Marketing", "LinkedIn", "Professional")
    print("Generated Post Keys:", list(post.keys()))
    print("Sample Hook:", post.get("selected_hook"))
