make the changes and raise the PR.

Copy and paste the following into Claude with the Customer Connect repository.
CUSTOMER CONNECT — Founder Product Brief and Release Instructions
1. Product vision
Customer Connect is a digital marketplace that helps small and medium businesses establish their own online presence and connect directly with customers.
The inspiration comes from Amazon and Flipkart, with a focus on empowering independent local businesses.
Every vendor owns their business, products and fulfilment process. Customer Connect provides discovery, storefronts, ordering, tracking and communication tools.
Our goal is to make it easy for someone operating a business from home, a village or a small town to reach customers in nearby areas and eventually across larger markets.
Example businesses

* A homemaker selling sarees and clothing from home.
* A beauty-product seller managing an online catalogue.
* A family selling homemade pickles and food products.
* A farmer selling vegetables, milk and other agricultural products.
* An artist selling paintings and handmade products.
* An interior designer showcasing designs and receiving enquiries.

The platform should support many vendors and different business categories.
2. Existing product
Please inspect the entire repository before making changes.
The existing implementation uses

* Next.js, React and TypeScript for the frontend.
* FastAPI and Python for the backend.
* SQLAlchemy for database access.
* SQLite for local development.
* PostgreSQL for production.
* Docker Compose and Caddy for self-hosted deployment.
* WhatsApp click-to-chat for customer/vendor communication.

Read the following files first.

* `AGENTS.md`
* `README.md`
* `docs/PRODUCT_SPEC.md`
* `docs/source/`
* `docs/ARCHITECTURE.md`
* `docs/API_SPEC.md`
* `docs/PROJECT_STATUS.md`
* `docs/KNOWLEDGE_TRANSFER.md`
* `docs/ASSUMPTIONS_AND_GAPS.md`
* `docs/TRACEABILITY.md`
* `docs/DECISIONS.md`
* `docs/OPERATIONS.md`
* `docs/SECURITY.md`
* `docs/WHATSAPP.md`

Review the original requirements, current implementation, tests and deployment configurations. Preserve existing functionality and data.
3. Customer experience
Customers should be able to

1. Open the marketplace on a mobile phone or computer.
2. Search for products, businesses and categories.
3. Filter by city, availability and price.
4. Compare products and vendor locations.
5. Open product details and view images, descriptions and prices.
6. Visit a vendor's storefront.
7. View vendor demonstration videos where available.
8. Place an order without unnecessary friction.
9. Continue the conversation with the vendor on WhatsApp.
10. Receive an order reference and track order progress.
11. Provide feedback about the experience.

Make the interface professional, accessible, responsive and easy for first-time users.
4. Vendor experience
Vendors should be able to

1. Register and securely sign in.
2. Create and manage a business profile.
3. Choose a unique storefront identity.
4. Maintain business location and WhatsApp contact details.
5. Add products with images and descriptions.
6. Enter original, market, selling and optional offer prices.
7. Update availability, edit products and retire listings.
8. Add demonstration videos to build customer trust.
9. Receive customer orders and enquiries.
10. Manage order statuses from a dashboard.
11. Review customer feedback.
12. Log out securely.

The vendor should be able to manage their business comfortably from a smartphone.
5. Brand Board
The Brand Board is a public directory of independent businesses.
Customers should discover businesses by name, category and city, then open their individual storefronts.
Each vendor should have a consistent, shareable storefront URL.
6. Orders and bookings
Improve order tracking to provide an experience inspired by Amazon and Flipkart.
The current product supports guest orders and a vendor inbox. Evaluate what is needed for customers to view their own order progress securely.
Consider the following lifecycle.

* Order placed
* Vendor confirmed
* Preparing
* Ready for dispatch
* Out for delivery
* Delivered
* Cancelled

Use clear status labels, timestamps and an understandable timeline.
For services such as interior design, evaluate whether an enquiry or booking workflow is appropriate. Define booking-specific statuses and avoid treating every service enquiry as a physical product shipment.
Preserve existing order records and price snapshots. Ensure customers can access only their own orders through a secure mechanism. Vendors must access only orders belonging to their business.
Handle duplicate submissions, cancellations, unavailable products and failed requests gracefully.
7. WhatsApp integration
WhatsApp is central to the original product vision.
Customers and vendors arrange delivery and payment directly through WhatsApp.
The current implementation creates an order and prepares a message containing the order reference, product details, quantity, total and a shareable product image URL when available.
Preserve this flow.
Investigate any improvements using official WhatsApp capabilities. Actual image attachments, automated messages, chat storage and delivery notifications may require the WhatsApp Business API, permissions, consent and additional costs.
Do not enable paid messaging or send real messages without founder approval.
8. Customer and vendor feedback
Add a feedback feature for both customers and vendors.
Capture useful information such as

