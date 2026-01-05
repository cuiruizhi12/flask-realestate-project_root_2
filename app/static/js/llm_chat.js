/* ============================================================
   File: static/js/llm_chat.js
   Description:
   - LLM 채팅 입력 처리
   - /api/llm/parse 호출
   - intent에 따라 자동 라우팅
============================================================ */

document.addEventListener("DOMContentLoaded", () => {

    const form = document.getElementById("llm-chat-form");
    const input = document.getElementById("llm-input");
    const resultBox = document.getElementById("llm-result");

    if (!form || !input) return;

    form.addEventListener("submit", async (e) => {
        e.preventDefault();

        const query = input.value.trim();
        if (!query) return;

        // 로딩 표시
        if (resultBox) {
            resultBox.innerText = "분석 중입니다...";
        }

        try {
            const response = await fetch("/api/llm/parse", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({ query })
            });

            const data = await response.json();

            // --------------------------------------------------
            // 페이지 이동
            // --------------------------------------------------
            if (data.action === "redirect" && data.url) {
                window.location.href = data.url;
                return;
            }

            // --------------------------------------------------
            // QA 응답 출력
            // --------------------------------------------------
            if (data.action === "qa" && resultBox) {
                resultBox.innerText =
                    "질문을 이해했지만, 해당 요청은 페이지 이동이 아닌 일반 질의입니다.";
            }

        } catch (err) {
            console.error(err);
            if (resultBox) {
                resultBox.innerText = "오류가 발생했습니다. 다시 시도해주세요.";
            }
        }
    });

});
