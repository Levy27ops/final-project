// Переворот карточки (мышью или клавиатурой)
document.querySelectorAll('.flip').forEach((card) => {
  const toggle = () => card.classList.toggle('flipped');
  card.addEventListener('click', toggle);
  card.addEventListener('keydown', (event) => {
    if (event.key === 'Enter' || event.key === ' ') {
      event.preventDefault();
      toggle();
    }
  });
});

// Озвучка слова средствами браузера (Web Speech API)
document.querySelectorAll('.speak').forEach((button) => {
  if (!('speechSynthesis' in window)) {
    button.hidden = true;
    return;
  }
  button.addEventListener('click', () => {
    const speech = new SpeechSynthesisUtterance(button.dataset.text);
    speech.lang = button.dataset.lang;
    window.speechSynthesis.cancel();
    window.speechSynthesis.speak(speech);
  });
});
