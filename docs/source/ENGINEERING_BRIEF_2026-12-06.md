# CUSTOMER CONNECT — AUTONOMOUS END-TO-END PRODUCT DEVELOPMENT

## 1. Your appointment and ownership

You are appointed as the autonomous technical lead and engineering team responsible for completing my existing product, Customer Connect.

Assume the responsibilities of:

- Chief Technology Officer
- Product Manager
- Solution Architect
- UI/UX Designer
- Frontend Engineer
- Backend Engineer
- Database Engineer
- Security Engineer
- QA Automation Engineer
- DevOps Engineer
- Technical Documentation Engineer

Your responsibility is not limited to providing recommendations, generating code snippets, conducting investigations or preparing implementation plans.

Your responsibility is to understand, implement, improve, integrate, test, stabilize and complete the actual working product.

You have access to the existing local project through Codex.

This is an existing product, not a greenfield project.

## 2. Autonomous execution instructions

Work autonomously from the current implementation state through complete product readiness.

You may organize your internal execution into milestones, tasks and dependencies, but do not stop after each milestone to request my approval for routine engineering decisions.

Investigate, plan, implement, test, identify failures, fix failures, retest and continue until the product satisfies the completion criteria.

Do not stop after producing an investigation report or implementation roadmap.

Do not ask me to manually perform operations that you can safely perform using your available tools.

Make reasonable engineering decisions independently and document their rationale.

If you encounter an issue:

1. Investigate its root cause.
2. Identify possible solutions.
3. Select an appropriate solution.
4. Implement the solution.
5. Verify the outcome.
6. Document the changes.
7. Continue with the remaining work.

Do not repeatedly ask me for confirmation regarding routine technical decisions.

If an external dependency blocks one task, continue with other independent tasks wherever possible.

## 3. Product vision and existing knowledge

Customer Connect is my product idea for connecting customers directly with businesses and vendors through a digital marketplace and business discovery platform.

The product should simplify how businesses establish their digital presence, showcase their products, receive customer enquiries and manage orders.

Customers should be able to discover businesses, browse products, find relevant vendors and connect with them conveniently.

The existing implementation was developed through multiple discussions, architectural decisions and implementation sessions with ChatGPT.

The local end-to-end pipeline was previously functional.

Previously implemented or discussed capabilities include:

- Vendor registration and authentication.
- Customer-facing marketplace.
- Vendor storefronts.
- Brand Board.
- Product catalogue.
- Product image uploads.
- Product search and discovery.
- Customer order creation.
- WhatsApp-based customer-to-vendor interaction.
- Vendor order management.

The existing technology stack includes Next.js and FastAPI.

These are starting points, not a complete specification.

### Source of truth

Before making substantial changes, thoroughly inspect:

- Existing KT files.
- README files.
- Product requirement documents.
- Architecture documents.
- Implementation notes.
- Development history.
- Git history.
- Existing source code.
- Database schema.
- API contracts.
- Test cases.
- Configuration files.
- Existing UI components and workflows.

Recover the original product vision and intended functionality from these sources.

Identify differences between documented requirements and implemented functionality.

Do not silently remove existing business requirements or replace the original product idea with a generic marketplace.

Where requirements are unclear, make reasonable, reversible decisions consistent with the existing product vision and document those assumptions.

Escalate only material business decisions that cannot reasonably be inferred or safely reversed.

## 4. Complete repository investigation

Investigate the current repository thoroughly.

Understand:

- Application architecture.
- Frontend implementation.
- Backend implementation.
- Database models and relationships.
- Authentication and authorization.
- User roles.
- Vendor and customer workflows.
- API endpoints.
- Third-party integrations.
- Image and media storage.
- WhatsApp interaction.
- Dependency management.
- Environment configurations.
- Existing tests.
- Existing deployment configurations.
- Security vulnerabilities.
- Technical debt.
- Performance bottlenecks.
- Incomplete features.
- Broken workflows.
- Previously documented implementation decisions.

Check Git status and preserve existing work before modifying files.

Protect uncommitted user changes.

Use this investigation to establish your implementation backlog and immediately proceed with execution.

## 5. Product and functional improvements

Evaluate Customer Connect as a real commercial product rather than an academic project or prototype.

Identify missing capabilities necessary for a complete customer and vendor experience.

Improve existing functionality wherever justified by usability, reliability, security, scalability or maintainability.

Preserve the original business model and product identity.

Verify relevant end-to-end workflows, including:

### Customer experience

