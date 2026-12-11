# Revision Studio

Run from the repository root with Node.js and npm installed.

    npm.cmd --prefix app ci
    npm.cmd --prefix app run dev

The site is entirely client-side. The production bundle in app/dist can be served statically. Progress, scratchpads, keywords and SM-2 review data belong to this browser origin. Use Backup & restore before switching origins or browsers.

    npm.cmd --prefix app run lint
    npm.cmd --prefix app run build
    .\.venv\Scripts\python.exe scripts\export_pdfs.py app/src/lessons/demo.json

The exporter needs Python Playwright with Chromium installed and the app's npm dependencies. It bundles the shared print components locally without a running server. It accepts a standalone lesson even before registration. Both print editions include the full lesson with scope badges. The last guided page includes only ranked exam summaries.

The demo has ID demo and uses week_08 as its required schema category. Its five exam-eligible tasks illustrate the shorter mock produced when fewer than ten tasks are loaded. The proof extension is visible in Full Week. For new material follow AGENTS.md.

Use $...$ or \(...\) for inline maths. Set the diagram node positions in SVG coordinates with y increasing downwards and allow space for nodes of radius 27. For Hasse tasks use only covers with the greater element above, directed false and check order. For a specific graph isomorphism use a recall decision or an exact mapping with a unique answer. For unrestricted bijections use the bijection rule. Free responses require a rubric.
