// ============================================================
// File: static/js/ai/qa.js
// Description:
// - LLM 질문 요청
// - 답변 출력
// - intent에 따라 버튼 표시 제어
// ============================================================

function askLLM() {
    const question = document.getElementById("questionInput").value.trim();

    if (!question) {
        alert("질문을 입력해 주세요.");
        return;
    }

    fetch("/llm/ask", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ question: question })
    })
    .then(res => res.json())
    .then(data => {
        // -----------------------------
        // 답변 영역 표시
        // -----------------------------
        const answerBox = document.getElementById("answerBox");
        const answerText = document.getElementById("answerText");
        const btnArea = document.getElementById("actionButtons");

        answerBox.style.display = "block";
        answerText.innerText = data.answer;

        // 버튼 영역 초기화
        btnArea.innerHTML = "";
        btnArea.style.display = "none";

        // -----------------------------
        // intent별 UI 처리
        // -----------------------------
        if (data.intent === "PREDICT_HOUSING") {
            const btn = document.createElement("button");
            btn.innerText = "전월세 예측 페이지로 이동";
            btn.onclick = () => {
                const params = new URLSearchParams(data.params).toString();
                window.location.href = `/predict/search?${params}`;
            };
            btnArea.appendChild(btn);
            btnArea.style.display = "block";
        }

        else if (data.intent === "POLICY_SEARCH") {
            const btn = document.createElement("button");
            btn.innerText = "정책 페이지로 이동";
            btn.onclick = () => {
                const params = new URLSearchParams(data.params).toString();
                window.location.href = `/support/policy?${params}`;
            };
            btnArea.appendChild(btn);
            btnArea.style.display = "block";
        }

        else if (data.intent === "ETC") {
            // ETC는 버튼 없음
            const guide = document.createElement("p");
            guide.innerText =
                "이 질문은 바로 이동할 페이지가 없습니다. " +
                "전월세 조건이나 이사 시기처럼 조금 더 구체적으로 질문해 주세요.";
            guide.style.color = "#6b7280"; // 톤다운 회색
            guide.style.marginTop = "10px";

            btnArea.appendChild(guide);
            btnArea.style.display = "block";
        }
    })
    .catch(err => {
        console.error(err);
        alert("요청 처리 중 오류가 발생했습니다.");
    });
}