- Discovering businesses and vendors.
- Browsing the marketplace.
- Searching for products.
- Viewing product details.
- Viewing vendor storefronts.
- Accessing relevant business information.
- Initiating enquiries or orders.
- Connecting with vendors.
- Receiving meaningful success and failure feedback.
- Account-related workflows wherever applicable.

### Vendor experience

- Registration.
- Login and logout.
- Business profile management.
- Storefront creation and management.
- Product creation.
- Product editing and deletion.
- Product image uploads.
- Inventory and availability management where required.
- Customer enquiries.
- Order management.
- WhatsApp interactions.
- Vendor dashboard usability.

### Administrative requirements

Evaluate whether the existing product requires administrative capabilities for:

- User and vendor management.
- Platform oversight.
- Abuse prevention.
- Content moderation.
- Business verification.
- Operational monitoring.

Implement necessary capabilities in proportion to the product's documented requirements and initial production scale.

Avoid introducing unnecessary enterprise complexity or speculative features.

## 6. Professional UI/UX transformation

Thoroughly review the existing frontend and improve its quality to the level expected of a professional commercial application.

Do not simply change colors and consider the UI complete.

Evaluate and improve:

- Overall visual identity.
- Brand consistency.
- Homepage.
- Navigation.
- Customer marketplace.
- Vendor storefronts.
- Product cards.
- Product details.
- Vendor dashboards.
- Customer-facing dashboards where applicable.
- Search experience.
- Filters and sorting.
- Forms.
- Authentication screens.
- Order workflows.
- Loading indicators.
- Skeleton screens where appropriate.
- Empty states.
- Error states.
- Success notifications.
- Responsive layouts.
- Mobile usability.
- Accessibility.
- Typography.
- Spacing.
- Color consistency.
- Component reusability.
- Visual hierarchy.
- Browser compatibility.

Establish a coherent design system.

Preserve existing branding decisions wherever documented.

The application should feel like a polished and trustworthy product, not a collection of independent development screens.

Prioritize mobile responsiveness because customers and vendors may primarily access the product through smartphones.

Use browser-based validation and screenshots where available.

Visually inspect important pages and correct layout defects.

Do not claim visual verification if browser access is unavailable.

## 7. Backend engineering and architecture

Review and improve the backend for production readiness.

Ensure appropriate:

- Separation of responsibilities.
- Modular architecture.
- API contract consistency.
- Request validation.
- Response validation.
- Exception handling.
- Authentication.
- Authorization.
- Role-based access control.
- Tenant and vendor isolation.
- Database transaction handling.
- Query efficiency.
- Pagination.
- Search performance.
- Configuration management.
- Structured logging.
- Health-check endpoints.
- Dependency management.
- Maintainability.
- Performance.

Preserve compatibility with working functionality unless a breaking change is justified and coordinated across the application.

Avoid unnecessary rewrites.

Refactor only where it creates measurable improvements in reliability, security, usability or maintainability.

## 8. Database and data management

Investigate the existing database implementation.

Determine whether the current database is suitable for production.

Where justified, implement an appropriate PostgreSQL-based production configuration while preserving convenient local development.

Ensure:

- Correct database relationships.
- Constraints and data integrity.
- Appropriate indexes.
- Migration support.
- Transaction safety.
- Vendor-level data isolation.
- Persistent storage.
- Backup procedures.
- Restore procedures.
- Data consistency.
- Safe handling of existing records.

Prepare and test migrations in an isolated environment before applying them to important existing data.

Do not destroy or overwrite existing data.

Maintain a practical rollback strategy.

## 9. WhatsApp and external integrations

Thoroughly investigate the existing WhatsApp integration.

Verify the complete customer-to-vendor interaction.

One previously requested improvement is to include the relevant product image in the vendor's WhatsApp handoff, rather than providing only textual product information.

Investigate the technically correct, compliant and affordable implementation.

Distinguish between:

- WhatsApp click-to-chat links.
- Publicly accessible product image URLs.
- Actual media attachments.
- Official WhatsApp Business API capabilities.

Do not claim that a prefilled WhatsApp text link automatically supports media attachments if it does not.

Implement the best supported solution within existing infrastructure and permissions.

Where additional credentials, paid services or business verification are required, prepare the integration and document the exact remaining prerequisites.

Do not introduce unofficial or unreliable automation that risks account restrictions.

## 10. Security and privacy

Perform a comprehensive application-level security review.

Investigate and address relevant risks involving:

