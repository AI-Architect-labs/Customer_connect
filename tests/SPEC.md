# Cross-cutting verification

Python tests cover repository structure, operator visibility and migrations. browser-fixture.mjs starts a disposable loopback stack and browser.test.mjs runs synthetic seller and customer workflows on desktop and phone viewports. Optional screenshots and a small search timing sample aid review. Run from the repository root as described in README.md. CI also exercises the Docker deployment and recovery drill.
The browser test also runs axe-core on each captured screen and fails on policy or hydration errors.
