const animalShelters = {
  // 各縣市對應的動物收容所清單
  "新北市": [
    "新北市政府動物保護防疫處",
    "新北市新店區公立動物之家",
    "新北市板橋區公立動物之家",
    "新北市中和區公立動物之家",
    "新北市淡水區公立動物之家",
    "新北市瑞芳區公立動物之家",
    "新北市五股區公立動物之家",
    "新北市八里區公立動物之家",
    "新北市三芝區公立動物之家"
  ],
  "宜蘭縣": ["宜蘭縣流浪動物中途之家"],
  "桃園市": ["桃園市動物保護教育園區"],
  "新竹縣": ["新竹縣動物保護教育園區"],
  "苗栗縣": ["苗栗縣動物保護教育園區"],
  "臺中市": [
    "臺中市動物之家南屯園區",
    "臺中市動物之家后里園區"
  ],
  "彰化縣": ["彰化縣流浪狗中途之家"],
  "南投縣": ["南投縣公立動物收容"],
  "雲林縣": ["雲林縣流浪動物收容所"],
  "嘉義縣": ["嘉義縣動物保護教育園區"],
  "高雄市": [
    "高雄市壽山動物保護教育園區",
    "高雄市燕巢動物保護關愛園區"
  ],
  "屏東縣": [
    "屏東縣公立犬貓中途之家",
    "屏東縣動物之家"
  ],
  "臺東縣": ["臺東縣動物收容中心"],
  "花蓮縣": ["花蓮縣狗貓躍動園區"],
  "澎湖縣": ["澎湖縣流浪動物收容中心"],
  "基隆市": ["基隆市寵物銀行"],
  "新竹市": ["新竹市動物保護教育園區"],
  "嘉義市": ["嘉義市動物保護教育園區"],
  "臺南市": [
    "臺南市動物之家灣裡站",
    "臺南市動物之家善化站"
  ],
  "臺北市": ["臺北市動物之家"],
  "連江縣": ["連江縣流浪犬收容中心"],
  "金門縣": ["金門縣動物收容中心"]
};


// 更新「收容所」選單的函式，根據縣市(place)更新對應的收容所選項
function updateShelters(place) {
  const shelterSelect = document.getElementById('shelter'); // 取得收容所的 <select> 元素
  shelterSelect.innerHTML = '<option value="">--請選擇收容所--</option>';  // 先清空並放入預設提示選項

  if (!place) {
    // 沒選縣市，列出全部收容所
    const allShelters = Object.values(animalShelters).flat();
    allShelters.forEach(shelter => {
      const option = document.createElement('option');
      option.value = shelter;
      option.text = shelter;
      shelterSelect.appendChild(option);
    });
  } else if (animalShelters[place]) {
    // 有選縣市，只顯示該縣市收容所
    animalShelters[place].forEach(shelter => {
      const option = document.createElement('option');
      option.value = shelter;
      option.text = shelter;
      shelterSelect.appendChild(option);
    });
  }
}

// 監聽縣市改變事件
document.getElementById('place').addEventListener('change', function() {
  updateShelters(this.value);
});

// 頁面載入時，預設縣市空白，收容所顯示全部
window.addEventListener('DOMContentLoaded', () => {
  document.getElementById('place').value = '';  // 預設縣市空白
  updateShelters('');
});


document.addEventListener('DOMContentLoaded', function () {
    const cards = document.querySelectorAll('.card');
    const detailCard = document.getElementById('detailCard');
    const overlay = document.getElementById('overlay');
    const closeBtn = document.getElementById('closeBtn');

    const detailImg = document.getElementById('detailImg');
    const detailKind = document.getElementById('detailKind');
    const detailVariety = document.getElementById('detailVariety');
    const detailSex = document.getElementById('detailSex');
    const detailPlace = document.getElementById('detailPlace');
    const detailShelter = document.getElementById('detailShelter');
    const detailAge = document.getElementById('detailAge');
    const detailRemark = document.getElementById('detailRemark');
    const detailSubid = document.getElementById('detailSubid');

    // ⬇️ 新增欄位
    const detailColor = document.getElementById('detailColor');
    const detailSterilization = document.getElementById('detailSterilization');
    const detailBacterin = document.getElementById('detailBacterin');
    const detailFoundplace = document.getElementById('detailFoundplace');
    const detailOpendate = document.getElementById('detailOpendate');
    const detailAddress = document.getElementById('detailAddress');
    const detailTel = document.getElementById('detailTel');

    const noImageUrl = 'https://via.placeholder.com/300x200?text=No+Image';

    cards.forEach(card => {
        card.addEventListener('click', () => {
            let imgSrc = card.getAttribute('data-img') || '';
            const kind = card.getAttribute('data-kind') || '';

            // 判斷是否需要用預設圖片
            if (imgSrc === '' || imgSrc === noImageUrl) {
                if (kind === '狗') {
                    imgSrc = '/static/img/no_image_dog.png';
                } else if (kind === '貓') {
                    imgSrc = '/static/img/no_image_cat.png';
                } else {
                    imgSrc = '/static/img/no_image_other.png';
                }
            }

            detailImg.src = imgSrc;
            detailKind.textContent = kind;

            


            const detailImgLink = document.getElementById('detailImgLink');
            if (detailImgLink) {
              detailImgLink.href = card.getAttribute('data-img') || '#';
            }
            detailVariety.textContent = card.getAttribute('data-variety');
            
            const sex = card.getAttribute('data-sex');
            detailSex.textContent = sex === 'M' ? '公' : sex === 'F' ? '母' : '未知';

            detailPlace.textContent = card.getAttribute('data-place');
            detailShelter.textContent = card.getAttribute('data-shelter');
            const age = card.getAttribute('data-age');
            if (age === 'CHILD') {
              detailAge.textContent = '幼年';
            } else if (age === 'ADULT') {
              detailAge.textContent = '成年';
            } else {
              detailAge.textContent = '未知';
            }

            detailRemark.textContent = card.getAttribute('data-remark');
            detailSubid.textContent = card.getAttribute('data-subid');

            // ⬇️ 新增欄位設定
            detailColor.textContent = card.getAttribute('data-color');

            // 將 T/F 轉換為 是/否
            const sterilization = card.getAttribute('data-sterilization');
            detailSterilization.textContent = sterilization === 'T' ? '是' : '否';

            const bacterin = card.getAttribute('data-bacterin');
            detailBacterin.textContent = bacterin === 'T' ? '是' : '否';

            detailFoundplace.textContent = card.getAttribute('data-foundplace');
            detailOpendate.textContent = card.getAttribute('data-opendate');
            document.getElementById('detailDays').textContent = calculateDays(card.getAttribute('data-opendate'));
            detailAddress.textContent = card.getAttribute('data-address');
            detailTel.textContent = card.getAttribute('data-tel');

            overlay.style.display = 'flex';
            detailCard.style.display = 'flex';
        });
    });

    function closeDetail() {
        overlay.style.display = 'none';
        detailCard.style.display = 'none';
    }


    closeBtn.addEventListener('click', closeDetail);
    overlay.addEventListener('click', closeDetail);
});


function calculateDays(openDateStr) {
    if (!openDateStr) return '未知'; // 如果沒有日期資料，回傳 '未知'
    const openDate = new Date(openDateStr); // 將字串轉成日期物件
    const today = new Date(); // 取得今天的日期
    const diffTime = today - openDate; // 相差的毫秒數
    const diffDays = Math.floor(diffTime / (1000 * 60 * 60 * 24)); // 換算成天數
    return `${diffDays} 天`;
}

