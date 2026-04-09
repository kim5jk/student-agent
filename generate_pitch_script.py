"""
Generate a presentation script as a .docx file to accompany pitch.html.

Usage:
    ./venv/bin/python generate_pitch_script.py
"""

import os
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH


def add_section_heading(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = p.add_run(text)
    run.bold = True
    run.font.size = Pt(14)
    run.font.color.rgb = RGBColor(0x1A, 0x1A, 0x2E)
    p.space_before = Pt(18)
    p.space_after = Pt(6)


def add_stage_direction(doc, text):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.italic = True
    run.font.size = Pt(10)
    run.font.color.rgb = RGBColor(0x88, 0x88, 0x88)
    p.space_before = Pt(4)
    p.space_after = Pt(4)


def add_script_line(doc, text):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.size = Pt(11)
    p.space_before = Pt(2)
    p.space_after = Pt(6)
    p.paragraph_format.line_spacing = Pt(16)


def add_note(doc, text):
    p = doc.add_paragraph()
    run = p.add_run("Note: ")
    run.bold = True
    run.font.size = Pt(10)
    run.font.color.rgb = RGBColor(0x44, 0x61, 0xEE)
    run2 = p.add_run(text)
    run2.font.size = Pt(10)
    run2.font.color.rgb = RGBColor(0x44, 0x61, 0xEE)
    p.space_before = Pt(2)
    p.space_after = Pt(8)


def generate_script():
    doc = Document()

    # Adjust default font
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Calibri'
    font.size = Pt(11)

    # Title
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("Student Social Agent")
    run.bold = True
    run.font.size = Pt(22)
    run.font.color.rgb = RGBColor(0x1A, 0x1A, 0x2E)

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitle.add_run("Presentation Script")
    run.font.size = Pt(13)
    run.font.color.rgb = RGBColor(0x66, 0x66, 0x66)
    subtitle.space_after = Pt(8)

    meta = doc.add_paragraph()
    meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = meta.add_run("Audience: Software engineer with a campus app (2-3K students)")
    run.font.size = Pt(10)
    run.font.color.rgb = RGBColor(0x99, 0x99, 0x99)
    run2 = meta.add_run("\nFormat: Screen share of pitch.html with live demo option")
    run2.font.size = Pt(10)
    run2.font.color.rgb = RGBColor(0x99, 0x99, 0x99)
    meta.space_after = Pt(20)

    doc.add_paragraph().add_run("").font.size = Pt(4)  # spacer

    # ── OPENING ──
    add_section_heading(doc, "1. Opening (Hero Section)")
    add_stage_direction(doc, "[Open pitch.html in browser. Hero section visible.]")

    add_script_line(doc,
        "Thanks for taking the time. I want to show you something I've been building "
        "that I think could be a game-changer for your app."
    )
    add_script_line(doc,
        "The core idea: what if your app had an AI assistant that could learn about "
        "each student \u2014 their classes, interests, schedule \u2014 and then actively "
        "connect them with the right people at the right time?"
    )
    add_script_line(doc,
        "Not just a chatbot that answers questions. An assistant that reaches out to students "
        "before their midterms to offer study groups, or messages them at lunch on a Tuesday "
        "saying \u2018Hey, you\u2019re free this afternoon and you like basketball \u2014 want me "
        "to find people to play with?\u2019"
    )
    add_script_line(doc,
        "I\u2019ve built a working prototype. It\u2019s 4 specialized AI agents working "
        "together behind a single REST API. Let me walk you through it."
    )

    # ── FOUR AGENTS ──
    add_section_heading(doc, "2. Four Agents, One System")
    add_stage_direction(doc, "[Scroll to the agent cards section.]")

    add_script_line(doc,
        "The system is built around four agents, each with a specific job. Think of them "
        "like a team \u2014 a router at the front decides which team member handles each message."
    )

    add_script_line(doc,
        "First, the Profile Agent. When a new student opens the chat, this agent runs "
        "onboarding through natural conversation. No forms, no dropdowns. The student just says "
        "\u2018I\u2019m Jueseok, grad student in Mechanical Engineering, I like basketball\u2019 "
        "and the agent extracts everything into a structured profile. It can also parse "
        "syllabus images \u2014 a student uploads a photo of their schedule and the AI reads the courses off it."
    )

    add_script_line(doc,
        "Second, the Cross-Reference Agent. This is the matching brain. When someone says "
        "\u2018I want to play basketball Tuesday afternoon,\u2019 this agent parses that into "
        "constraints \u2014 activity: basketball, day: Tuesday, time: afternoon \u2014 then queries "
        "every other student\u2019s profile. It scores candidates on four dimensions: shared interests, "
        "same courses, overlapping free time, and similar year. The results come back ranked "
        "with a percentage match and specific reasons why."
    )

    add_script_line(doc,
        "Here\u2019s the key part: match results feed back into the system. When students confirm "
        "a match worked well, or don\u2019t show up, that signal helps the scoring improve over time. "
        "It\u2019s not just a static algorithm \u2014 it learns."
    )

    add_script_line(doc,
        "Third, the Action Agent. This one has no AI in it. Once a match is confirmed, "
        "it calls your app\u2019s API directly: creates the group chat, sends a welcome message, "
        "pushes invite notifications to each matched student. It\u2019s the bridge between the AI "
        "and the real actions in your app."
    )

    add_script_line(doc,
        "Fourth, the Check-in Agent. This is what makes it proactive instead of reactive. "
        "It runs on a schedule \u2014 every 15 minutes it checks: which students have free time "
        "coming up? Who has an exam in the next week? Then it generates a personalized message. "
        "Not a generic \u2018how\u2019s it going\u2019 \u2014 it says things like \u2018Your MECH301 midterm "
        "is in 7 days and Bob takes the same class \u2014 want me to set up a study group?\u2019 "
        "Students can configure how often they want these, and it respects quiet hours."
    )

    # ── ARCHITECTURE ──
    add_section_heading(doc, "3. How It Plugs Into Your App")
    add_stage_direction(doc, "[Scroll to the architecture diagram.]")

    add_script_line(doc,
        "Here\u2019s the architecture, and this is important because it shows how little "
        "work is needed on your side."
    )

    add_script_line(doc,
        "Your app sends user messages to our REST API \u2014 one endpoint, POST /chat. "
        "The orchestrator reads the intent, routes to the right agent, the agent does its work, "
        "and the response comes back. For actions like creating group chats, the system calls "
        "back into your app\u2019s API."
    )

    add_script_line(doc,
        "The yellow box at the bottom is the feedback loop I mentioned. When a student "
        "confirms a match or ignores it, that data flows back to improve the cross-reference "
        "scoring. Over time, the matches get better."
    )

    add_script_line(doc,
        "Your total integration surface is three API endpoints to call, plus three callback "
        "webhooks for us to call into your app. That\u2019s it."
    )

    # ── DEPLOYMENT OPTIONS ──
    add_section_heading(doc, "4. Deployment Options")
    add_stage_direction(doc, "[Scroll to the Deployment Options section.]")

    add_script_line(doc,
        "Now, a question you might have: does this have to use a cloud API? "
        "What about data privacy, or what if you want everything running locally?"
    )

    add_script_line(doc,
        "The short answer: the LLM layer is completely swappable. The architecture "
        "supports three modes, and you can see them here."
    )

    add_script_line(doc,
        "Option one: Cloud API. This is what the demo runs on \u2014 Claude via Anthropic\u2019s API. "
        "Best model quality, zero infrastructure to manage, pay-per-use. For a campus of two to three "
        "thousand students, we\u2019re talking maybe a few dollars a day in API costs. Student data "
        "isn\u2019t used for model training. This is what I\u2019d recommend for the MVP to prove the concept."
    )

    add_script_line(doc,
        "Option two: Private Cloud. Run the same Claude model via AWS Bedrock or Google Vertex, "
        "inside your own cloud environment. Same quality, but data never leaves your VPC. "
        "Good if the university has strict data residency requirements."
    )

    add_script_line(doc,
        "Option three: Fully Local. Run an open-source model like Llama or Mistral on your own "
        "hardware \u2014 a Mac Mini, a small GPU server. Zero API cost, complete data control. "
        "The swap is literally one line of code because LangChain abstracts the model layer."
    )

    add_script_line(doc,
        "The tradeoff with local is quality. A local 8-billion parameter model handles intent "
        "classification fine, but it\u2019s noticeably weaker at things like parsing natural language "
        "into structured constraints, or generating natural-sounding check-in messages. And on a "
        "Mac Mini, you\u2019re limited to maybe 5-10 concurrent requests \u2014 which could be a bottleneck "
        "when the check-in scheduler fires for hundreds of users."
    )

    add_script_line(doc,
        "My recommendation: start with the cloud API to validate that students actually use it "
        "and that the matching works. If it proves out and you need to move local for cost or "
        "privacy reasons, we can switch without touching the rest of the architecture."
    )

    # ── DEMO ──
    add_section_heading(doc, "5. In Action (Demo)")
    add_stage_direction(doc, "[Scroll to the demo section. Option: switch to terminal and run python demo.py live.]")

    add_script_line(doc,
        "Let me show you what this looks like from a student\u2019s perspective."
    )

    add_script_line(doc,
        "A new student opens the chat and says hey. The bot detects there\u2019s no profile yet "
        "and kicks off onboarding. Three messages later, the bot knows their name, major, courses, "
        "interests, and schedule. No forms. The student didn\u2019t fill out anything \u2014 they just talked."
    )

    add_script_line(doc,
        "Now the student says \u2018I want to play basketball Tuesday afternoon.\u2019 The cross-reference "
        "agent fires \u2014 it parses the request, queries all other profiles, and comes back with "
        "three ranked matches. Alice is a 100% match because she likes basketball and is free "
        "Tuesday 2-5pm. Carol is a 67% match because she\u2019s free but her time slot only partially overlaps."
    )

    add_script_line(doc,
        "The student says yes, and the action agent creates a group chat in your app, "
        "sends a welcome message, and pushes notifications to all three matched students. "
        "The whole thing takes seconds."
    )

    add_stage_direction(doc, "[Point to the green check-in box.]")

    add_script_line(doc,
        "Now here\u2019s where it gets interesting. The next day at lunchtime, the bot reaches out first. "
        "The student didn\u2019t ask for anything. The check-in agent looked at their profile, saw they "
        "have a free 3-5pm window, and sent a personalized message suggesting basketball. "
        "The student replies \u2018yeah, find me people\u2019 and the whole matching flow kicks in again."
    )

    add_stage_direction(doc, "[Point to the orange exam reminder box.]")

    add_script_line(doc,
        "And this is the one I\u2019m most excited about. A week before midterms, the bot detects "
        "the exam date, cross-references classmates, and sends: \u2018Your MECH301 midterm is next "
        "Tuesday. Bob takes the same class and is free at the same time \u2014 want a study group?\u2019 "
        "This is the kind of engagement that drives retention. Students don\u2019t have to remember "
        "to look for study partners. The app does it for them."
    )

    add_note(doc,
        "If doing a live demo, run \u2018python demo.py\u2019 in terminal to show real output. "
        "All three scenarios execute in about 30 seconds."
    )

    # ── INTEGRATION ──
    add_section_heading(doc, "6. Integration Effort")
    add_stage_direction(doc, "[Scroll to the integration checklist.]")

    add_script_line(doc,
        "Here\u2019s what it actually takes to integrate this into your app."
    )

    add_script_line(doc,
        "Step one: forward user messages from your chat to our POST /chat endpoint. "
        "That\u2019s a webhook \u2014 about an hour of work."
    )

    add_script_line(doc,
        "Step two: implement three callbacks on your side. When our system wants to create "
        "a group chat, send a message, or push a notification, it calls your API. You already "
        "have these capabilities in your app \u2014 you just need to expose them. Two to four hours."
    )

    add_script_line(doc,
        "Steps three through five are the smaller pieces: syllabus upload, check-in preferences, "
        "and deploying the agent service. It\u2019s a single Docker container."
    )

    add_script_line(doc,
        "Total engineering effort: about one day. Not one sprint. Not one quarter. One day. "
        "Because the AI logic, the matching engine, the scheduling \u2014 that\u2019s all done. "
        "You\u2019re just wiring it to your existing infrastructure."
    )

    # ── TECH STACK ──
    add_section_heading(doc, "7. Under the Hood")
    add_stage_direction(doc, "[Scroll to the tech stack table.]")

    add_script_line(doc,
        "Quick technical overview since I know you\u2019ll want to know what\u2019s under the hood."
    )

    add_script_line(doc,
        "The orchestrator uses LangGraph \u2014 it\u2019s a state machine framework from the "
        "LangChain team. Deterministic routing, easy to debug, easy to add new agents later."
    )

    add_script_line(doc,
        "We use two Claude models. Sonnet for the heavy lifting \u2014 understanding natural "
        "language, extracting profiles, generating check-in messages. Haiku for the fast stuff "
        "\u2014 intent classification runs on every single message, so it needs to be cheap and fast."
    )

    add_script_line(doc,
        "The matching engine is multi-criteria scoring \u2014 interests, courses, schedule, year \u2014 "
        "all normalized to a 0-100% score. Production storage is Postgres with pgvector for "
        "semantic search. The scheduler is APScheduler, which runs in-process alongside FastAPI. "
        "No extra infrastructure needed for check-ins."
    )

    # ── PRIVACY ──
    add_section_heading(doc, "8. Privacy by Default")
    add_stage_direction(doc, "[Scroll to the privacy section.]")

    add_script_line(doc,
        "One thing that matters a lot with student data: privacy. This is built with "
        "privacy by default."
    )

    add_script_line(doc,
        "Every user controls exactly what\u2019s shared. They can toggle visibility on their "
        "schedule, interests, and age independently. There\u2019s a global \u2018discoverable\u2019 switch "
        "that hides them from all matching entirely. Check-in messages respect quiet hours "
        "and frequency preferences. No data is shared without explicit consent. "
        "And the architecture is designed to be FERPA-ready when you need it."
    )

    # ── CLOSING ──
    add_section_heading(doc, "9. Closing")
    add_stage_direction(doc, "[Pause. Make eye contact.]")

    add_script_line(doc,
        "So that\u2019s the system. Four agents, one REST API, about a day to integrate. "
        "The matching engine, the proactive check-ins, the exam reminders \u2014 that\u2019s all "
        "built and working today."
    )

    add_script_line(doc,
        "What I need from you is the app integration \u2014 the webhook and the three callbacks. "
        "With 2-3 thousand students already on your platform, we\u2019d have enough users for "
        "the matching to work well from day one."
    )

    add_script_line(doc,
        "I\u2019d love to do a pilot. We can start with one feature \u2014 maybe just the social "
        "matching \u2014 measure engagement, and expand from there. What do you think?"
    )

    add_note(doc,
        "Be ready for technical follow-up questions about: "
        "API rate limits, data storage, cost per message (Claude API pricing), "
        "deployment options, and how the feedback loop works in practice."
    )

    # Save
    output_path = os.path.join(os.path.dirname(__file__), "pitch_script.docx")
    doc.save(output_path)
    print(f"Pitch script generated: {output_path}")


if __name__ == "__main__":
    generate_script()
