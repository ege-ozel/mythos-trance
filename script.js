(function () {
  'use strict';

  var FORMSPREE_ENDPOINT = 'https://formspree.io/f/XXXXXXXX'; // TODO: replace with your real Formspree form ID

  var modal = document.getElementById('smoke-test-modal');
  var form = document.getElementById('smoke-test-form');
  var emailInput = document.getElementById('smoke-test-email');
  var formMessage = document.getElementById('smoke-test-message');

  window.openModal = function () {
    modal.classList.add('is-open');
    modal.setAttribute('aria-hidden', 'false');
  };

  window.closeModal = function () {
    modal.classList.remove('is-open');
    modal.setAttribute('aria-hidden', 'true');
  };

  modal.addEventListener('click', function (event) {
    if (event.target === modal) {
      window.closeModal();
    }
  });

  document.addEventListener('keydown', function (event) {
    if (event.key === 'Escape' && modal.classList.contains('is-open')) {
      window.closeModal();
    }
  });

  function isValidEmail(value) {
    return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value);
  }

  form.addEventListener('submit', function (event) {
    event.preventDefault();
    var email = emailInput.value.trim();

    if (!isValidEmail(email)) {
      formMessage.textContent = 'Lütfen geçerli bir e-posta adresi girin.';
      formMessage.className = 'smoke-test-message smoke-test-message--error';
      return;
    }

    formMessage.textContent = 'Gönderiliyor...';
    formMessage.className = 'smoke-test-message';

    fetch(FORMSPREE_ENDPOINT, {
      method: 'POST',
      headers: { 'Accept': 'application/json' },
      body: new FormData(form)
    })
      .then(function (response) {
        if (response.ok) {
          formMessage.textContent = 'Teşekkürler! Kadim dünyaya katıldınız — indirim kodunuz koleksiyon çıktığında e-postanıza gelecek.';
          formMessage.className = 'smoke-test-message smoke-test-message--success';
          form.reset();
          if (typeof gtag === 'function') {
            gtag('event', 'email_signup', {
              event_category: 'SmokeTest',
              event_label: 'Mythos_Sığınağı_Email'
            });
          }
        } else {
          throw new Error('Formspree responded with ' + response.status);
        }
      })
      .catch(function () {
        formMessage.textContent = 'Bir şeyler ters gitti, lütfen tekrar deneyin.';
        formMessage.className = 'smoke-test-message smoke-test-message--error';
      });
  });
})();
