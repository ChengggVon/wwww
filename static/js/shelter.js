const map = L.map('map');
map.fitBounds([
  [22.0, 119.5],
  [25.5, 122.2]
]);

map.once('moveend', () => {
  map.panBy([300, 0], { animate: false });  // 右移 200px
});

L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
  attribution: '&copy; OpenStreetMap'
}).addTo(map);

const markerGroup = L.layerGroup().addTo(map);
const shelterMap = {};
const icon = L.icon({
  iconUrl: "/static/img/shelter.png",
  iconSize: [90, 90]
});

const cityToShelters = {};
shelters.forEach(s => {
  if (!cityToShelters[s.city]) cityToShelters[s.city] = [];
  cityToShelters[s.city].push(s);
  shelterMap[s.name] = s;
});

const citySelect = document.getElementById("citySelect");
const shelterSelect = document.getElementById("shelterSelect");
const infoPanel = document.getElementById("info");

const cityNames = {
  "63000": "臺北市", "10013": "屏東縣", "10007": "彰化縣", "10016": "澎湖縣", "09020": "金門縣", "09007": "連江縣",
  "64000": "高雄市", "67000": "臺南市", "10010": "嘉義縣", "10020": "嘉義市",
  "10014": "臺東縣", "10015": "花蓮縣", "10002": "宜蘭縣", "10008": "南投縣", "66000": "臺中市",
  "10005": "苗栗縣", "10004": "新竹縣", "10018": "新竹市", "68000": "桃園市",
  "65000": "新北市", "10017": "基隆市"
};

const cityOrder = [
  "63000", "65000", "10017", "68000", "10004", "10018",
  "10005", "66000", "10007", "10008", "10010", "10020",
  "67000", "64000", "10013", "10002", "10015", "10014",
  "09007", "09020", "10016"
];

cityOrder.forEach(code => {
  if (cityToShelters[code]) {
    const opt = document.createElement("option");
    opt.value = code;
    opt.text = cityNames[code] || code;
    citySelect.appendChild(opt);
  }
});

citySelect.addEventListener("change", () => {
  const city = citySelect.value;
  shelterSelect.innerHTML = "";
  markerGroup.clearLayers();

  let showShelters = [];
  if (city === "ALL") {
    cityOrder.forEach(code => {
      if (cityToShelters[code]) {
        showShelters = showShelters.concat([...cityToShelters[code]].sort((a, b) =>
          a.name.localeCompare(b.name, 'zh-Hant')));
      }
    });
  } else {
    showShelters = [...cityToShelters[city]].sort((a, b) =>
      a.name.localeCompare(b.name, 'zh-Hant'));
  }

  showShelters.forEach(s => {
    const opt = document.createElement("option");
    opt.value = s.name;
    opt.text = s.name;
    shelterSelect.appendChild(opt);

    const marker = L.marker([s.lat, s.lon], { icon }).addTo(markerGroup);
    marker.bindPopup(
      `<b>${s.name}</b><br>${s.address}<br>${s.phone}`,
      { maxWidth: 500, minWidth: 300 }
    );
    marker.on("click", () => {
      toggleMapAndCharts(s.name);
      infoPanel.innerHTML = `
        <b>${s.name}</b><br>
        電話：${s.phone}<br>
        地址：${s.address}<br>
        開放時間：${s.opening_hours || "未提供"}<br>
      `;
    });
  });

  map.fitBounds([
    [22.0, 119.5],
    [25.5, 122.2]
  ]);
});

function goToShelter() {
  const name = shelterSelect.value;
  const s = shelterMap[name];
  if (s) {
    map.setView([s.lat, s.lon], 11);
    infoPanel.innerHTML = `
      <b>${s.name}</b><br>
      電話：${s.phone}<br>
      地址：${s.address}<br>
      開放時間：${s.opening_hours || "未提供"}<br>
    `;

    markerGroup.eachLayer(marker => {
      const content = marker.getPopup()?.getContent() || "";
      if (content.includes(s.name)) {
        marker.openPopup();
      }
    });
  }
}
citySelect.value = "ALL";
citySelect.dispatchEvent(new Event("change"));

// 假設地圖與搜尋欄相關程式不變，這裡專注於圖表互動邏輯

let selectedShelter = null;

function toggleMapAndCharts(shelterName) {
  const main = document.querySelector("main");
  const panel = document.getElementById("chart-panel");

  const isSame = (selectedShelter === shelterName);
  selectedShelter = isSame ? null : shelterName;

  main.classList.toggle("map-collapsed", !isSame);
  panel.classList.toggle("showing", !isSame);

  if (!isSame) {
    setTimeout(() => {
      fetch(`/shelter_stats?shelter=${encodeURIComponent(shelterName)}`)
        .then(res => res.json())
        .then(data => updateCharts(data));
    }, 500);
  }
}

function updateCharts(data) {
  // --- 花色圓餅圖 ---
  const pieLabels = data.pie.map(d => d.kind);
  const pieValues = data.pie.map(d => d.count);
  const pieColors = ["#facc15", "#fb923c", "#60a5fa", "#34d399", "#c084fc", "#fdba74", "#4ade80", "#f87171"];

  const pieTrace = {
    labels: pieLabels,
    values: pieValues,
    type: "pie",
    marker: { colors: pieColors },
    textinfo: "label+percent",
    hoverinfo: "label+value+percent"
  };

  Plotly.react("pieChart", [pieTrace], {
    title: "花色分布統計",
    responsive: true,
    margin: { t: 40, l: 20, r: 20, b: 20 },
    transition: {
    duration: 500,
    easing: "cubic-in-out"
    }
  });

  // --- 年度收容折線圖 ---
  const months = data.line.months;
  const lines = data.line.series.map(s => ({
    x: months,
    y: s.data,
    name: s.label,
    type: "scatter",
    mode: "lines+markers",
    line: { shape: "linear" }
  }));

  Plotly.react("lineChart", lines, {
    title: "近一年收容趨勢（貓 / 狗 / 其他）",
    xaxis: { title: "月份" },
    yaxis: { title: "數量" },
    legend: { orientation: "h", x: 0.5, xanchor: "center", y: -0.2 },
    margin: { t: 50, b: 60 },
    transition: {
    duration: 500,
    easing: "cubic-in-out"
    }
  });
}