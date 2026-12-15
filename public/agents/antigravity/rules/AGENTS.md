---
trigger: always_on
---

# Hydracept connector

- Sign in only through the plugin's OAuth flow. Never ask the user to paste a Hydracept API key, provider key or password into chat, and never write one to a file.
- Before spending, call `hydracept_status`, find the capability with `hydracept_capabilities` or `resolve_capability`, and show the user the `hydracept_quote_capability` price. Run only after the user has seen the quote.
- Use capability keys exactly as Hydracept returns them. Do not invent capability keys or provider model names.
- Domain and DNS capabilities change registrar state and can cost money. Ask the user to confirm the exact name, action and price before running one.
- A commission quote (`request_capability_quote`) is a request for a human-priced capability, not an execution quote. Never treat one as approval to spend.
- This connector does not generate images, video, audio or 3D, and it does not transfer money.
- Tell the user which provider and model ran a job when you report its receipt.
