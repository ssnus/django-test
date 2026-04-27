document.addEventListener("DOMContentLoaded", () => {
  const buyButton = document.getElementById("buy-button");
  const errorMessage = document.getElementById("error-message");
  const pageBody = document.body;
  const key = pageBody.dataset.stripePublishableKey;
  const buyUrl = pageBody.dataset.buyUrl;

  if (!buyButton || !key || !buyUrl) {
    if (errorMessage && !key) {
      errorMessage.textContent = "Stripe publishable key is not configured for this currency.";
    }
    return;
  }

  const stripe = Stripe(key);

  buyButton.addEventListener("click", async () => {
    errorMessage.textContent = "";
    buyButton.disabled = true;
    buyButton.textContent = "Redirecting...";
    try {
      const response = await fetch(buyUrl, { method: "GET" });
      const payload = await response.json();
      if (!response.ok || !payload.id) {
        throw new Error(payload.error || "Failed to initialize checkout.");
      }
      const result = await stripe.redirectToCheckout({ sessionId: payload.id });
      if (result.error) {
        throw new Error(result.error.message);
      }
    } catch (err) {
      errorMessage.textContent = err.message || "Unexpected checkout error.";
      buyButton.disabled = false;
      buyButton.textContent = "Buy now";
    }
  });
});
