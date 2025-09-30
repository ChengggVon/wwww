const map = L.map('map');
map.setView([24.1, 120.8], 9);

map.once('moveend', () => {
  map.panBy([300, 0], { animate: false });
});

L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
  attribution: '&copy; OpenStreetMap'
}).addTo(map);

const markerGroup = L.layerGroup().addTo(map);
const hospitalMap = {};
const icon = L.icon({
  iconUrl: "/static/img/hospital.png",
  iconSize: [60, 60]
});

const cityToHospitals = {};
hospitals.forEach(h => {
  if (!cityToHospitals[h.city]) cityToHospitals[h.city] = [];
  cityToHospitals[h.city].push(h);
  hospitalMap[h.name] = h;
});

const citySelect = document.getElementById("citySelect");
const hospitalSelect = document.getElementById("hospitalSelect");
const infoPanel = document.getElementById("info");

// 自動從 db 資料中生成城市清單
const cityList = Object.keys(cityToHospitals).sort((a, b) =>
  a.localeCompare(b, 'zh-Hant'));

cityList.forEach(city => {
  const opt = document.createElement("option");
  opt.value = city;
  opt.text = city;
  citySelect.appendChild(opt);
});

citySelect.addEventListener("change", () => {
  const city = citySelect.value;
  hospitalSelect.innerHTML = "";
  markerGroup.clearLayers();

  let showList = [];

  if (city === "ALL") {
    showList = cityList.flatMap(c => cityToHospitals[c] || []);
  } else {
    showList = cityToHospitals[city] || [];
  }

  showList.sort((a, b) => a.name.localeCompare(b.name, 'zh-Hant'));

  showList.forEach(h => {
    const opt = document.createElement("option");
    opt.value = h.name;
    opt.text = h.name;
    hospitalSelect.appendChild(opt);

    const marker = L.marker([h.lat, h.lon], { icon }).addTo(markerGroup);
    marker.bindPopup(`<b>${h.name}</b><br>${h.address}<br>${h.phone}`);
    marker.on("click", () => {
      infoPanel.innerHTML = `
        <b>${h.name}</b><br>
        電話：${h.phone}<br>
        地址：${h.address}
      `;
    });
  });

  if (markerGroup.getLayers().length > 0) {
    map.fitBounds(markerGroup.getBounds(), { padding: [30, 30] });
  }
});

function goToHospital() {
  const name = hospitalSelect.value;
  const h = hospitalMap[name];
  if (h) {
    map.setView([h.lat, h.lon], 15);
    infoPanel.innerHTML = `
      <b>${h.name}</b><br>
      電話：${h.phone}<br>
      地址：${h.address}
    `;
    
    markerGroup.eachLayer(marker => { // 自動打開該醫院的 popup 視窗
      const content = marker.getPopup()?.getContent() || "";
      if (content.includes(h.name)) {
        marker.openPopup();
      }
    });
  }
}

citySelect.value = "ALL";
citySelect.dispatchEvent(new Event("change"));