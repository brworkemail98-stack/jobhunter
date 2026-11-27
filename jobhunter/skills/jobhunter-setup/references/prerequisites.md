# What JobHunter needs

Explain these in plain words and check each one. Missing items: tell the user exactly what to do, then wait.

| Need | Why | How to check | If missing |
|---|---|---|---|
| A paid Claude plan with scheduled tasks | the daily run | the scheduling tool exists in this session (ToolSearch for "scheduled task" / create_trigger) | without it JobHunter still works when they say "run JobHunter", just not automatically |
| Claude desktop app, linked to this chat, on the computer that will run JobHunter | reach their files and browser | remote-devices tools present; `get_device_info` answers | ask them to open this chat in the desktop app on that computer and send a message |
| A folder for JobHunter | where the tracker, CVs and settings live | `get_device_info` -> connected folders | `device_request_folder_access` for the folder they choose |
| Claude in Chrome extension, Chrome open | find jobs and fill applications | `tabs_context_mcp` answers | ask them to install Claude in Chrome from the Chrome Web Store and open Chrome |
| Logged into LinkedIn in that Chrome | search and Easy Apply | open linkedin.com/feed and see their name | they log in themselves; never type their password |
| Gmail or Outlook connected to Claude | read replies and confirmations | one search with the connector | SearchMcpRegistry for their provider, then SuggestConnectors |
| Python, LibreOffice or Microsoft Word for PDFs | build CVs and letters | the workspace has python3 and soffice; locally `docx2pdf` with Word works | install the packages in the workspace (`pip install openpyxl python-docx pypdf pyyaml --break-system-packages`) |
| Computer awake at run time | the scheduled run uses their Chrome | — | Windows: Settings -> System -> Power -> sleep "Never" when plugged in. Mac: System Settings -> Battery/Energy -> prevent sleep on power adapter. |
