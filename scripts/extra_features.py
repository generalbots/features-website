"""Curated capabilities for small surfaces whose docs are a single paragraph.

Each row is taken from the shipped UI or the app registry; the evidence path
points at the file that exposes it. Keep this list small and factual.
"""

EXTRA = {
    "events": [
        ("Dead-letter replay", "Inspect failed deliveries and replay them from the events panel.", "botui/ui/suite/events/events.html"),
        ("Native automation", "Turn an event into a native automation rule from the same panel.", "botui/ui/suite/events/events.html"),
        ("Event catalog", "Browse the event types the deployment can emit and consume.", "botui/ui/suite/events/events.html"),
        ("Event registration and ticketing", "Event management with registration and ticketing.", "botserver/src/apps/registry/entries_extra.rs"),
    ],
    "plugins": [
        ("Plugin manager", "List installed plugins and their state in one manager.", "botui/ui/suite/plugins/plugins.html"),
        ("Manifest upload", "Install a plugin by uploading its JSON manifest.", "botui/ui/suite/plugins/plugins.html"),
        ("Tools and channels", "A plugin adds tools and channels to the bot.", "botui/ui/suite/plugins/plugins.html"),
    ],
    "approvals": [
        ("Approval requests", "Create a request with document, class, owner, reviewers and SLA.", "botui/ui/suite/approvals/approvals.html"),
        ("Reviewer and CFO sign-off", "Route a request through reviewer, CFO and signer roles.", "botui/ui/suite/approvals/approvals.html"),
        ("SLA sweep", "Sweep the queue for requests that breached their SLA.", "botui/ui/suite/approvals/approvals.html"),
        ("Delegation and audit trail", "Delegate a review and keep an attributable trail of every action.", "botui/ui/suite/approvals/approvals.html"),
    ],
    "notepad": [
        ("Plain-text notes", "A distraction-free plain notes surface saved in the browser.", "botui/ui/suite/notepad/notepad.html"),
        ("Saved state", "The editor reports when the current note is saved.", "botui/ui/suite/notepad/notepad.html"),
        ("Delete note", "Remove the current note with an explicit action.", "botui/ui/suite/notepad/notepad.html"),
    ],
    "calculator": [
        ("Expression calculator", "Evaluate arithmetic and scientific expressions from the keyboard.", "botui/ui/suite/calculator/calculator.html"),
        ("Unit conversion", "Convert units alongside ordinary calculations.", "botserver/src/apps/registry/entries_extra.rs"),
        ("Calculation history", "Keep the recent results available in the session.", "botui/ui/suite/calculator/calculator.html"),
    ],
    "monitoring": [
        ("Live topology", "Services, sessions, messages and response time as a live SVG topology.", "botui/ui/suite/monitoring/monitoring.html"),
        ("Grid view", "The same deployment data as resource and service panels.", "botui/ui/suite/monitoring/monitoring.html"),
        ("Alerts and health", "Health state and alert history for the deployment.", "botui/ui/suite/monitoring/alerts.html"),
        ("Logs", "Log list with level filtering and a clear action.", "botserver/src/apps/registry/entries_extra.rs"),
    ],
    "jukebox": [
        ("Genre stations", "Pick a genre station from acoustic and ambient to synthwave.", "botui/ui/suite/jukebox/jukebox.html"),
        ("Playlist queue", "Queue tracks and see the current station state.", "botui/ui/suite/jukebox/jukebox.html"),
    ],
    "timer": [
        ("Focus / short break / long break", "Pomodoro-style modes with one-click switching.", "botui/ui/suite/timer/timer.html"),
        ("Start and reset", "Start, pause and reset the current interval.", "botui/ui/suite/timer/timer.html"),
        ("Completion notice", "Signal the end of an interval in the suite.", "botui/ui/suite/timer/timer.html"),
    ],
    "clock-widget": [
        ("Local time", "Desktop tile with the current time.", "botserver/src/apps/registry/entries_extra.rs"),
        ("Date", "Desktop tile with the current date.", "botserver/src/apps/registry/entries_extra.rs"),
    ],
    "calendar": [
        ("Multiple calendars", "Personal, work, team and holiday calendars in one view.", "botui/ui/suite/calendar/calendar.html"),
        ("Upcoming events", "A compact upcoming list beside the calendar grid.", "botui/ui/suite/calendar/calendar.html"),
        ("iCal import / export", "Import an iCal file and export the calendar.", "botui/ui/suite/calendar/calendar.html"),
        ("Conflict detection and invites", "Calendar and scheduling with conflict detection and invites.", "botserver/src/apps/registry/entries.rs"),
    ],
    "preview": [
        ("Generated file preview", "Render the last generated file or document, finalize-only.", "botserver/src/apps/registry/entries_extra.rs"),
        ("Download and open", "Open or download the previewed artifact from the suite.", "botserver/src/apps/registry/entries_extra.rs"),
    ],
    "clock": [
        ("Clock display", "Deprecated clock surface superseded by the Clock Widget.", "botserver/src/apps/registry/entries_extra.rs"),
    ],
}
