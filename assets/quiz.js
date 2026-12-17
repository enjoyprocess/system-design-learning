/**
 * Reusable Quiz Component for /teach workspace
 * Renders multiple-choice retrieval questions with immediate feedback.
 */
function initQuizzes() {
  const cards = document.querySelectorAll('.quiz-card');
  cards.forEach((card) => {
    const correctIndex = parseInt(card.getAttribute('data-correct'), 10);
    const explanation = card.getAttribute('data-explanation') || '';
    const buttons = card.querySelectorAll('.quiz-option');
    const feedback = card.querySelector('.quiz-feedback');

    buttons.forEach((btn, idx) => {
      btn.addEventListener('click', () => {
        buttons.forEach((b) => {
          b.disabled = true;
          b.classList.remove('correct', 'incorrect');
        });

        if (idx === correctIndex) {
          btn.classList.add('correct');
          if (feedback) {
            feedback.className = 'quiz-feedback show ok';
            feedback.innerHTML = '<strong>Chính xác!</strong> ' + explanation;
          }
        } else {
          btn.classList.add('incorrect');
          if (buttons[correctIndex]) {
            buttons[correctIndex].classList.add('correct');
          }
          if (feedback) {
            feedback.className = 'quiz-feedback show err';
            feedback.innerHTML = '<strong>Chưa chính xác.</strong> ' + explanation;
          }
        }
      });
    });
  });
}

document.addEventListener('DOMContentLoaded', initQuizzes);
