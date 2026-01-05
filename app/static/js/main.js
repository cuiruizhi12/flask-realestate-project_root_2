/* ============================================================
   File: static/js/main.js
   Description:
   - HERO 캐러셀
   - 생성형 AI Swiper
   - 전월세 / 정책 Swiper
   - 🔥 Footer 메뉴 바로가기 드롭다운 제어
============================================================ */

window.addEventListener("load", function () {

    /* ============================================================
       HERO 캐러셀
    ============================================================ */
    const heroCarousel = document.getElementById("heroCarousel");
    if (heroCarousel) {
        new bootstrap.Carousel(heroCarousel, {
            interval: 3500,
            ride: "carousel",
            pause: false
        });
    }

    /* ============================================================
       생성형 AI Swiper
       - 메인 페이지 AI 서비스 가로 슬라이드
    ============================================================ */
    if (document.querySelector(".aiSwiper")) {
        new Swiper(".aiSwiper", {
            slidesPerView: 4,
            spaceBetween: 30,
            navigation: {
                nextEl: ".aiSwiper .swiper-button-next",
                prevEl: ".aiSwiper .swiper-button-prev",
            },
            loop: false,
            breakpoints: {
                1200: { slidesPerView: 4 },
                991:  { slidesPerView: 3 },
                768:  { slidesPerView: 2 },
                480:  { slidesPerView: 1 },
            }
        });
    }

    /* ============================================================
       전월세 / 정책 Swiper
    ============================================================ */
    if (document.querySelector(".previewSwiperHouse")) {
        new Swiper(".previewSwiperHouse", {
            slidesPerView: 4,
            spaceBetween: 20,
            navigation: {
                nextEl: ".preview-next",
                prevEl: ".preview-prev"
            }
        });
    }

    /* ============================================================
       Footer 메뉴 바로가기 드롭다운
    ============================================================ */
    const footerToggleBtn = document.getElementById("dropdownToggle");
    const footerDropdownMenu = document.getElementById("dropdownMenu");

    if (footerToggleBtn && footerDropdownMenu) {

        // 버튼 클릭 시 토글
        footerToggleBtn.addEventListener("click", function (e) {
            e.stopPropagation(); // 문서 클릭 이벤트 전파 차단
            footerDropdownMenu.classList.toggle("show");
        });

        // 드롭다운 내부 클릭 시 닫히지 않도록 처리
        footerDropdownMenu.addEventListener("click", function (e) {
            e.stopPropagation();
        });

        // 바깥 영역 클릭 시 닫기
        document.addEventListener("click", function () {
            footerDropdownMenu.classList.remove("show");
        });
    }

});
