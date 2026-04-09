"""
한국어 피치 페이지 생성 (self-contained HTML)

Usage:
    ./venv/bin/python generate_pitch_kr.py
    ./venv/bin/python generate_pitch_kr.py -o pitch_kr.html
"""

import argparse
import os


def generate_html() -> str:
    return """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Student Social Agent</title>
<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
body {
    font-family: -apple-system, BlinkMacSystemFont, 'Apple SD Gothic Neo', 'Malgun Gothic', sans-serif;
    color: #1a1a2e; background: #f5f6fa; line-height: 1.8; font-size: 15px;
}
.hero {
    background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
    color: white; padding: 52px 40px 44px; text-align: center;
}
.hero h1 { font-size: 2.2rem; margin-bottom: 10px; font-weight: 700; letter-spacing: -0.5px; }
.hero .subtitle {
    font-size: 1.05rem; opacity: 0.9; max-width: 660px;
    margin: 0 auto; line-height: 1.7;
}
.container { max-width: 900px; margin: 0 auto; padding: 32px 20px 16px; }
.section {
    background: white; border-radius: 12px; padding: 28px 32px;
    margin-bottom: 20px; box-shadow: 0 1px 6px rgba(0,0,0,0.05);
}
.section h2 {
    font-size: 1.15rem; margin-bottom: 14px; color: #1a1a2e;
    border-bottom: 2px solid #eef; padding-bottom: 8px;
}
.lead { font-size: 0.92rem; color: #444; margin-bottom: 16px; line-height: 1.8; }
.agents { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
.agent-card {
    padding: 16px 18px; border-radius: 8px; background: #f8f9fc;
    border-left: 4px solid #4361ee;
}
.agent-card h3 { font-size: 0.9rem; margin-bottom: 4px; color: #16213e; }
.agent-card p { font-size: 0.82rem; color: #555; line-height: 1.6; }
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
.arch-container { padding: 20px 0 10px; }
.arch-row {
    display: flex; align-items: center; justify-content: center;
    gap: 0; margin-bottom: 8px; flex-wrap: wrap;
}
.arch-box {
    background: #f0f1ff; border: 2px solid #4361ee; border-radius: 8px;
    padding: 12px 16px; text-align: center; font-size: 0.82rem;
    font-weight: 600; color: #1a1a2e; min-width: 130px;
}
.arch-box.blue { background: #4361ee; color: white; border-color: #4361ee; }
.arch-box .caption {
    display: block; font-size: 0.68rem; font-weight: 400;
    opacity: 0.7; margin-top: 2px; font-style: italic;
}
.arch-box.blue .caption { opacity: 0.85; }
.arch-arrow { font-size: 1.3rem; color: #4361ee; padding: 0 6px; font-weight: bold; }
.arch-agents {
    display: flex; gap: 8px; justify-content: center; margin-top: 6px; flex-wrap: wrap;
}
.arch-agent {
    background: #e8f4f8; border: 1px solid #c8dce8; border-radius: 6px;
    padding: 7px 12px; font-size: 0.75rem; color: #16213e; text-align: center;
}
.arch-agent .sub { font-size: 0.65rem; color: #888; display: block; }
.arch-note {
    text-align: center; margin-top: 14px; font-size: 0.8rem; color: #888; line-height: 1.6;
}
.arch-feedback {
    text-align: center; margin-top: 10px; padding: 10px 16px;
    background: #fef9e8; border: 1px solid #f0d060; border-radius: 8px;
    font-size: 0.8rem; color: #6b5a00;
}
.chat-demo {
    background: #f0f0f5; border-radius: 12px; padding: 18px;
    max-height: 360px; overflow-y: auto;
}
.msg {
    padding: 9px 13px; border-radius: 14px; margin: 5px 0;
    max-width: 80%; font-size: 0.85rem; line-height: 1.5;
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
table { width: 100%; border-collapse: collapse; font-size: 0.85rem; }
th, td { text-align: left; padding: 9px 10px; border-bottom: 1px solid #eee; }
th { background: #f8f9fc; font-weight: 600; color: #16213e; font-size: 0.8rem; }
.privacy-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
.privacy-item {
    font-size: 0.82rem; padding: 7px 11px; background: #f8f9fc;
    border-radius: 6px; color: #333;
}
.privacy-item::before { content: "\\2713 "; color: #2ec4b6; font-weight: bold; }
.footer { text-align: center; padding: 20px; color: #999; font-size: 0.78rem; }
.deploy-grid { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 14px; }
.deploy-card {
    padding: 16px 18px; border-radius: 8px; background: #f8f9fc;
    border-top: 3px solid #4361ee;
}
.deploy-card h3 { font-size: 0.88rem; margin-bottom: 6px; color: #16213e; }
.deploy-card p { font-size: 0.8rem; color: #555; line-height: 1.6; }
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
    <p class="subtitle">캠퍼스 앱을 위한 AI 어시스턴트 &mdash; 4개의 전문 에이전트가 학생 프로필을 학습하고,
    활동 및 스터디 그룹을 매칭하며, 시험 전과 빈 시간에 먼저 연락합니다.
    REST API로 약 하루 만에 연동 가능합니다.</p>
</div>

<div class="container">

<!-- 에이전트 소개 -->
<div class="section">
    <h2>4개의 에이전트, 하나의 시스템</h2>
    <p class="lead">각 에이전트가 고유한 역할을 담당합니다. 오케스트레이터(라우터)가 학생의 메시지를 분석해서
    적절한 에이전트에게 전달합니다. 하나의 모델이 모든 걸 하는 게 아니라, 각각의 역할에 최적화되어 있습니다.</p>
    <div class="agents">
        <div class="agent-card">
            <h3>프로필 에이전트</h3>
            <p>대화를 통해 신규 사용자를 온보딩합니다. 이름, 전공, 수업, 관심사, 스케줄을
            자연어에서 추출합니다. 수강표 이미지를 올리면 Vision AI가 과목 정보를 자동으로 읽어냅니다.</p>
            <span class="tag">Claude Sonnet &mdash; 자연어 이해</span>
        </div>
        <div class="agent-card green">
            <h3>크로스레퍼런스 에이전트</h3>
            <p>매칭의 핵심입니다. '화요일 오후에 농구 하고 싶어' 같은 요청을 파싱해서
            관심사, 수업, 시간대 겹침, 학년 유사성 4가지 기준으로 점수를 매기고 순위를 매깁니다.
            매칭 결과는 피드백되어 향후 스코어링을 개선합니다.</p>
            <span class="tag">Claude Sonnet &mdash; 조건 파싱 + 스코어링</span>
        </div>
        <div class="agent-card orange">
            <h3>액션 에이전트</h3>
            <p>실제 행동을 실행합니다: 앱에서 그룹채팅을 생성하고, 환영 메시지를 보내고,
            매칭된 학생들에게 푸시 알림을 전송합니다.</p>
            <span class="tag">LLM 없음 &mdash; 앱 API 직접 호출</span>
        </div>
        <div class="agent-card purple">
            <h3>체크인 에이전트</h3>
            <p>스케줄에 따라 자동 실행됩니다 (사용자 요청 없이). 점심시간이나 시험 전에
            맞춤형 메시지를 보냅니다 &mdash; 'MECH301 중간고사가 7일 남았는데 스터디 그룹 만들어줄까?'
            방해금지 시간을 존중합니다.</p>
            <span class="tag">스케줄 기반 &mdash; 능동적 참여 유도</span>
        </div>
    </div>
</div>

<!-- 아키텍처 -->
<div class="section">
    <h2>앱과의 연동 구조</h2>
    <div class="arch-container">
        <div class="arch-row">
            <div class="arch-box">귀사 앱<span class="caption">사용자 메시지 전송</span></div>
            <div class="arch-arrow">&rarr;</div>
            <div class="arch-box blue">REST API<span class="caption">FastAPI 게이트웨이</span></div>
            <div class="arch-arrow">&rarr;</div>
            <div class="arch-box">오케스트레이터<span class="caption">의도 파악, 에이전트 선택</span></div>
            <div class="arch-arrow">&rarr;</div>
            <div class="arch-box blue">귀사 앱 API<span class="caption">채팅 생성, 알림 전송</span></div>
        </div>
        <div class="arch-agents">
            <div class="arch-agent">프로필 에이전트<span class="sub">사용자 프로필 구축</span></div>
            <div class="arch-agent">크로스레퍼런스<span class="sub">매칭 수행</span></div>
            <div class="arch-agent">액션 에이전트<span class="sub">그룹 생성</span></div>
            <div class="arch-agent">체크인 에이전트<span class="sub">스케줄 기반 연락</span></div>
        </div>
        <div class="arch-feedback">
            피드백 루프: 매칭 확인 및 사용자 반응이 크로스레퍼런스 에이전트로 돌아가서
            어떤 매칭이 잘 되었는지 학습하고, 향후 추천 품질을 개선합니다.
        </div>
        <div class="arch-note">
            연동 인터페이스: <span class="api-badge">POST /chat</span>
            <span class="api-badge">POST /syllabus</span>
            <span class="api-badge">PUT /checkin/preferences</span>
            + 콜백 웹훅 3개
        </div>
    </div>
</div>

<!-- 배포 옵션 -->
<div class="section">
    <h2>배포 옵션</h2>
    <p class="lead">LLM 레이어는 완전히 교체 가능합니다. 클라우드 API, 프라이빗 클라우드, 완전 로컬 중 우선순위에 따라 선택하세요.</p>
    <div class="deploy-grid">
        <div class="deploy-card recommended">
            <span class="rec-badge">MVP 추천</span>
            <h3>클라우드 API</h3>
            <p>Claude API를 직접 사용합니다. 최고 품질, 인프라 관리 불필요, 사용량 기반 과금.
            학생 데이터는 모델 학습에 사용되지 않습니다. 빠른 검증에 적합합니다.</p>
            <div class="pros">+ 최고 품질, 즉시 셋업, 무제한 확장</div>
            <div class="cons">&minus; 토큰당 비용 (~$3-15/M), 데이터가 외부 전송</div>
        </div>
        <div class="deploy-card">
            <h3>프라이빗 클라우드</h3>
            <p>AWS Bedrock 또는 Google Vertex를 통해 자체 클라우드 환경에서 Claude를 실행합니다.
            동일한 품질, 데이터는 외부로 나가지 않습니다.</p>
            <div class="pros">+ 동일 품질, 데이터 자체 클라우드 내 보관</div>
            <div class="cons">&minus; 클라우드 계정 설정 필요, 약간 높은 비용</div>
        </div>
        <div class="deploy-card">
            <h3>완전 로컬</h3>
            <p>Llama, Mistral 등 오픈소스 모델을 Mac Mini나 GPU 서버에서 실행합니다.
            API 비용 제로, 데이터 완전 통제. LangChain이 모델 레이어를 추상화하므로
            코드 한 줄만 바꾸면 됩니다.</p>
            <div class="pros">+ 비용 제로, 완전한 프라이버시, 네트워크 독립</div>
            <div class="cons">&minus; 복잡한 작업에서 품질 저하, 동시 처리 제한</div>
        </div>
    </div>
</div>

<!-- 데모 -->
<div class="section">
    <h2>실제 동작</h2>
    <p class="lead" style="margin-bottom:12px;">학생이 대화로 온보딩하면 시스템이 매칭합니다. 양식 없이, 자연스럽게.</p>
    <div class="chat-demo">
        <div class="msg user">안녕하세요, 저는 기계공학 대학원생 주석이에요</div>
        <div class="msg bot">반갑습니다! 이번 학기 어떤 수업 듣고 있어요?
            <div class="tag-intent">온보딩</div></div>
        <div class="msg user">MECH301이랑 MATH301 듣고 있어요. 농구, 피클볼, 코딩 좋아해요.</div>
        <div class="msg bot">좋아요! 보통 언제 시간 있어요?
            <div class="tag-intent">온보딩</div></div>
        <div class="msg user">화요일 3-5시, 금요일 2시 이후요</div>
        <div class="msg bot">프로필 완성! 이 정보로 좋은 매칭을 찾아드릴게요.
            <div class="tag-intent">온보딩</div></div>
        <div class="msg user">화요일 오후에 농구 하고 싶어</div>
        <div class="msg bot">농구 매칭 3명 찾았어요!<br>
            1. <strong>Alice Kim</strong> (100%) &mdash; 농구, 화 2-5시 가능<br>
            2. <strong>Bob Martinez</strong> (100%) &mdash; 농구, 화 3-6시 가능<br>
            3. <strong>Carol Zhang</strong> (67%) &mdash; 농구, 화 1-4시 가능<br><br>
            그룹채팅 만들어줄까요?
            <div class="tag-intent">매칭 요청</div></div>
    </div>
    <div class="checkin-box">
        <div class="label">봇이 먼저 연락 &mdash; 화요일 점심시간</div>
        <p>주석님! 오늘 오후 3-5시에 시간 있네요. 농구 같이 할 사람 찾아줄까요?
        같은 시간대에 가능한 학생들이랑 매칭해드릴 수 있어요.</p>
    </div>
    <div class="checkin-box exam">
        <div class="label">봇이 먼저 연락 &mdash; 중간고사 7일 전</div>
        <p>MECH301 중간고사가 다음 주 화요일이에요. 같은 수업 듣는 학생들이랑
        스터디 그룹 만들어드릴까요? Bob Martinez가 같은 수업 듣고 비슷한 시간에 가능해요.</p>
    </div>
</div>

<!-- 연동 작업량 -->
<div class="section">
    <h2>연동에 필요한 작업</h2>
    <ol class="checklist">
        <li><span class="task">채팅 메시지를 <span class="api-badge">POST /chat</span>으로 포워딩</span><span class="est">~1시간</span></li>
        <li><span class="task">콜백 3개 구현: <code>create_group_chat</code>, <code>send_message</code>, <code>send_notification</code></span><span class="est">~2-4시간</span></li>
        <li><span class="task">수강표 업로드 연동 <span class="api-badge">POST /syllabus</span></span><span class="est">~1시간</span></li>
        <li><span class="task">체크인 설정 연동 <span class="api-badge">PUT /checkin/preferences</span></span><span class="est">~30분</span></li>
        <li><span class="task">배포 (Docker 컨테이너 1개)</span><span class="est">~1시간</span></li>
    </ol>
    <div class="total-row">
        <span>총 작업량</span>
        <span>~하루</span>
    </div>
</div>

<!-- 기술 스택 -->
<div class="section">
    <h2>기술 스택</h2>
    <table>
        <tr><th>구성요소</th><th>기술</th><th>선택 이유</th></tr>
        <tr><td>오케스트레이터</td><td>LangGraph</td><td>결정적 라우팅 &mdash; 디버깅, 확장, 테스트 용이</td></tr>
        <tr><td>LLM</td><td>Claude Sonnet + Haiku</td><td>Sonnet은 이해력, Haiku는 빠르고 저렴한 의도 분류</td></tr>
        <tr><td>API</td><td>FastAPI</td><td>비동기, <code>/docs</code>에서 자동 생성 문서 제공</td></tr>
        <tr><td>매칭</td><td>다중 기준 스코어링</td><td>관심사 + 수업 + 스케줄 + 학년, 0-100% 정규화</td></tr>
        <tr><td>저장소</td><td>Postgres + pgvector</td><td>구조화 쿼리 + 시맨틱 검색을 하나의 DB에서</td></tr>
        <tr><td>스케줄러</td><td>APScheduler</td><td>인프로세스 실행, 체크인용 추가 인프라 불필요</td></tr>
    </table>
</div>

<!-- 프라이버시 -->
<div class="section">
    <h2>프라이버시 기본 설계</h2>
    <div class="privacy-grid">
        <div class="privacy-item">사용자가 공개 범위를 직접 제어 (스케줄, 관심사, 나이)</div>
        <div class="privacy-item">'검색 가능' 토글로 전체 매칭에서 숨김 가능</div>
        <div class="privacy-item">방해금지 시간 &mdash; 밤에는 메시지 안 보냄</div>
        <div class="privacy-item">체크인 빈도 사용자별 설정 가능</div>
        <div class="privacy-item">명시적 동의 없이 데이터 공유 없음</div>
        <div class="privacy-item">FERPA 대비 동의 아키텍처</div>
    </div>
</div>

</div>

<div class="footer">Claude + LangGraph로 제작</div>

</body>
</html>"""


def main():
    parser = argparse.ArgumentParser(description="한국어 피치 HTML 생성")
    parser.add_argument("-o", "--output", default="pitch_kr.html",
                        help="출력 파일 경로 (기본값: pitch_kr.html)")
    args = parser.parse_args()

    html_content = generate_html()

    output_path = os.path.join(os.path.dirname(__file__), args.output)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html_content)

    print(f"한국어 피치 페이지 생성 완료: {output_path}")
    print(f"브라우저에서 열기: file://{os.path.abspath(output_path)}")


if __name__ == "__main__":
    main()
