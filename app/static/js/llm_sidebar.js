// static/js/ai/llm_sidebar.js
function toggleLLMSidebar() {
    const sidebar = document.getElementById("llmSidebar");
    const wrapper = document.getElementById("page-wrapper");
    sidebar.classList.toggle("open");
    wrapper.classList.toggle("llm-pushed");
}

function submitLLMQuestion() {
    const input = document.getElementById("llmQuestionInput");
    const chat = document.getElementById("llmChatHistory");
    const question = input.value.trim();

    if (!question) return;

    // 사용자 메시지 카드 추가
    const userCard = document.createElement("div");
    userCard.className = "llm-card llm-card-user";
    userCard.innerText = question;
    chat.appendChild(userCard);

    // 로딩 카드
    const loadingCard = document.createElement("div");
    loadingCard.className = "llm-card llm-card-system";
    loadingCard.innerText = "부동산 전문 AI가 생각 중입니다...";
    chat.appendChild(loadingCard);

    chat.scrollTop = chat.scrollHeight;
    input.value = "";

    // API 호출
    fetch("/api/realestate/consult", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: question })
    })
    .then(res => res.json())
    .then(data => {
        loadingCard.remove();
        const aiCard = document.createElement("div");
        aiCard.className = "llm-card llm-card-system";
        aiCard.innerHTML = data.answer.replace(/\n/g, "<br>");
        chat.appendChild(aiCard);
        chat.scrollTop = chat.scrollHeight;
    })
    .catch(err => {
        loadingCard.innerText = "오류 발생: 다시 시도해주세요.";
    });
}