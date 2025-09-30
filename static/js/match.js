document.addEventListener("DOMContentLoaded", () => {
  const card = document.querySelector('.animal-card');
  if (!card) return;

  let startX = 0;
  let isDragging = false;

  card.style.cursor = 'grab';

  card.addEventListener('mousedown', (e) => {
    startX = e.clientX;
    isDragging = true;
    card.style.cursor = 'grabbing';
  });

  document.addEventListener('mousemove', (e) => {
    if (!isDragging) return;
    const diff = e.clientX - startX;
    card.style.transform = `translateX(${diff}px) rotate(${diff / 15}deg)`;
  });

  document.addEventListener('mouseup', (e) => {
    if (!isDragging) return;
    isDragging = false;
    card.style.cursor = 'grab';

    const diff = e.clientX - startX;
    const threshold = 80;
    const animalId = card.dataset.animalId;

    if (diff > threshold) {
      // 👉 右滑：收藏
      card.style.transition = 'transform 0.3s ease';
      card.style.transform = 'translateX(100vw) rotate(30deg)';
      fetch("/save", {
        method: "POST",
        headers: {
          "Content-Type": "application/x-www-form-urlencoded"
        },
        body: `animal_id=${animalId}`
      }).then(() => {
        setTimeout(() => location.reload(), 300);
      });

    } else if (diff < -threshold) {
      // 👈 左滑：略過
      card.style.transition = 'transform 0.3s ease';
      card.style.transform = 'translateX(-100vw) rotate(-30deg)';
      fetch("/", {
        method: "POST",
        headers: {
          "Content-Type": "application/x-www-form-urlencoded"
        },
        body: `skip_animal_id=${animalId}`
      }).then(() => {
        setTimeout(() => location.reload(), 300);
      });

    } else {
      // 👇 滑動不夠遠：彈回原位
      card.style.transition = 'transform 0.2s ease';
      card.style.transform = 'translateX(0) rotate(0)';
    }

    // 清除 transition 樣式
    setTimeout(() => {
      card.style.transition = '';
    }, 300);
  });

  // 防止拖圖片造成 bug
  card.addEventListener('dragstart', (e) => {
    e.preventDefault();
  });

  // 新增：左右圖示點擊事件
  const iconLeft = document.querySelector('.icon-left');
  const iconRight = document.querySelector('.icon-right');

  if (iconLeft) {
    iconLeft.addEventListener('click', () => {
      // 觸發左滑（略過）
      card.style.transition = 'transform 0.3s ease';
      card.style.transform = 'translateX(-100vw) rotate(-30deg)';
      const animalId = card.dataset.animalId;
      fetch("/", {
        method: "POST",
        headers: {
          "Content-Type": "application/x-www-form-urlencoded"
        },
        body: `skip_animal_id=${animalId}`
      }).then(() => {
        setTimeout(() => location.reload(), 300);
      });
    });
  }

  if (iconRight) {
    iconRight.addEventListener('click', () => {
      // 觸發右滑（收藏）
      card.style.transition = 'transform 0.3s ease';
      card.style.transform = 'translateX(100vw) rotate(30deg)';
      const animalId = card.dataset.animalId;
      fetch("/save", {
        method: "POST",
        headers: {
          "Content-Type": "application/x-www-form-urlencoded"
        },
        body: `animal_id=${animalId}`
      }).then(() => {
        setTimeout(() => location.reload(), 300);
      });
    });
  }
});