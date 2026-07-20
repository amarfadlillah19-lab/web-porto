document.addEventListener("DOMContentLoaded", function () {
    // =============================
    // Typewriter Effect
    // =============================
    const typewriterEl = document.getElementById("typewriter");
    if (typewriterEl) {
        const text = typewriterEl.getAttribute("data-text") || "Frontend Developer & Python Flask Developer.";
        let i = 0;

        function typeWriter() {
            if (i < text.length) {
                typewriterEl.textContent += text.charAt(i);
                i++;
                setTimeout(typeWriter, 40);
            } else {
                setInterval(function () {
                    typewriterEl.classList.toggle("border-transparent");
                }, 500);
            }
        }

        setTimeout(typeWriter, 500);
    }
});