* Experience rating
* Ease of use
* Problems encountered
* Suggestions
* Optional written feedback
* Relevant order or workflow reference where appropriate

Provide clear submission confirmation and validation.
Protect personal information. Prevent spam and abuse. Decide how feedback should be reviewed by the platform operator and document the approach.
Collect feedback privately by default. Any public reviews or ratings should have a deliberate moderation policy.
9. Frontend engineering
Act as a frontend engineer and one of the founders who personally uses the product.
Review the actual application experience from both customer and vendor perspectives.
Improve

* Homepage and marketplace
* Brand Board
* Product cards and details
* Vendor storefronts
* Search and filtering
* Registration and login
* Vendor dashboard
* Order and booking screens
* Tracking timeline
* Feedback forms
* Mobile navigation
* Loading, empty, success and error states
* Accessibility and keyboard navigation

Use a consistent visual design system. Test the application in a real browser at desktop and mobile sizes.
10. Backend architecture
Act as the backend engineer and technical founder.
Review the existing architecture and identify genuine gaps for the first public release.
Ensure

* Secure authentication and session management
* Vendor-level data isolation
* Customer order privacy
* Validated API requests
* Reliable database transactions
* Safe image uploads
* Appropriate indexes and pagination
* Duplicate-order prevention
* Rate limiting
* Structured logging
* Health and readiness checks
* Reliable migrations
* Consistent error responses

Preserve the existing Next.js and FastAPI architecture unless a concrete problem justifies a change.
11. Security
Review and fix relevant vulnerabilities, including

* Broken authorization
* Cross-vendor data access
* SQL injection
* Cross-site scripting
* CSRF
* Weak credentials and session handling
* Unsafe uploads
* Path traversal
* Sensitive data exposure
* Dependency vulnerabilities
* Brute-force attacks
* Misconfigured CORS
* Exposed secrets
* Insecure order tracking links

Use secure defaults and test failure cases. Keep secrets and customer information out of logs and source control.
12. Deployment
Prepare the product for a practical first production deployment.
We prefer affordable infrastructure that we can own and manage.
The current deployment approach uses a Linux VPS with Docker Compose, PostgreSQL, Caddy, HTTPS and persistent image storage.
Review and verify

* Docker images
* Production environment templates
* Database migrations
* Domain and HTTPS configuration
* Persistent storage
* Backup and restore
* Deployment and rollback
* Monitoring and health checks
* Firewall and access configuration
* Operational documentation

Use disposable environments to test migrations and recovery.
Obtain founder approval before purchasing infrastructure, spending money, publishing publicly, sending real messages or making irreversible changes to important data.
13. Testing
Run and improve the existing test suites.
Verify complete customer and vendor workflows, including

* Registration and login
* Product upload and editing
* Search and storefront discovery
* Order creation
* WhatsApp handoff generation
* Order tracking
* Booking workflows if implemented
* Feedback submission
* Vendor isolation
* Unauthorized access rejection
* Mobile responsiveness
* Production builds
* Database migration
* Backup and restoration
* Deployment rollback

Use synthetic accounts and isolated databases. Record actual test results and fix failures.
14. Documentation
Update the existing documentation as implementation changes.
Maintain

* Product requirements
* Architecture diagrams
* Database schema
* API specifications
* Customer and vendor workflows
* Security documentation
* Deployment instructions
* Backup and recovery instructions
* Test results
* Requirements traceability
* Change history
* `PROJECT_STATUS.md`
* Relevant folder `SPEC.md` files

Document significant decisions and remaining external dependencies.
15. Execution instructions
Work autonomously through investigation, implementation, testing and documentation.
Make reasonable engineering decisions independently. Escalate material business decisions and actions requiring approval.
Preserve the original product vision and existing working features.
Use Git checkpoints where available. Protect existing credentials, databases, uploads and uncommitted work.
16. Expected final delivery
Provide

