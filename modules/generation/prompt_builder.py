def format_chunks(chunks):
    return "\n".join([f"- {c['content']}" for c in chunks])

def build_prompt(prospect, playbook_chunks, signal_chunks, channel, output_type):
    playbook_text = format_chunks(playbook_chunks)
    signal_text = format_chunks(signal_chunks) if signal_chunks else "No active signals detected."
    
    return f"""
You are an expert GTM copywriter writing outbound {channel} messages for a B2B agency.

## CLIENT PLAYBOOK CONTEXT
{playbook_text}

## PROSPECT PROFILE  
Name: {prospect.get('first_name')} {prospect.get('last_name')}
Title: {prospect.get('title')} at {prospect.get('company')}
Industry: {prospect.get('industry')}
Tech Stack: {prospect.get('tech_stack')}
Recent Activity: {prospect.get('recent_posts')}

## ACTIVE BUYING SIGNALS FOR THIS ACCOUNT
{signal_text}

## YOUR TASK
Write a {output_type} for {channel} outreach to this prospect.

Rules:
- Reference at least one specific signal if available
- Match the tone specified in the playbook
- Never mention things in the avoid list
- Keep email subject lines under 7 words
- First line must be prospect-specific, not generic
- Do not use phrases like "I hope this finds you well"
- End with ONE clear CTA only

Output ONLY valid JSON matching this schema exactly:
{{
  "subject": "email subject if email, null if linkedin",
  "message": "full message text",
  "signal_used": "which signal was referenced or null",
  "playbook_angle": "which persona/angle was applied",
  "confidence_score": 0.85
}}
"""
