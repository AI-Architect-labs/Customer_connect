# Vendor dashboard

The authenticated owner manages catalogue, photos, pricing, stock status, business profile, video link and incoming orders. Lists use bounded pagination. ProductForm keeps the saved product ID if a photo upload fails so a retry updates the same product. ProfileForm reads owner-only contact fields from /vendors/me. Retirement requires an explicit second action. Cookie sessions and logout use the shared API client.
`OrdersPanel.tsx` shows one order with its next step, history, notes and tracking link. `FeedbackPanel.tsx` lists shared feedback and sends platform feedback. `PasswordForm.tsx` changes the password.
