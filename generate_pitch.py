"""
Generate a one-page technical pitch document as a self-contained HTML file.

Usage:
    ./venv/bin/python generate_pitch.py
    ./venv/bin/python generate_pitch.py -o my_pitch.html

Output: pitch.html (open directly in any browser)
"""

import argparse
import os


def generate_html() -> str:
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Student Social Agent</title>
<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    color: #1a1a2e; background: #f5f6fa; line-height: 1.7; font-size: 15px;
}

/* Hero */
.hero {
    background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
    color: white; padding: 52px 40px 44px; text-align: center;
}
.hero h1 { font-size: 2.2rem; margin-bottom: 10px; font-weight: 700; letter-spacing: -0.5px; }
.hero .subtitle {
    font-size: 1.05rem; opacity: 0.9; max-width: 640px;
    margin: 0 auto; line-height: 1.6;
}

/* Layout */
.container { max-width: 900px; margin: 0 auto; padding: 32px 20px 16px; }
.section {
    background: white; border-radius: 12px; padding: 28px 32px;
    margin-bottom: 20px; box-shadow: 0 1px 6px rgba(0,0,0,0.05);
}
.section h2 {
    font-size: 1.15rem; margin-bottom: 14px; color: #1a1a2e;
    border-bottom: 2px solid #eef; padding-bottom: 8px; letter-spacing: -0.2px;
}
.lead { font-size: 0.92rem; color: #444; margin-bottom: 16px; line-height: 1.7; }

/* Agent Cards */
.agents { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
.agent-card {
    padding: 16px 18px; border-radius: 8px; background: #f8f9fc;
    border-left: 4px solid #4361ee;
}
.agent-card h3 { font-size: 0.9rem; margin-bottom: 4px; color: #16213e; }
.agent-card p { font-size: 0.82rem; color: #555; line-height: 1.5; }
.agent-card .tag {
    display: inline-block; font-size: 0.68rem; padding: 2px 7px;
    border-radius: 3px; background: #e8f0fe; color: #4361ee;
    font-weight: 600; margin-top: 6px;
}
.agent-card.green { border-left-color: #2ec4b6; }
.agent-card.green .tag { background: #e0f5f0; color: #1a9988; }
.agent-card.orange { border-left-color: #e76f51; }
.agent-card.orange .tag { background: #fef0ec; color: #c55a3f; }
.agent-card.purple { border-left-color: #7209b7; }
.agent-card.purple .tag { background: #f3e8ff; color: #6a08a8; }

/* Architecture */
.arch-container { padding: 20px 0 10px; }
.arch-row {
    display: flex; align-items: center; justify-content: center;
    gap: 0; margin-bottom: 8px; flex-wrap: wrap;
}
.arch-box {
    background: #f0f1ff; border: 2px solid #4361ee; border-radius: 8px;
    padding: 12px 16px; text-align: center; font-size: 0.82rem;
    font-weight: 600; color: #1a1a2e; min-width: 130px; position: relative;
}
.arch-box.blue { background: #4361ee; color: white; border-color: #4361ee; }
.arch-box .caption {
    display: block; font-size: 0.68rem; font-weight: 400;
    opacity: 0.7; margin-top: 2px; font-style: italic;
}
.arch-box.blue .caption { opacity: 0.85; }
.arch-arrow { font-size: 1.3rem; color: #4361ee; padding: 0 6px; font-weight: bold; }
.arch-agents {
    display: flex; gap: 8px; justify-content: center; margin-top: 6px;
    flex-wrap: wrap;
}
.arch-agent {
    background: #e8f4f8; border: 1px solid #c8dce8; border-radius: 6px;
    padding: 7px 12px; font-size: 0.75rem; color: #16213e; text-align: center;
}
.arch-agent .sub { font-size: 0.65rem; color: #888; display: block; }
.arch-note {
    text-align: center; margin-top: 14px; font-size: 0.8rem; color: #888;
    line-height: 1.6;
}
.arch-feedback {
    text-align: center; margin-top: 10px; padding: 10px 16px;
    background: #fef9e8; border: 1px solid #f0d060; border-radius: 8px;
    font-size: 0.8rem; color: #6b5a00;
}

/* Chat Demo */
.chat-demo {
    background: #f0f0f5; border-radius: 12px; padding: 18px;
    max-height: 340px; overflow-y: auto;
}
.msg {
    padding: 9px 13px; border-radius: 14px; margin: 5px 0;
    max-width: 80%; font-size: 0.85rem; line-height: 1.45;
}
.msg.user {
    background: #4361ee; color: white; margin-left: auto;
    border-bottom-right-radius: 4px;
}
.msg.bot {
    background: white; border: 1px solid #ddd; color: #333;
    border-bottom-left-radius: 4px;
}
.msg .tag-intent {
    font-size: 0.67rem; color: #aaa; margin-top: 3px; font-style: italic;
}
.checkin-box {
    background: #e8f8f0; border: 1px solid #2ec4b6; border-radius: 10px;
    padding: 12px 16px; margin-top: 10px;
}
.checkin-box .label {
    font-size: 0.72rem; color: #2ec4b6; font-weight: 600;
    text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 4px;
}
.checkin-box p { font-size: 0.85rem; color: #333; line-height: 1.5; }
.checkin-box.exam { background: #fff3e0; border-color: #e76f51; }
.checkin-box.exam .label { color: #c55a3f; }

/* Checklist */
.checklist { list-style: none; counter-reset: step; }
.checklist li {
    padding: 9px 0; border-bottom: 1px solid #eee;
    display: flex; justify-content: space-between; align-items: center;
    font-size: 0.88rem;
}
.checklist li::before {
    counter-increment: step; content: counter(step);
    background: #4361ee; color: white; border-radius: 50%;
    width: 22px; height: 22px; display: inline-flex;
    align-items: center; justify-content: center;
    font-size: 0.72rem; font-weight: 700; margin-right: 12px; flex-shrink: 0;
}
.checklist .task { flex: 1; }
.checklist .est { color: #888; font-size: 0.78rem; white-space: nowrap; margin-left: 12px; }
.total-row {
    margin-top: 10px; padding-top: 10px; border-top: 2px solid #4361ee;
    display: flex; justify-content: space-between;
    font-weight: 700; font-size: 0.92rem;
}

/* Tech Table */
table { width: 100%; border-collapse: collapse; font-size: 0.85rem; }
th, td { text-align: left; padding: 9px 10px; border-bottom: 1px solid #eee; }
th { background: #f8f9fc; font-weight: 600; color: #16213e; font-size: 0.8rem; }

/* Privacy */
.privacy-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
.privacy-item {
    font-size: 0.82rem; padding: 7px 11px; background: #f8f9fc;
    border-radius: 6px; color: #333;
}
.privacy-item::before { content: "\\2713 "; color: #2ec4b6; font-weight: bold; }

.footer { text-align: center; padding: 20px; color: #999; font-size: 0.78rem; }

/* Deployment Options */
.deploy-grid { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 14px; }
.deploy-card {
    padding: 16px 18px; border-radius: 8px; background: #f8f9fc;
    border-top: 3px solid #4361ee;
}
.deploy-card h3 { font-size: 0.88rem; margin-bottom: 6px; color: #16213e; }
.deploy-card p { font-size: 0.8rem; color: #555; line-height: 1.5; }
.deploy-card .pros { margin-top: 8px; font-size: 0.78rem; color: #2ec4b6; }
.deploy-card .cons { font-size: 0.78rem; color: #c55a3f; }
.deploy-card.recommended { border-top-color: #2ec4b6; background: #f0faf8; }
.deploy-card .rec-badge {
    display: inline-block; font-size: 0.65rem; padding: 2px 8px;
    border-radius: 3px; background: #2ec4b6; color: white;
    font-weight: 600; margin-bottom: 6px;
}

.api-badge {
    display: inline-block; background: #e8f0fe; color: #4361ee;
    padding: 1px 7px; border-radius: 4px; font-family: monospace;
    font-size: 0.75rem; font-weight: 600;
}

@media (max-width: 700px) {
    .agents { grid-template-columns: 1fr; }
    .privacy-grid { grid-template-columns: 1fr; }
    .deploy-grid { grid-template-columns: 1fr; }
    .arch-row { flex-direction: column; }
    .arch-arrow { transform: rotate(90deg); }
}
</style>
</head>
<body>

<div class="hero">
    <h1>Student Social Agent</h1>
    <p class="subtitle">An AI assistant for your campus app &mdash; built with 4 specialized agents
    that learn student profiles, match them for activities and study groups, and proactively
    check in before exams and free time. Integrates via REST API in about a day.</p>
</div>

<div class="container">

<!-- How It Works -->
<div class="section">
    <h2>Four Agents, One System</h2>
    <p class="lead">Each agent handles a distinct job. The orchestrator
    reads the student's message, decides which agent should handle it, and routes accordingly.
    No single model does everything &mdash; each is tuned for its task.</p>
    <div class="agents">
        <div class="agent-card">
            <h3>Profile Agent</h3>
            <p>Onboards new users through conversation. Extracts name, major, courses, interests,
            and schedule from natural language. Also parses syllabus images via vision AI.</p>
            <span class="tag">Claude Sonnet &mdash; understands nuance</span>
        </div>
        <div class="agent-card green">
            <h3>Cross-Reference Agent</h3>
            <p>The matching brain. Parses requests like "basketball Tuesday afternoon,"
            queries the database across interests, courses, schedule overlap, and year,
            then scores and ranks candidates. Match results feed back to refine future scoring.</p>
            <span class="tag">Claude Sonnet &mdash; constraint parsing + scoring</span>
        </div>
        <div class="agent-card orange">
            <h3>Action Agent</h3>
            <p>Executes real-world actions: creates group chats in your app, sends welcome
            messages, and pushes invite notifications to matched students.</p>
            <span class="tag">No LLM &mdash; calls your app's API directly</span>
        </div>
        <div class="agent-card purple">
            <h3>Check-in Agent</h3>
            <p>Runs on a schedule (not triggered by user). Sends personalized messages
            at lunchtime or before exams &mdash; "Your MECH301 midterm is in 7 days,
            want a study group?" Respects quiet hours.</p>
            <span class="tag">Scheduled &mdash; proactive engagement</span>
        </div>
    </div>
</div>

<!-- Architecture -->
<div class="section">
    <h2>How It Plugs Into Your App</h2>
    <div class="arch-container">
        <div class="arch-row">
            <div class="arch-box">Your App<span class="caption">sends user messages</span></div>
            <div class="arch-arrow">&rarr;</div>
            <div class="arch-box blue">REST API<span class="caption">FastAPI gateway</span></div>
            <div class="arch-arrow">&rarr;</div>
            <div class="arch-box">Orchestrator<span class="caption">reads intent, picks agent</span></div>
            <div class="arch-arrow">&rarr;</div>
            <div class="arch-box blue">Your App API<span class="caption">creates chats, sends notifs</span></div>
        </div>
        <div class="arch-agents">
            <div class="arch-agent">Profile Agent<span class="sub">builds user profiles</span></div>
            <div class="arch-agent">Cross-Ref Agent<span class="sub">finds matches</span></div>
            <div class="arch-agent">Action Agent<span class="sub">creates groups</span></div>
            <div class="arch-agent">Check-in Agent<span class="sub">scheduled outreach</span></div>
        </div>
        <div class="arch-feedback">
            Feedback loop: match confirmations and user responses flow back to the Cross-Reference Agent,
            helping it learn which matches work and improving future recommendations.
        </div>
        <div class="arch-note">
            Your integration surface: <span class="api-badge">POST /chat</span>
            <span class="api-badge">POST /syllabus</span>
            <span class="api-badge">PUT /checkin/preferences</span>
            + 3 callback webhooks
        </div>
    </div>
</div>

<!-- Deployment Options -->
<div class="section">
    <h2>Deployment Options</h2>
    <p class="lead">The LLM layer is swappable. The architecture supports cloud API, private cloud, or fully local &mdash; depending on your priorities.</p>
    <div class="deploy-grid">
        <div class="deploy-card recommended">
            <span class="rec-badge">Recommended for MVP</span>
            <h3>Cloud API</h3>
            <p>Use Claude API directly. Best model quality, zero infrastructure, pay-per-use.
            Student data is not used for training. Ideal for proving the concept fast.</p>
            <div class="pros">+ Best quality, fastest setup, scales instantly</div>
            <div class="cons">&minus; Per-token cost (~$3-15/M tokens), data leaves network</div>
        </div>
        <div class="deploy-card">
            <h3>Private Cloud</h3>
            <p>Run Claude via AWS Bedrock or Google Vertex in your own VPC.
            Same model quality, but data never leaves your cloud environment.
            Good middle ground for privacy-sensitive deployments.</p>
            <div class="pros">+ Full quality, data stays in your cloud</div>
            <div class="cons">&minus; Cloud account setup, slightly higher cost</div>
        </div>
        <div class="deploy-card">
            <h3>Fully Local</h3>
            <p>Run an open-source model (Llama 3, Mistral) on your own hardware (Mac Mini, GPU server).
            Zero API cost, complete data control. Swap is one line of code &mdash; LangChain abstracts the LLM layer.</p>
            <div class="pros">+ Zero cost, full privacy, no network dependency</div>
            <div class="cons">&minus; Lower quality on complex tasks, limited concurrency</div>
        </div>
    </div>
</div>

<!-- Demo -->
<div class="section">
    <h2>In Action</h2>
    <p class="lead" style="margin-bottom:12px;">A student onboards through conversation, then the system matches them. No forms, no friction.</p>
    <div class="chat-demo">
        <div class="msg user">Hey, I'm Jueseok, grad student in Mechanical Engineering</div>
        <div class="msg bot">Nice to meet you! What classes are you taking this semester?
            <div class="tag-intent">onboarding</div></div>
        <div class="msg user">MECH301 and MATH301. I like basketball, pickleball, and coding.</div>
        <div class="msg bot">Got it! When are you usually free?
            <div class="tag-intent">onboarding</div></div>
        <div class="msg user">Tuesdays 3-5pm, Fridays after 2</div>
        <div class="msg bot">Profile complete! I'll use this to find you great matches.
            <div class="tag-intent">onboarding</div></div>
        <div class="msg user">I want to play basketball Tuesday afternoon</div>
        <div class="msg bot">Found 3 people:<br>
            1. <strong>Alice Kim</strong> (100%) &mdash; basketball, available Tue 2-5pm<br>
            2. <strong>Bob Martinez</strong> (100%) &mdash; basketball, available Tue 3-6pm<br>
            3. <strong>Carol Zhang</strong> (67%) &mdash; basketball, available Tue 1-4pm<br><br>
            Create a group chat with them?
            <div class="tag-intent">match_request</div></div>
    </div>
    <div class="checkin-box">
        <div class="label">Bot-initiated &mdash; Tuesday lunchtime</div>
        <p>Hey Jueseok! You're free this afternoon from 3-5pm. Want me to find someone
        for basketball? I can match you with students who are free around the same time.</p>
    </div>
    <div class="checkin-box exam">
        <div class="label">Bot-initiated &mdash; 7 days before midterm</div>
        <p>Your MECH301 midterm is next Tuesday. Want me to find other MECH301
        students to form a study group with? Bob Martinez takes the same class
        and is free around the same time.</p>
    </div>
</div>

<!-- Integration -->
<div class="section">
    <h2>Integration Effort</h2>
    <ol class="checklist">
        <li><span class="task">Forward user messages to <span class="api-badge">POST /chat</span></span><span class="est">~1 hr</span></li>
        <li><span class="task">Implement 3 callbacks: <code>create_group_chat</code>, <code>send_message</code>, <code>send_notification</code></span><span class="est">~2-4 hrs</span></li>
        <li><span class="task">Add syllabus upload via <span class="api-badge">POST /syllabus</span></span><span class="est">~1 hr</span></li>
        <li><span class="task">Set check-in preferences via <span class="api-badge">PUT /checkin/preferences</span></span><span class="est">~30 min</span></li>
        <li><span class="task">Deploy (single Docker container)</span><span class="est">~1 hr</span></li>
    </ol>
    <div class="total-row">
        <span>Total</span>
        <span>~1 day</span>
    </div>
</div>

<!-- Tech + Privacy side by side -->
<div class="section">
    <h2>Under the Hood</h2>
    <table>
        <tr><th>Component</th><th>Technology</th><th>Why</th></tr>
        <tr><td>Orchestrator</td><td>LangGraph</td><td>Deterministic routing &mdash; easy to debug, extend, and test</td></tr>
        <tr><td>LLM</td><td>Claude Sonnet + Haiku</td><td>Sonnet for understanding; Haiku for fast, cheap intent classification</td></tr>
        <tr><td>API</td><td>FastAPI</td><td>Async, auto-generated docs at <code>/docs</code></td></tr>
        <tr><td>Matching</td><td>Multi-criteria scoring</td><td>Interests + courses + schedule + year, normalized 0-100%</td></tr>
        <tr><td>Storage</td><td>Postgres + pgvector</td><td>Structured queries + semantic search in one database</td></tr>
        <tr><td>Scheduler</td><td>APScheduler</td><td>In-process, no extra infrastructure for check-ins</td></tr>
    </table>
</div>

<div class="section">
    <h2>Privacy by Default</h2>
    <div class="privacy-grid">
        <div class="privacy-item">Users control visibility: schedule, interests, age</div>
        <div class="privacy-item">Global "discoverable" toggle hides from all matching</div>
        <div class="privacy-item">Quiet hours &mdash; no messages at night</div>
        <div class="privacy-item">Check-in frequency configurable per user</div>
        <div class="privacy-item">No data shared without explicit consent</div>
        <div class="privacy-item">FERPA-ready consent architecture</div>
    </div>
</div>

</div>

<div class="footer">Built with Claude + LangGraph</div>

</body>
</html>"""


def main():
    parser = argparse.ArgumentParser(description="Generate technical pitch HTML")
    parser.add_argument("-o", "--output", default="pitch.html",
                        help="Output file path (default: pitch.html)")
    args = parser.parse_args()

    html_content = generate_html()

    output_path = os.path.join(os.path.dirname(__file__), args.output)
    with open(output_path, "w") as f:
        f.write(html_content)

    print(f"Pitch document generated: {output_path}")
    print(f"Open in browser: file://{os.path.abspath(output_path)}")


if __name__ == "__main__":
    main()