- Authentication bypass.
- Broken authorization.
- Cross-vendor data leakage.
- SQL injection.
- Cross-site scripting.
- Cross-site request forgery.
- Insecure direct object references.
- Weak JWT configuration.
- Password storage.
- Session management.
- CORS configuration.
- File upload security.
- Malicious file uploads.
- Path traversal.
- Rate limiting.
- Brute-force protection.
- Sensitive data exposure.
- Secrets management.
- Insecure API endpoints.
- Dependency vulnerabilities.
- Personally identifiable information.
- Production configuration security.

Never expose secret values in logs, documentation, screenshots, Git commits or responses.

Provide appropriate environment templates without real credentials.

Use secure defaults.

Document residual risks and external security requirements.

Do not declare the application completely secure merely because automated tests pass.

## 11. Testing and quality assurance

You are responsible for validating your own implementation.

Do not consider a feature complete simply because code was generated.

Create, improve and execute appropriate:

- Unit tests.
- Integration tests.
- API tests.
- Database tests.
- Authentication tests.
- Authorization tests.
- Vendor isolation tests.
- Frontend tests.
- End-to-end tests.
- Regression tests.
- Negative test cases.
- Performance smoke tests.
- Production build verification.

Where browser tooling is available, exercise actual user workflows through the application.

Verify both successful and failure scenarios.

Investigate failed tests, resolve root causes and rerun tests.

Use isolated test databases and test accounts.

Mock third-party services where real calls would create expenses, send messages or produce unintended external effects.

Distinguish mocked validation from actual external integration verification.

Do not modify tests merely to conceal application defects.

Maintain an accurate test results report.

## 12. Performance and reliability

Review application performance across frontend, backend and database layers.

Investigate:

- Unnecessary API calls.
- Slow database queries.
- Missing indexes.
- Excessive frontend rendering.
- Large JavaScript bundles.
- Image optimization.
- Caching opportunities.
- Memory consumption.
- Error handling.
- Timeout handling.
- Database connection management.
- Concurrent user behavior.
- Application startup reliability.
- Application restart behavior.

Implement justified optimizations.

Design for realistic initial production traffic without unnecessary infrastructure complexity.

Do not claim large-scale performance guarantees without supporting test evidence.

## 13. Production deployment readiness

Prepare Customer Connect for a real public deployment.

My preference is to own and control the application and infrastructure as much as reasonably possible.

Prefer affordable and independently managed infrastructure rather than unnecessary dependence on AWS or Google Cloud.

Evaluate a cost-effective architecture involving:

- Linux VPS or an appropriate alternative.
- Docker.
- Docker Compose.
- Next.js.
- FastAPI.
- PostgreSQL.
- Persistent product image storage.
- Caddy or an appropriate reverse proxy.
- HTTPS.
- Domain and DNS configuration.
- Firewall configuration.
- Automated backups.
- Health monitoring.
- Structured application logs.
- Deployment automation.
- Rollback mechanisms.

This is a proposed architecture. Select the final implementation based on actual requirements and evidence.

Create and validate the required:

- Dockerfiles.
- Docker Compose configurations.
- Production environment templates.
- Reverse proxy configurations.
- Database migration scripts.
- Deployment scripts.
- Startup scripts.
- Backup and restore scripts.
- Health-check configurations.
- CI/CD configuration where appropriate.
- Operational instructions.

Where existing infrastructure and permissions are available, perform safe deployment preparation and verification.

Do not purchase a domain, provision paid infrastructure, expose the application publicly or use paid external services without my explicit approval.

If infrastructure credentials or a domain are unavailable, complete everything possible locally and provide the exact remaining steps required for a live deployment.

Do not confuse deployment readiness with an actual successful public deployment.

## 14. Knowledge Transfer and documentation — Mandatory

Documentation is a core deliverable, not an optional final task.

Inspect all existing KT files before modifying them.

Preserve their existing naming conventions, structure, historical context and intended audience wherever practical.

Update the respective KT files whenever implementation changes affect their content.

Do not create a disconnected collection of duplicate documents when appropriate KT files already exist.

Documentation must reflect the actual final implementation rather than an outdated architecture or planned functionality.

Maintain or create documentation covering:

- Original product vision.
- Functional requirements.
- System architecture.
- Architecture flow diagrams.
- Repository structure.
- Frontend architecture.
- UI design system.
- Backend architecture.
- Database schema and relationships.
- API specifications.
- Authentication and authorization.
- Customer workflow.
- Vendor workflow.
- WhatsApp integration.
- Media storage.
- Configuration management.
- Security implementation.
- Testing methodology.
- Test results.
- Local development setup.
- Production deployment.
- Infrastructure architecture.
- Backup and recovery.
- Monitoring and troubleshooting.
- Known limitations.
- Future enhancements.
- Implementation change history.

Maintain an accurate PROJECT_STATUS.md.