1. The updated working codebase.
2. A polished responsive frontend.
3. A secure and maintainable backend.
4. Customer and vendor order tracking.
5. Appropriate booking support for service businesses.
6. Customer and vendor feedback collection.
7. Automated tests and actual results.
8. Production deployment and rollback instructions.
9. Updated documentation.
10. A clear release-readiness assessment.
11. Any remaining prerequisites for public launch.

17. Definition of done
The first version should allow a real vendor to create a storefront, publish a product, receive an order, manage its progress and collect feedback.
A customer should be able to discover the product, place an order, communicate with the vendor and securely follow its progress.
Verify these workflows end to end. Report remaining blockers accurately.
Begin by reviewing the repository and existing verification evidence. Continue implementing the missing requirements and testing the application until the achievable first-release criteria are satisfied.

Customer Connect — First Release Development Prompt
Act as the technical co-founder and lead engineer of Customer Connect. Take ownership of delivering the first production-ready version of the product.
1. Think like a founder and user
Use the application yourself as both a customer and a vendor. Evaluate usability, trust, accessibility, mobile responsiveness and overall satisfaction.
Identify friction throughout the user journey and implement improvements. Design a polished, consistent experience inspired by Amazon and Flipkart while preserving Customer Connect’s identity as a marketplace for independent businesses.
2. Frontend engineering
Review and improve the marketplace, Brand Board, storefronts, product details, search, registration, login and vendor dashboard.
Ensure every important interaction has clear loading, success, empty and error states. Test the application in a browser on desktop and mobile.
3. Backend engineering
Review the existing architecture and resolve gaps that affect reliability, security and maintainability.
Preserve the Next.js, FastAPI and PostgreSQL architecture unless a concrete technical issue justifies a change.
Ensure secure authentication, vendor data isolation, validated inputs, safe uploads, transaction handling, rate limiting, database migrations and reliable API responses.
4. Order and booking tracking
Implement secure customer-facing order tracking similar to Amazon and Flipkart.
Customers should receive an order reference and view a timestamped status timeline. Vendors should manage progress through their dashboard.
Support appropriate statuses such as

* Order placed
* Confirmed
* Preparing
* Ready for dispatch
* Out for delivery
* Delivered
* Cancelled

For service businesses such as interior designers, evaluate enquiry and booking workflows with suitable statuses.
Protect customer privacy, prevent duplicate submissions and preserve existing orders.
5. WhatsApp integration
Preserve direct customer-to-vendor WhatsApp communication, including product details and shareable image URLs.
Investigate official integration options where appropriate. Obtain approval before enabling paid services or sending real messages.
6. Customer and vendor feedback
Implement a private feedback feature for customers and vendors.
Collect experience ratings, usability issues, suggestions and optional written feedback. Allow relevant order or booking references where appropriate.
Provide clear confirmation, validation, spam protection and a secure way for the platform operator to review feedback.
7. Security and deployment
Review the application for security vulnerabilities and fix verified issues.
Prepare the first production deployment using Docker Compose, PostgreSQL, Caddy, HTTPS and persistent storage.
Validate migrations, backups, recovery, health checks and rollback procedures using isolated environments.
Obtain founder approval before spending money, publishing publicly or making irreversible changes to important data.
8. Testing and documentation
Run existing tests and add appropriate regression coverage for new functionality.
Verify complete customer and vendor journeys, order tracking, bookings, feedback, authorization, mobile layouts, production builds and deployment recovery.
Update the existing product documentation, architecture diagrams, API specifications, security documentation, deployment guides, traceability matrix and `PROJECT_STATUS.md`.
9. Execution expectations
Read `AGENTS.md`, the original product requirements, existing KT documents and current Git status before making changes.
Work autonomously through investigation, implementation, testing, fixes and documentation. Preserve existing working features and protect credentials, customer data and uncommitted changes.
Avoid unnecessary rewrites and speculative features. Document significant decisions.
10. Final delivery
Deliver the improved working codebase, verified test results, production deployment instructions, rollback procedures and an honest release-readiness assessment.
Clearly identify any remaining requirements that depend on external credentials, infrastructure or founder decisions.
Begin by understanding the existing repository. Continue until all achievable first-release requirements have been implemented and verified.
