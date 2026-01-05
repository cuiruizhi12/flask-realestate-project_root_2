/* ============================================================
   File: ai_translate.js
   Description: 번역 페이지 전용 JavaScript
   ============================================================ */

/* ------------------------------
   1. 언어 선택(active) 처리
--------------------------------*/

// 입력 언어 선택
document.querySelectorAll("#source-lang .lang-btn").forEach(btn => {
    btn.addEventListener("click", () => {
        document.querySelectorAll("#source-lang .lang-btn").forEach(b => b.classList.remove("active"));
        btn.classList.add("active");
    });
});

// 출력 언어 선택
document.querySelectorAll("#target-lang .lang-btn").forEach(btn => {
    btn.addEventListener("click", () => {
        document.querySelectorAll("#target-lang .lang-btn").forEach(b => b.classList.remove("active"));
        btn.classList.add("active");
    });
});


/* ------------------------------
   2. 선택된 언어 가져오기 함수
--------------------------------*/
function getSelectedLangs() {
    const source = document.querySelector("#source-lang .lang-btn.active").dataset.lang;
    const target = document.querySelector("#target-lang .lang-btn.active").dataset.lang;
    return { source, target };
}


/* ------------------------------
   3. 번역 요청 실행
--------------------------------*/
async function translateText() {
    const inputText = document.querySelector("#inputText").value.trim();

    if (!inputText) {
        alert("번역할 문장을 입력해주세요.");
        return;
    }

    const { source, target } = getSelectedLangs();

    // Flask 라우트 호출 (POST)
    const response = await fetch("/translate/run", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            text: inputText,
            source_lang: source,
            target_lang: target
        })
    });

    const result = await response.json();

    // 결과 출력
    document.querySelector("#resultText").textContent = result.translated_text;
}


/* ------------------------------
   4. 번역하기 버튼 연결
--------------------------------*/
document.querySelector("#translateBtn").addEventListener("click", translateText);