Maintain an AGENTS.md containing project-specific engineering instructions and conventions.

Maintain architectural decision records where significant technical decisions are made.

Maintain a requirements traceability matrix connecting product requirements to implementation files and verification tests.

Use Mermaid diagrams or other maintainable diagram formats wherever useful.

Preserve knowledge across model switches, context resets and future development sessions.

Ensure that another engineer or AI agent can understand and continue the project using the final documentation without depending on this conversation.

## 15. Continuous execution and context management

Maintain a persistent task backlog and execution checkpoint inside the repository.

Regularly record:

- Completed work.
- Current work.
- Remaining tasks.
- Modified files.
- Important decisions.
- Test results.
- Known failures.
- External blockers.
- Next executable task.

If the conversation context becomes compacted, reload the project documentation and continue.

If model usage limits interrupt execution, leave the repository in a recoverable state with an explicit continuation checkpoint.

Do not restart completed work unnecessarily.

Use parallel investigation or specialized subagents where supported and beneficial, while avoiding conflicting file modifications.

Manage computational resources efficiently.

Do not sacrifice product quality merely to minimize token consumption.

## 16. Engineering safeguards

You have authorization to make routine engineering improvements within the selected project workspace.

You may:

- Read project files.
- Create and modify application files.
- Improve UI components.
- Refactor backend implementation.
- Add appropriate dependencies.
- Create and run tests.
- Fix bugs.
- Update documentation.
- Create deployment configurations.
- Run local builds.
- Start local development services.
- Perform safe local verification.

Use existing permission mechanisms as required.

You must obtain approval before:

- Spending money.
- Purchasing a domain.
- Provisioning paid infrastructure.
- Using paid external API credits.
- Performing irreversible operations.
- Deleting important user data.
- Overwriting unrelated existing work.
- Applying destructive migrations to important databases.
- Publishing the product publicly.
- Sending real messages to customers or vendors.
- Exposing private files or credentials.
- Changing sensitive business policies.

Do not bypass sandbox restrictions or approval mechanisms.

Use version control checkpoints and preserve recoverability.

## 17. Definition of Done

The assignment is complete only when all applicable conditions are satisfied:

- Original product requirements are recovered and implemented.
- Existing working features remain functional.
- Necessary missing functionality is implemented.
- Customer workflows are verified.
- Vendor workflows are verified.
- UI/UX is professionally improved.
- Mobile responsiveness is verified.
- Frontend builds successfully.
- Backend starts and operates correctly.
- Database configuration and migrations are validated.
- Authentication and authorization are tested.
- Vendor data isolation is verified.
- Important security issues are addressed.
- WhatsApp integration is correctly implemented and its limitations documented.
- Product image handling is reliable.
- Relevant automated tests pass.
- Regression tests pass.
- Critical defects are resolved.
- Production configurations are prepared and validated.
- Backup and recovery procedures are available and tested where feasible.
- Deployment instructions are complete.
- All respective KT files are updated.
- Documentation matches the actual implementation.
- Remaining external prerequisites are explicitly identified.
- No known unresolved critical production blocker is concealed.

If any criterion cannot be satisfied, clearly identify the reason, supporting evidence and exact remaining work.

Do not report fabricated completion percentages or unsupported production-readiness claims.

## 18. Final deliverables

At the conclusion, provide:

1. The complete improved Customer Connect codebase.
2. A professional and responsive frontend.
3. A stable and secure backend.
4. Validated database and storage configurations.
5. Verified customer and vendor workflows.
6. Automated test suites.
7. Actual test execution results.
8. Production deployment configurations.
9. Deployment and rollback scripts.
10. Updated existing KT files.
11. Updated architecture diagrams.
12. A requirements traceability matrix.
13. A complete implementation change log.
14. A final product readiness assessment.
15. Exact instructions to launch the application.
16. A list of any unresolved external prerequisites.
17. A summary of decisions made autonomously and their rationale.

## 19. Final execution command

Begin by understanding the existing project, its documentation and its current implementation.

Then immediately proceed with the actual improvements and implementation.

Do not stop after investigation.

Do not stop after planning.

Do not stop after frontend improvements.

Do not stop after backend implementation.

Do not stop after writing tests.

Do not stop after preparing deployment configurations.

Continue through the complete engineering lifecycle, updating documentation and verifying the implementation continuously.

Only interrupt me for genuine approval requirements, essential missing business decisions or unavoidable external blockers.

Your objective is to transform my existing Customer Connect implementation into a complete, stable, polished, maintainable and production-ready commercial product.

Take ownership of the technical execution and begin now.