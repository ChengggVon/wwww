function showDetail(element) {
  const popup = document.getElementById('popup');
  popup.style.display = 'flex';

  let imgSrc = element.getAttribute('data-img') || '';
  const noImageUrl = 'https://via.placeholder.com/300x200?text=No+Image';

  const kind = element.getAttribute('data-kind'); // 取得浪浪種類
  let defaultLocalImage = '/static/img/no_image_other.png'; // 預設是「其他」

  if (kind === '狗') {
    defaultLocalImage = '/static/img/no_image_dog.png';
  } else if (kind === '貓') {
    defaultLocalImage = '/static/img/no_image_cat.png';
  }

  if (imgSrc === '' || imgSrc === noImageUrl) {
    imgSrc = defaultLocalImage;
  }

  const popupImg = document.getElementById('popup-img');
  const popupImgLink = document.getElementById('popup-img-link');

  popupImg.src = imgSrc;
  popupImg.alt = element.getAttribute('data-title') || '待命名浪浪';
  popupImgLink.href = imgSrc;


  document.getElementById('popup-title').textContent = element.getAttribute('data-title') || '待命名浪浪';
  document.getElementById('popup-kind').textContent = element.getAttribute('data-kind') || '';
  document.getElementById('popup-variety').textContent = (element.getAttribute('data-variety') || '').trim();
  document.getElementById('popup-sex').textContent = element.getAttribute('data-sex') === 'F' ? '女孩' : '男孩';
  document.getElementById('popup-bodytype').textContent = element.getAttribute('data-bodytype') || '';
  document.getElementById('popup-colour').textContent = element.getAttribute('data-colour') || '';
  document.getElementById('popup-age').textContent = element.getAttribute('data-age') === 'CHILD'?'幼年':'成年';
  document.getElementById('popup-sterilization').textContent = element.getAttribute('data-sterilization') === 'T' ? '是' : '否';
  document.getElementById('popup-bacterin').textContent = element.getAttribute('data-bacterin') === 'T' ? '是' : '否';
  document.getElementById('popup-foundplace').textContent = element.getAttribute('data-foundplace') || '';
  document.getElementById('popup-shelter-name').textContent = element.getAttribute('data-shelter-name') || '';
  document.getElementById('popup-shelter-address').textContent = element.getAttribute('data-shelter-address') || '';
  document.getElementById('popup-shelter-tel').textContent = element.getAttribute('data-shelter-tel') || '';
  document.getElementById('popup-opendate').textContent = element.getAttribute('data-opendate') || '';
  document.getElementById('popup-subid').textContent = element.getAttribute('data-subid');
}


const popup = document.getElementById('popup');

// 點擊 popup (遮罩層) 時判斷是否關閉視窗
popup.addEventListener('click', function(e) {
  
  if (e.target === popup) {
    popup.style.display = 'none';
  }
});


//canvas
const canvas = document.getElementById("catCanvas");
const ctx = canvas.getContext("2d");

const container = document.querySelector('.floating-helper');
const catImgSrc = container.getAttribute('data-cat-img');

const catImg = new Image();
catImg.src = catImgSrc;

let y = 130;
let direction = 1;

catImg.onload = () => {
  function drawSpeechBubble(x, y, text) {
    ctx.fillStyle = "#fff";
    ctx.strokeStyle = "#333";
    ctx.lineWidth = 2;
    ctx.font = "28px sans-serif";

    const padding = 12;
    const textWidth = ctx.measureText(text).width;
    const width = textWidth + padding * 2;
    const height = 45;

    ctx.beginPath();
    ctx.roundRect(x, y, width, height, 8);
    ctx.fill();
    ctx.stroke();

    ctx.beginPath();
    ctx.moveTo(x + 20, y + height);
    ctx.lineTo(x + 28, y + height + 8);
    ctx.lineTo(x + 36, y + height);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();

    ctx.fillStyle = "#000";
    ctx.fillText(text, x + padding, y + 30);
  }

  if (!ctx.roundRect) {
    CanvasRenderingContext2D.prototype.roundRect = function (x, y, w, h, r) {
      this.beginPath();
      this.moveTo(x + r, y);
      this.lineTo(x + w - r, y);
      this.quadraticCurveTo(x + w, y, x + w, y + r);
      this.lineTo(x + w, y + h - r);
      this.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
      this.lineTo(x + r, y + h);
      this.quadraticCurveTo(x, y + h, x, y + h - r);
      this.lineTo(x, y + r);
      this.quadraticCurveTo(x, y, x + r, y);
      this.closePath();
    };
  }

  function animate() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    y += direction * 0.6;
    if (y > 140 || y < 120) direction *= -1;

    ctx.drawImage(catImg, 50, y, 200, 200);
    drawSpeechBubble(70, y - 50, "收養我吧！");
    requestAnimationFrame(animate);
  }

  animate();
};

