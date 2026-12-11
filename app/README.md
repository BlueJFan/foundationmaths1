# Revision Studio

Run from the repository root using the installed Node.js and npm.

    npm.cmd --prefix app ci
    npm.cmd --prefix app run dev

The app runs client-side. Local progress and SM-2 schedules belong to the browser origin. Use Backup & restore to transfer them. A timed mock resumes on reload in the same tab. Its deadline keeps running in the background.

    npm.cmd --prefix app run build
    npm.cmd --prefix app run lint
    npm.cmd --prefix app test
    .\.venv\Scripts\python.exe scripts\verify_demo.py
    .\.venv\Scripts\python.exe scripts\export_pdfs.py app/src/lessons/demo.json
    .\.venv\Scripts\python.exe scripts\export_mock_exam.py app/src/lessons/demo.json

The offline exporters use Python Playwright, Chromium and the app's local npm packages. Outputs go to exports/<slug>/. The mock exporter accepts one or more JSON paths. With no paths it samples the registered lessons. Use --name to choose a prefix, for example

    .\.venv\Scripts\python.exe scripts\export_mock_exam.py --name mixed

A full paper gives 120 minutes for 10 compulsory questions. Smaller banks scale to 12 minutes per question. Card estimates describe the study workload. The guide and question bank cover Full Week with badges for excluded items. The mock and cheat sheet are exam-only. See AGENTS.md and SYLLABUS_PLAN.md before authoring weeks.
