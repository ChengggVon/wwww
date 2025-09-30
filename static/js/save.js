// 監聽所有打叉按鈕
document.addEventListener('DOMContentLoaded', function () {
  document.querySelectorAll('.animal-card .delete-btn').forEach(function (btn) {
    btn.addEventListener('click', function (e) {
      e.stopPropagation(); // 不觸發卡片點擊事件
      const animalId = this.dataset.id;
      if (confirm('確定要刪除此收藏嗎？')) {
        fetch(`/delete_save/${animalId}`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'X-Requested-With': 'XMLHttpRequest'
          }
        })
        .then(res => {
          if (res.ok) {
            // 前端直接移除卡片
            this.closest('.animal-card').remove();
          } else {
            alert('刪除失敗，請稍後再試');
          }
        });
      }
    });
  });
});