// ============================================================
// File Path: app/static/js/predict_map.js
// Description:
// - 카카오 지도 기반 매물 표시
// - 매물 클릭 시 pkl 기반 실시간 예측 호출
// - Chart.js 그래프 렌더링
// ============================================================

let map, clusterer;
let markers = [];
let chart = null;

// ------------------------------------------------------------
// 지도 초기화
// ------------------------------------------------------------
function initMap() {
    const container = document.getElementById("map");

    map = new kakao.maps.Map(container, {
        center: new kakao.maps.LatLng(37.5665, 126.9780),
        level: 9
    });

    clusterer = new kakao.maps.MarkerClusterer({
        map: map,
        averageCenter: true,
        minLevel: 6
    });

    loadProperties();
    kakao.maps.event.addListener(map, "idle", loadProperties);
}

// ------------------------------------------------------------
// bounds 기반 매물 로드
// ------------------------------------------------------------
function loadProperties() {
    const bounds = map.getBounds();
    const sw = bounds.getSouthWest();
    const ne = bounds.getNorthEast();

    fetch("/predict/api/properties_in_bounds", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            south: sw.getLat(),
            west: sw.getLng(),
            north: ne.getLat(),
            east: ne.getLng()
        })
    })
    .then(res => res.json())
    .then(data => renderProperties(data))
    .catch(err => {
        console.error("[ERROR] 매물 로드 실패", err);
    });
}

// ------------------------------------------------------------
// 매물 렌더링
// ------------------------------------------------------------
function renderProperties(data) {
    const list = document.getElementById("property-list");
    const count = document.getElementById("result-count");

    list.innerHTML = "";
    count.textContent = Array.isArray(data) ? data.length : 0;

    clusterer.clear();
    markers.forEach(m => m.setMap(null));
    markers = [];

    if (!Array.isArray(data)) return;

    data.forEach(item => {
        if (!item.latitude || !item.longitude) return;

        const pos = new kakao.maps.LatLng(item.latitude, item.longitude);
        const marker = new kakao.maps.Marker({ position: pos });

        kakao.maps.event.addListener(marker, "click", () => {
            showPrediction(item);
        });

        markers.push(marker);
        clusterer.addMarker(marker);

        const card = document.createElement("div");
        card.className = "property-card";
        card.innerHTML = `
            <div class="property-title">${item.building_name || "이름 없음"}</div>
            <div class="property-meta">${item.area}㎡ · ${item.floor}층</div>
            <div class="property-meta">최근 거래일: ${item.contract_date || "-"}</div>
            <div class="property-price">
                ${(item.deposit || 0).toLocaleString()}만원
            </div>
        `;

        card.onclick = () => showPrediction(item);
        list.appendChild(card);
    });
}

// ------------------------------------------------------------
// 실시간 예측 + 그래프 표시
// ------------------------------------------------------------
function showPrediction(item) {
    const panel = document.getElementById("graph-panel");
    panel.style.display = "block";

    const ctx = document.getElementById("predictionChart");
    if (chart) chart.destroy();

    const rentType =
        item.rent_type === "jeonse" ? "jeonse" : "wolse";

    const params = new URLSearchParams({
        area_m2: item.area,
        floor: item.floor,
        build_year: item.build_year,
        gu: item.gu || "은평구",
        y_quarter: 20261,
        rent_type: item.rent_type === "전세" ? "jeonse" : "wolse"
    });

    fetch(`/predict/api/realtime_predict?${params.toString()}`)
        .then(res => res.json())
        .then(result => {
            let value = 0;

            if (rentType === "jeonse") {
                value = result.jeonse;
            } else {
                value = result.monthly_rent;
            }

            chart = new Chart(ctx, {
                type: "line",
                data: {
                    labels: ["2026 Q1"],
                    datasets: [{
                        label: "예측 금액 (만원)",
                        data: [value],
                        borderColor: "#1b64da",
                        backgroundColor: "rgba(27,100,218,0.15)",
                        fill: true,
                        tension: 0.4
                    }]
                },
                options: {
                    plugins: {
                        legend: { display: false }
                    },
                    scales: {
                        y: {
                            ticks: {
                                callback: v => v.toLocaleString() + "만원"
                            }
                        }
                    }
                }
            });
        })
        .catch(err => {
            console.error("[ERROR] 예측 실패", err);
            alert("예측 데이터를 불러오지 못했습니다.");
        });
}

// ------------------------------------------------------------
// 카카오 지도 로드
// ------------------------------------------------------------
kakao.maps.load(initMap);
