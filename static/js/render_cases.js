document.addEventListener("DOMContentLoaded", () => {
  fetch("/data/reported_cases.json")
    .then((res) => res.json())
    .then((data) => {
      const container = document.getElementById("reported-cases-list");
      container.innerHTML = "";

      data.reverse().forEach((item, index) => {
        const card = document.createElement("div");
        card.className = "case-card";

        const truncatedText = item.text.replace(/\n/g, "<br>");
        const fullTextId = `full-text-${index}`;

        card.innerHTML = `
          <img src="${item.image_url}" class="case-image" alt="stray animal">
          <div class="case-content">
            <p class="case-class">🐾 <strong>類別：</strong><span>${item.class}</span></p>
            <p class="case-text" id="${fullTextId}">${truncatedText}</p>
            <button class="toggle-button" onclick="toggleText('${fullTextId}', this)">顯示更多</button>
            <a class="case-map" target="_blank" href="https://www.google.com/maps?q=${item.lat},${item.lng}">📍 查看地點</a>
            <p class="case-time">📅 ${item.timestamp}</p>
          </div>
        `;

        container.appendChild(card);
      });
    });
});

function toggleText(id, btn) {
  const p = document.getElementById(id);
  p.classList.toggle("expanded");
  btn.textContent = p.classList.contains("expanded") ? "顯示較少" : "顯示更多";
}
