/* =========================================================
 File: static/js/ai/llm_sidebar.js
 Description:
 - LLM 사이드바 토글 (전역)
========================================================= */
function toggleLLMSidebar() {
    const sidebar = document.getElementById("llmSidebar");
    const wrapper = document.getElementById("page-wrapper");

    sidebar.classList.toggle("open");
    wrapper.classList.toggle("llm-pushed");
}

function submitLLMQuestion() {
    const input = document.getElementById("llmQuestionInput");
    const chat = document.getElementById("llmChatArea");

    const question = input.value.trim();
    if (!question) return;

    // 사용자 카드
    const userCard = document.createElement("div");
    userCard.className = "llm-card";
    userCard.innerText = question;
    chat.appendChild(userCard);

    // 임시 AI 응답 카드
    const aiCard = document.createElement("div");
    aiCard.className = "llm-card llm-card-system";
    aiCard.innerText = "AI가 질문을 분석 중입니다...";
    chat.appendChild(aiCard);

    chat.scrollTop = chat.scrollHeight;
    input.value = "";
}
