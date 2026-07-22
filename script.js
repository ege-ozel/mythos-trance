(function () {
  "use strict";

  var SUPABASE_URL = "https://woxnikdexzqdaxaerqnk.supabase.co"; // TODO: replace with your real Supabase Project (API) URL
  var SUPABASE_ANON_KEY = "sb_publishable_gFfwxesFoISSFSpIlef08Q_eL-3iXfY"; // TODO: replace with your real Supabase Publishable (anon) key

  var modal = document.getElementById("smoke-test-modal");
  var form = document.getElementById("smoke-test-form");
  var emailInput = document.getElementById("smoke-test-email");
  var formMessage = document.getElementById("smoke-test-message");

  window.openModal = function () {
    modal.classList.add("is-open");
    modal.setAttribute("aria-hidden", "false");
  };

  window.closeModal = function () {
    modal.classList.remove("is-open");
    modal.setAttribute("aria-hidden", "true");
  };

  modal.addEventListener("click", function (event) {
    if (event.target === modal) {
      window.closeModal();
    }
  });

  document.addEventListener("keydown", function (event) {
    if (event.key === "Escape" && modal.classList.contains("is-open")) {
      window.closeModal();
    }
  });

  function isValidEmail(value) {
    return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value);
  }

  form.addEventListener("submit", function (event) {
    event.preventDefault();
    var email = emailInput.value.trim();

    if (!isValidEmail(email)) {
      formMessage.textContent = "Lütfen geçerli bir e-posta adresi girin.";
      formMessage.className = "smoke-test-message smoke-test-message--error";
      return;
    }

    formMessage.textContent = "Gönderiliyor...";
    formMessage.className = "smoke-test-message";

    fetch(SUPABASE_URL + "/rest/v1/signups", {
      method: "POST",
      headers: {
        apikey: SUPABASE_ANON_KEY,
        Authorization: "Bearer " + SUPABASE_ANON_KEY,
        "Content-Type": "application/json",
        Prefer: "return=minimal",
      },
      body: JSON.stringify({ email: email }),
    })
      .then(function (response) {
        if (response.status === 201) {
          formMessage.textContent =
            "Teşekkürler! Kadim dünyaya katıldınız — indirim kodunuz koleksiyon çıktığında e-postanıza gelecek.";
          formMessage.className =
            "smoke-test-message smoke-test-message--success";
          form.reset();
          if (typeof gtag === "function") {
            gtag("event", "email_signup", {
              event_category: "SmokeTest",
              event_label: "Mythos_Sığınağı_Email",
            });
          }
        } else if (response.status === 409) {
          formMessage.textContent =
            "Bu e-posta zaten listede — merak etmeyin, sıradasınız!";
          formMessage.className =
            "smoke-test-message smoke-test-message--success";
          form.reset();
        } else {
          throw new Error("Supabase responded with " + response.status);
        }
      })
      .catch(function () {
        formMessage.textContent =
          "Bir şeyler ters gitti, lütfen tekrar deneyin.";
        formMessage.className = "smoke-test-message smoke-test-message--error";
      });
  });
})();
