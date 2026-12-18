const countEl = document.getElementById("finger-count");
const statusBadge = document.getElementById("status-badge");
const handLabelEl = document.getElementById("hand-label");
const indicators = document.querySelectorAll(".indicator");

async function fetchFingerCount() {
    try {
        const response = await fetch("/finger_count", { cache: "no-store" });
        if (!response.ok) return;

        const data = await response.json();
        const count = Number.isInteger(data.count) ? data.count : 0;

        countEl.textContent = count;

        if (data.detected) {
            statusBadge.textContent = "Tangan Terdeteksi";
            statusBadge.className = "badge active";
            handLabelEl.textContent =
                data.hand_label === "Right"
                    ? "Kanan"
                    : data.hand_label === "Left"
                    ? "Kiri"
                    : "-";
        } else {
            statusBadge.textContent = "Menunggu tangan...";
            statusBadge.className = "badge idle";
            handLabelEl.textContent = "-";
        }

        indicators.forEach((el) => {
            const idx = Number(el.dataset.index);
            el.classList.toggle("on", idx <= count);
        });
    } catch (err) {
        // Ignore transient polling errors
    }
}

setInterval(fetchFingerCount, 120);
fetchFingerCount();
