// Small progressive enhancement: mark forms as submitting to prevent accidental double clicks.
document.addEventListener("submit", function (event) {
  const button = event.target.querySelector('button[type="submit"]');
  if (button && !button.dataset.noDisable) {
    button.dataset.originalText = button.textContent;
    button.disabled = true;
    button.textContent = "Please wait…";
  }
});
