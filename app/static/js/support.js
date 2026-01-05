// ============================================================
// File: static/js/support.js
// Description:
// - 정부지원 정책 Swiper 초기화
// - Youth / Newlywed Swiper 분리
// ============================================================

document.addEventListener("DOMContentLoaded", function () {

    /**
     * Swiper 초기화 공통 함수
     * @param {string} selector - Swiper 컨테이너 클래스
     */
    function initSwiper(selector) {
        const el = document.querySelector(selector);

        if (!el) {
            console.warn("[Swiper] element not found:", selector);
            return;
        }

        // 이미 Swiper가 초기화된 경우 중복 방지
        if (el.swiper) {
            return;
        }

        new Swiper(el, {
            slidesPerView: 3,
            spaceBetween: 32,
            speed: 500,

            navigation: {
                nextEl: el.querySelector(".swiper-button-next"),
                prevEl: el.querySelector(".swiper-button-prev"),
            },

            breakpoints: {
                0: {
                    slidesPerView: 1,
                },
                768: {
                    slidesPerView: 2,
                },
                1200: {
                    slidesPerView: 3,
                }
            }
        });
    }

    // =========================================================
    // Swiper 실행
    // =========================================================
    initSwiper(".sp-swiper-youth");
    initSwiper(".sp-swiper-newlywed");
});
