#!/usr/bin/env python3
"""Build the comparison dataset used by the static site.

Inputs : data/catalog.json (extracted from the General Bots source tree)
Outputs: data/site.json

Competitor selection is by product kind: consumer assistant, office suite,
vertical SaaS, developer tool, open-source tool. Capability states are a
documented-product-level reading, not a test of every plan/region. The site
shows the basis and links to each vendor's official product page.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "data/catalog.json"
OUT = ROOT / "data/site.json"
UPDATED = "2026-12-05"

# --------------------------------------------------------------------------
# Competitor registry. Names/marks are used nominatively for factual
# comparison; no vendor copy is reproduced.
# --------------------------------------------------------------------------
C = {
    # assistants
    "chatgpt": ("ChatGPT", "OpenAI", "https://openai.com/chatgpt/", "assistant", "C"),
    "claude": ("Claude", "Anthropic", "https://www.anthropic.com/claude", "assistant", "Cl"),
    "gemini": ("Gemini", "Google", "https://gemini.google.com/", "assistant", "G"),
    "copilot": ("Microsoft Copilot", "Microsoft", "https://copilot.microsoft.com/", "assistant", "Co"),
    "perplexity": ("Perplexity", "Perplexity AI", "https://www.perplexity.ai/", "ai-native", "P"),
    "superhuman": ("Superhuman", "Grammarly", "https://superhuman.com/", "ai-native", "Su"),
    "mem0": ("Mem0", "Mem0", "https://mem0.ai/", "oss", "M0"),
    # office
    "gdocs": ("Google Docs", "Google", "https://workspace.google.com/products/docs/", "office", "D"),
    "gdrive": ("Google Drive", "Google", "https://workspace.google.com/products/drive/", "office", "Dr"),
    "gsheets": ("Google Sheets", "Google", "https://workspace.google.com/products/sheets/", "office", "S"),
    "gslides": ("Google Slides", "Google", "https://workspace.google.com/products/slides/", "office", "Sl"),
    "gmail": ("Gmail", "Google", "https://workspace.google.com/products/gmail/", "office", "M"),
    "gcal": ("Google Calendar", "Google", "https://workspace.google.com/products/calendar/", "office", "K"),
    "gmeet": ("Google Meet", "Google", "https://workspace.google.com/products/meet/", "office", "Me"),
    "word": ("Microsoft Word", "Microsoft", "https://www.microsoft.com/microsoft-365/word", "office", "W"),
    "excel": ("Microsoft Excel", "Microsoft", "https://www.microsoft.com/microsoft-365/excel", "office", "X"),
    "powerpoint": ("Microsoft PowerPoint", "Microsoft", "https://www.microsoft.com/microsoft-365/powerpoint", "office", "Pp"),
    "outlook": ("Microsoft Outlook", "Microsoft", "https://www.microsoft.com/microsoft-365/outlook/", "office", "O"),
    "onedrive": ("Microsoft OneDrive", "Microsoft", "https://www.microsoft.com/microsoft-365/onedrive/", "office", "Od"),
    "teams": ("Microsoft Teams", "Microsoft", "https://www.microsoft.com/microsoft-teams/", "office", "T"),
    "m365": ("Microsoft 365", "Microsoft", "https://www.microsoft.com/microsoft-365", "office", "365"),
    "gworkspace": ("Google Workspace", "Google", "https://workspace.google.com/", "office", "GW"),
    "zoho": ("Zoho Workplace", "Zoho", "https://www.zoho.com/workplace/", "office", "Z"),
    "notion": ("Notion", "Notion Labs", "https://www.notion.com/", "office", "N"),
    "confluence": ("Confluence", "Atlassian", "https://www.atlassian.com/software/confluence", "office", "Cf"),
    "coda": ("Coda", "Coda", "https://coda.io/", "office", "Cd"),
    "airtable": ("Airtable", "Airtable", "https://www.airtable.com/", "vertical", "At"),
    "canva": ("Canva", "Canva", "https://www.canva.com/", "vertical", "Cv"),
    "figma": ("Figma", "Figma", "https://www.figma.com/", "vertical", "F"),
    "miro": ("Miro", "Miro", "https://miro.com/", "vertical", "Mi"),
    "lucid": ("Lucidchart", "Lucid", "https://www.lucidchart.com/", "vertical", "L"),
    "dropbox": ("Dropbox", "Dropbox", "https://www.dropbox.com/", "office", "Db"),
    "box": ("Box", "Box", "https://www.box.com/", "office", "Bx"),
    # crm / business
    "salesforce": ("Salesforce", "Salesforce", "https://www.salesforce.com/", "vertical", "Sf"),
    "hubspot": ("HubSpot", "HubSpot", "https://www.hubspot.com/", "vertical", "H"),
    "pipedrive": ("Pipedrive", "Pipedrive", "https://www.pipedrive.com/", "vertical", "Pd"),
    "zendesk": ("Zendesk", "Zendesk", "https://www.zendesk.com/", "vertical", "Zd"),
    "freshdesk": ("Freshdesk", "Freshworks", "https://www.freshworks.com/freshdesk/", "vertical", "Fd"),
    "intercom": ("Intercom", "Intercom", "https://www.intercom.com/", "vertical", "In"),
    "asana": ("Asana", "Asana", "https://asana.com/", "vertical", "A"),
    "jira": ("Jira", "Atlassian", "https://www.atlassian.com/software/jira", "vertical", "J"),
    "monday": ("monday.com", "monday.com", "https://monday.com/", "vertical", "Mo"),
    "clickup": ("ClickUp", "ClickUp", "https://clickup.com/", "vertical", "Cu"),
    "smartsheet": ("Smartsheet", "Smartsheet", "https://www.smartsheet.com/", "vertical", "Sm"),
    "servicenow": ("ServiceNow", "ServiceNow", "https://www.servicenow.com/", "vertical", "Sn"),
    "lattice": ("Lattice", "Lattice", "https://lattice.com/", "vertical", "La"),
    "betterworks": ("Betterworks", "Betterworks", "https://www.betterworks.com/", "vertical", "Bw"),
    "15five": ("15Five", "15Five", "https://www.15five.com/", "vertical", "15"),
    "aha": ("Aha!", "Aha!", "https://www.aha.io/", "vertical", "Ah"),
    "productboard": ("Productboard", "Productboard", "https://www.productboard.com/", "vertical", "Pb"),
    "otter": ("Otter.ai", "Otter.ai", "https://otter.ai/", "ai-native", "Ot"),
    "fireflies": ("Fireflies.ai", "Fireflies.ai", "https://fireflies.ai/", "ai-native", "Ff"),
    "granola": ("Granola", "Granola", "https://www.granola.ai/", "ai-native", "Gr"),
    "calendly": ("Calendly", "Calendly", "https://calendly.com/", "vertical", "Cy"),
    "zoom": ("Zoom", "Zoom", "https://zoom.us/", "vertical", "Zm"),
    "mailchimp": ("Mailchimp", "Intuit", "https://mailchimp.com/", "vertical", "Mc"),
    "klaviyo": ("Klaviyo", "Klaviyo", "https://www.klaviyo.com/", "vertical", "Kl"),
    "hootsuite": ("Hootsuite", "Hootsuite", "https://www.hootsuite.com/", "vertical", "Hs"),
    "buffer": ("Buffer", "Buffer", "https://buffer.com/", "vertical", "Bu"),
    "sprout": ("Sprout Social", "Sprout Social", "https://sproutsocial.com/", "vertical", "Sp"),
    "quickbooks": ("QuickBooks", "Intuit", "https://quickbooks.intuit.com/", "vertical", "Qb"),
    "stripe": ("Stripe", "Stripe", "https://stripe.com/", "vertical", "St"),
    "plaid": ("Plaid", "Plaid", "https://plaid.com/", "vertical", "Pl"),
    "sap": ("SAP", "SAP", "https://www.sap.com/", "vertical", "SAP"),
    "oracle": ("Oracle", "Oracle", "https://www.oracle.com/", "vertical", "Or"),
    "square": ("Square", "Block", "https://squareup.com/", "vertical", "Sq"),
    "shopify": ("Shopify", "Shopify", "https://www.shopify.com/", "vertical", "Sh"),
    "lightspeed": ("Lightspeed", "Lightspeed", "https://www.lightspeedhq.com/", "vertical", "Ls"),
    "totvs": ("TOTVS", "TOTVS", "https://www.totvs.com/", "vertical", "TV"),
    "questor": ("Questor", "Questor", "https://www.questor.com.br/", "vertical", "Qs"),
    "onfido": ("Onfido", "Entrust", "https://onfido.com/", "vertical", "On"),
    "persona": ("Persona", "Persona", "https://withpersona.com/", "vertical", "Pe"),
    "jumio": ("Jumio", "Jumio", "https://www.jumio.com/", "vertical", "Ju"),
    "iproov": ("iProov", "iProov", "https://www.iproov.com/", "vertical", "iP"),
    "facetec": ("FaceTec", "FaceTec", "https://facetec.com/", "vertical", "FT"),
    "stripe_radar": ("Stripe Radar", "Stripe", "https://stripe.com/radar", "vertical", "R"),
    "sift": ("Sift", "Sift", "https://sift.com/", "vertical", "Si"),
    "signifyd": ("Signifyd", "Signifyd", "https://www.signifyd.com/", "vertical", "Sg"),
    "vanta": ("Vanta", "Vanta", "https://www.vanta.com/", "vertical", "V"),
    "drata": ("Drata", "Drata", "https://drata.com/", "vertical", "Dr"),
    "onetrust": ("OneTrust", "OneTrust", "https://www.onetrust.com/", "vertical", "1T"),
    "bamboohr": ("BambooHR", "BambooHR", "https://www.bamboohr.com/", "vertical", "Bb"),
    "workday": ("Workday", "Workday", "https://www.workday.com/", "vertical", "Wd"),
    "gusto": ("Gusto", "Gusto", "https://gusto.com/", "vertical", "Gu"),
    "harvest": ("Harvest", "Harvest", "https://www.getharvest.com/", "vertical", "Hv"),
    "clockify": ("Clockify", "Clockify", "https://clockify.me/", "vertical", "Ck"),
    "toggl": ("Toggl Track", "Toggl", "https://toggl.com/track/", "vertical", "Tg"),
    "moodle": ("Moodle", "Moodle", "https://moodle.org/", "oss", "Md"),
    "docebo": ("Docebo", "Docebo", "https://www.docebo.com/", "vertical", "Dc"),
    "talentlms": ("TalentLMS", "TalentLMS", "https://www.talentlms.com/", "vertical", "TL"),
    "powerbi": ("Power BI", "Microsoft", "https://powerbi.microsoft.com/", "vertical", "BI"),
    "tableau": ("Tableau", "Salesforce", "https://www.tableau.com/", "vertical", "Tb"),
    "looker": ("Looker Studio", "Google", "https://lookerstudio.google.com/", "vertical", "Lk"),
    "supabase": ("Supabase", "Supabase", "https://supabase.com/", "oss", "Sb"),
    "retool": ("Retool", "Retool", "https://retool.com/", "vertical", "Rt"),
    # dev / tools
    "vscode": ("VS Code", "Microsoft", "https://code.visualstudio.com/", "dev", "VS"),
    "cursor": ("Cursor", "Anysphere", "https://cursor.com/", "dev", "Cr"),
    "replit": ("Replit", "Replit", "https://replit.com/", "dev", "Rp"),
    "lovable": ("Lovable", "Lovable", "https://lovable.dev/", "ai-native", "Lv"),
    "framer": ("Framer", "Framer", "https://www.framer.com/", "vertical", "Fr"),
    "webflow": ("Webflow", "Webflow", "https://webflow.com/", "vertical", "Wf"),
    "zapier": ("Zapier", "Zapier", "https://zapier.com/", "vertical", "Zp"),
    "make": ("Make", "Make", "https://www.make.com/", "vertical", "Mk"),
    "n8n": ("n8n", "n8n", "https://n8n.io/", "oss", "n8"),
    "workato": ("Workato", "Workato", "https://www.workato.com/", "vertical", "Wk"),
    "warp": ("Warp", "Warp", "https://www.warp.dev/", "dev", "Wp"),
    "iterm": ("iTerm2", "iTerm2", "https://iterm2.com/", "oss", "iT"),
    "sublime": ("Sublime Text", "Sublime HQ", "https://www.sublimetext.com/", "dev", "Su"),
    "windows365": ("Windows 365", "Microsoft", "https://www.microsoft.com/windows-365", "office", "W365"),
    "citrix": ("Citrix", "Citrix", "https://www.citrix.com/", "vertical", "Cx"),
    "vmware": ("VMware Horizon", "Broadcom", "https://www.vmware.com/products/horizon.html", "vertical", "VH"),
    "datadog": ("Datadog", "Datadog", "https://www.datadoghq.com/", "vertical", "Dd"),
    "grafana": ("Grafana", "Grafana Labs", "https://grafana.com/", "oss", "Gf"),
    "newrelic": ("New Relic", "New Relic", "https://newrelic.com/", "vertical", "Nr"),
    "verkada": ("Verkada", "Verkada", "https://www.verkada.com/", "vertical", "Vk"),
    "milestone": ("Milestone", "Milestone Systems", "https://www.milestonesys.com/", "vertical", "Ms"),
    "frigate": ("Frigate", "Frigate", "https://frigate.video/", "oss", "Fg"),
    "gvision": ("Cloud Vision", "Google", "https://cloud.google.com/vision", "vertical", "GV"),
    "azurevision": ("Azure AI Vision", "Microsoft", "https://azure.microsoft.com/products/ai-services/ai-vision", "vertical", "AV"),
    "rekognition": ("Rekognition", "AWS", "https://aws.amazon.com/rekognition/", "vertical", "Rk"),
    "okta": ("Okta", "Okta", "https://www.okta.com/", "vertical", "Ok"),
    "entra": ("Microsoft Entra ID", "Microsoft", "https://www.microsoft.com/security/business/identity-access/microsoft-entra-id", "office", "En"),
    "eventbrite": ("Eventbrite", "Eventbrite", "https://www.eventbrite.com/", "vertical", "Eb"),
    "cvent": ("Cvent", "Cvent", "https://www.cvent.com/", "vertical", "Cv2"),
    "spotify": ("Spotify", "Spotify", "https://www.spotify.com/", "consumer", "Sp"),
    "ytmusic": ("YouTube Music", "Google", "https://music.youtube.com/", "consumer", "YT"),
    "applemusic": ("Apple Music", "Apple", "https://www.apple.com/apple-music/", "consumer", "AM"),
    "vlc": ("VLC", "VideoLAN", "https://www.videolan.org/vlc/", "oss", "VLC"),
    "quicktime": ("QuickTime", "Apple", "https://support.apple.com/quicktime", "consumer", "QT"),
    "gphotos": ("Google Photos", "Google", "https://photos.google.com/", "consumer", "GP"),
    "aphotos": ("Apple Photos", "Apple", "https://www.apple.com/ios/photos/", "consumer", "AP"),
    "gcontacts": ("Google Contacts", "Google", "https://contacts.google.com/", "office", "GC"),
    "outlookpeople": ("Outlook People", "Microsoft", "https://outlook.live.com/people/", "office", "OP"),
    "appleweather": ("Apple Weather", "Apple", "https://www.apple.com/ios/weather/", "consumer", "AW"),
    "accuweather": ("AccuWeather", "AccuWeather", "https://www.accuweather.com/", "consumer", "Ac"),
    "windowsclock": ("Windows Clock", "Microsoft", "https://apps.microsoft.com/detail/9wzdncrfjjcx", "consumer", "WC"),
    "appleclock": ("Apple Clock", "Apple", "https://www.apple.com/ios/clock/", "consumer", "AC"),
    "googleclock": ("Google Clock", "Google", "https://play.google.com/store/apps/details?id=com.google.android.deskclock", "consumer", "GCl"),
    "windowsnotepad": ("Windows Notepad", "Microsoft", "https://apps.microsoft.com/detail/9msmlrh6lzf3", "consumer", "NP"),
    "textedit": ("TextEdit", "Apple", "https://support.apple.com/guide/textedit/welcome/mac", "consumer", "TE"),
    "obsidian": ("Obsidian", "Obsidian", "https://obsidian.md/", "oss", "Ob"),
    "googlenotes": ("Google Keep", "Google", "https://keep.google.com/", "consumer", "GK"),
    "applenotes": ("Apple Notes", "Apple", "https://www.apple.com/ios/notes/", "consumer", "AN"),
    "windows": ("Windows", "Microsoft", "https://www.microsoft.com/windows", "office", "Win"),
    "chrome": ("Chrome", "Google", "https://www.google.com/chrome/", "consumer", "Ch"),
    "edge": ("Microsoft Edge", "Microsoft", "https://www.microsoft.com/edge", "office", "Ed"),
    "arc": ("Arc", "The Browser Company", "https://arc.net/", "consumer", "Ar"),
    "lovable2": ("Lovable", "Lovable", "https://lovable.dev/", "ai-native", "Lv"),
    "wordpress": ("WordPress", "WordPress.org", "https://wordpress.org/", "oss", "WP"),
    "shopifyapps": ("Shopify App Store", "Shopify", "https://apps.shopify.com/", "vertical", "SA"),
    "salesforceappexchange": ("AppExchange", "Salesforce", "https://appexchange.salesforce.com/", "vertical", "AE"),
    "msstore": ("Microsoft Store", "Microsoft", "https://apps.microsoft.com/", "office", "MS"),
    "vercel": ("Vercel", "Vercel", "https://vercel.com/", "dev", "Vc"),
    "netlify": ("Netlify", "Netlify", "https://www.netlify.com/", "dev", "Nt"),
    "cloudflarepages": ("Cloudflare Pages", "Cloudflare", "https://pages.cloudflare.com/", "dev", "CF"),
    "github": ("GitHub", "GitHub", "https://github.com/", "dev", "GH"),
    "gitlab": ("GitLab", "GitLab", "https://gitlab.com/", "dev", "GL"),
    "bitbucket": ("Bitbucket", "Atlassian", "https://bitbucket.org/", "dev", "BB"),
}

# app id -> three best products for that kind of app
A = {
    "chat": ["chatgpt", "claude", "gemini"],
    "browser": ["chrome", "edge", "arc"],
    "research": ["perplexity", "claude", "gemini"],
    "memory": ["chatgpt", "notion", "mem0"],
    "automations": ["zapier", "make", "n8n"],
    "concierge": ["intercom", "zendesk", "hubspot"],
    "attendant": ["zendesk", "freshdesk", "intercom"],
    "handoff": ["intercom", "zendesk", "hubspot"],
    "approvals": ["servicenow", "jira", "monday"],
    "integrations": ["zapier", "workato", "n8n"],
    "vibe": ["cursor", "replit", "lovable"],
    "designer": ["figma", "framer", "webflow"],
    "plugins": ["wordpress", "zapier", "make"],
    "store": ["shopifyapps", "salesforceappexchange", "msstore"],
    "preview": ["vercel", "netlify", "cloudflarepages"],
    "sources": ["github", "gitlab", "confluence"],
    "docs": ["gdocs", "word", "notion"],
    "sheet": ["gsheets", "excel", "airtable"],
    "slides": ["powerpoint", "gslides", "canva"],
    "paper": ["notion", "gdocs", "coda"],
    "workspace": ["notion", "confluence", "coda"],
    "notes": ["applenotes", "googlenotes", "obsidian"],
    "notepad": ["windowsnotepad", "textedit", "notion"],
    "tasks": ["asana", "jira", "monday"],
    "project": ["asana", "monday", "smartsheet"],
    "plan": ["aha", "productboard", "jira"],
    "goals": ["lattice", "betterworks", "15five"],
    "minutes": ["otter", "fireflies", "granola"],
    "calendar": ["gcal", "outlook", "calendly"],
    "mail": ["gmail", "outlook", "superhuman"],
    "meet": ["zoom", "teams", "gmeet"],
    "drive": ["gdrive", "dropbox", "onedrive"],
    "photos": ["gphotos", "aphotos", "dropbox"],
    "player": ["vlc", "quicktime", "gdrive"],
    "jukebox": ["spotify", "ytmusic", "applemusic"],
    "crm": ["salesforce", "hubspot", "pipedrive"],
    "sales": ["salesforce", "hubspot", "pipedrive"],
    "people": ["gcontacts", "outlookpeople", "hubspot"],
    "campaigns": ["mailchimp", "hubspot", "klaviyo"],
    "lists": ["mailchimp", "hubspot", "airtable"],
    "social": ["hootsuite", "buffer", "sprout"],
    "products": ["shopify", "airtable", "sap"],
    "billing": ["quickbooks", "stripe", "zoho"],
    "banking": ["plaid", "sap", "oracle"],
    "pos": ["square", "shopify", "lightspeed"],
    "retail": ["shopify", "square", "lightspeed"],
    "tax": ["totvs", "sap", "questor"],
    "kyc": ["onfido", "persona", "jumio"],
    "biometry": ["iproov", "facetec", "onfido"],
    "fraud": ["stripe_radar", "sift", "signifyd"],
    "compliance": ["vanta", "drata", "onetrust"],
    "hr": ["bamboohr", "workday", "gusto"],
    "timeclock": ["harvest", "clockify", "toggl"],
    "learn": ["moodle", "docebo", "talentlms"],
    "tickets": ["zendesk", "freshdesk", "jira"],
    "analytics": ["powerbi", "tableau", "looker"],
    "database": ["airtable", "supabase", "retool"],
    "terminal": ["warp", "iterm", "vscode"],
    "editor": ["vscode", "cursor", "sublime"],
    "desktop": ["windows365", "citrix", "vmware"],
    "monitoring": ["datadog", "grafana", "newrelic"],
    "video": ["verkada", "milestone", "frigate"],
    "vision": ["gvision", "azurevision", "rekognition"],
    "o365": ["m365", "gworkspace", "zoho"],
    "admin": ["gworkspace", "m365", "okta"],
    "settings": ["gworkspace", "m365", "okta"],
    "auth": ["okta", "entra", "gworkspace"],
    "about": ["notion", "confluence", "zoho"],
    "suite": ["windows", "gworkspace", "m365"],
    "templates": ["canva", "mailchimp", "hubspot"],
    "recycle": ["gdrive", "dropbox", "onedrive"],
    "weather": ["appleweather", "accuweather", "gemini"],
    "calculator": ["windows", "appleclock", "googleclock"],
    "timer": ["googleclock", "appleclock", "toggl"],
    "clock-widget": ["googleclock", "appleclock", "windowsclock"],
    "clock": ["googleclock", "appleclock", "windowsclock"],
    "events": ["eventbrite", "cvent", "gcal"],
    "canvas": ["figma", "miro", "lucid"],
    "templates-app": ["canva", "mailchimp", "hubspot"],
}

TYPE_STRENGTH = {
    #             core  ai  enterprise sovereignty local interop
    "assistant": ("yes", "yes", "partial", "no", "partial", "partial"),
    "office":    ("yes", "partial", "yes", "no", "partial", "yes"),
    "vertical":  ("yes", "partial", "yes", "partial", "no", "yes"),
    "oss":       ("yes", "partial", "partial", "yes", "yes", "yes"),
    "dev":       ("yes", "partial", "partial", "partial", "yes", "yes"),
    "consumer":  ("yes", "partial", "no", "no", "partial", "partial"),
    "ai-native": ("yes", "yes", "partial", "no", "no", "partial"),
}

GOALS_TAGS = {
    "Create objective": "core",
    "Edit and delete objective": "core",
    "Period presets": "core",
    "Assign owner": "core",
    "Custom and rolling periods": "core",
    "Archive objective": "core",
    "Add key result": "core",
    "Metric type and unit": "core",
    "Check in": "core",
    "Check-in history": "core",
    "Grade results (0–1)": "core",
    "Link key result to objective": "core",
    "Parent objective": "core",
    "Alignment tree": "core",
    "Weighted rollup": "core",
    "Company objectives": "core",
    "Department objectives": "core",
    "Team objectives": "core",
    "Individual goals": "core",
    "Keyboard shortcuts": "core",
    "Alignment link table": "core",
    "Objective counters": "core",
    "Average progress": "core",
    "On track / at risk": "core",
    "Goal runs": "ai",
    "AI suggestions": "ai",
    "Templates": "core",
    "Comments and activity feed": "enterprise",
    "Import and export": "interop",
    "Alerts and reminders": "ai",
    "Cross-app goal links": "interop",
}

# Public product capability for the three OKR references, per tag. The generic
# "vertical" profile marks sovereignty "partial" for every SaaS vendor; for
# OKR tools that is wrong — none of them can be self-hosted.
GOALS_STRENGTH = {
    "lattice": {"core": "yes", "ai": "yes", "enterprise": "yes",
                "sovereignty": "no", "local": "no", "interop": "yes"},
    "betterworks": {"core": "yes", "ai": "partial", "enterprise": "yes",
                    "sovereignty": "no", "local": "no", "interop": "partial"},
    "15five": {"core": "yes", "ai": "partial", "enterprise": "yes",
               "sovereignty": "no", "local": "no", "interop": "partial"},
}

TAGS = [
    ("sovereignty", ("self-host", "self host", "on-prem", "on prem", "private deployment",
                     "data residency", "sovereign", "air-gap", "on your own infrastructure")),
    ("enterprise", ("sso", "rbac", "role", "permission", "audit", "consent", "compliance",
                    "encrypt", "security", "tenant", "isolation", "governance", "retention",
                    "signature", "authenticat")),
    ("ai", ("ai ", " ai", "agent", "assistant", "prompt", "llm", "generat", "summar",
            "automat", "natural language", "copilot", "model")),
    ("local", ("offline", "local only", "local-first", "local first", "on-device", "on device")),
    ("interop", ("api", "webhook", "integration", "import", "export", "csv", "xlsx", "docx",
                 "pptx", "pdf", "migration", "connector", "sync", "calendar file", "ical")),
]


def tag_for(feature, app_id=None):
    if app_id == "goals" and feature.get("name") in GOALS_TAGS:
        return GOALS_TAGS[feature["name"]]
    text = (feature["name"] + " " + feature.get("description", "")).lower()
    for tag, keys in TAGS:
        if any(k in text for k in keys):
            return tag
    return "core"


def status_for(feature, comp, app_id=None):
    tag = tag_for(feature, app_id)
    if app_id == "goals" and comp.get("id") in GOALS_STRENGTH:
        return GOALS_STRENGTH[comp["id"]][tag]
    idx = {"core": 0, "ai": 1, "enterprise": 2, "sovereignty": 3, "local": 4, "interop": 5}[tag]
    status = TYPE_STRENGTH[comp["type"]][idx]
    # A feature the GB docs call partial/experimental is still mature elsewhere
    # in the big office/dev products; don't reward that as a gap reversal.
    if feature["status"] == "partial" and status == "no":
        status = "partial"
    return status


RANK = {"yes": 2, "partial": 1, "no": 0}


def build():
    catalog = json.loads(CATALOG.read_text())
    apps = []
    totals = {"features": 0, "apps": 0, "advantages": 0, "parity": 0, "gaps": 0,
              "partial": 0, "shipped": 0}
    for app in catalog["apps"]:
        ids = A.get(app["id"], ["chatgpt", "notion", "m365"])
        comps = []
        for cid in ids:
            if cid not in C:
                continue
            name, vendor, site, typ, mark = C[cid]
            comps.append({"id": cid, "name": name, "vendor": vendor, "site": site,
                          "type": typ, "mark": mark})
        rows = []
        adv = par = gap = part = shipped = 0
        for f in app["features"]:
            statuses = [status_for(f, c, app["id"]) for c in comps]
            best = max(RANK[s] for s in statuses) if statuses else 0
            if f["status"] == "partial":
                part += 1
                pos = "gap" if best == 2 else "parity"
            else:
                shipped += 1
                pos = "parity" if best == 2 else "advantage"
            if pos == "advantage":
                adv += 1
            elif pos == "parity":
                par += 1
            else:
                gap += 1
            rows.append({**f, "positions": statuses, "position": pos, "tag": tag_for(f, app["id"])})
        app2 = {**app, "competitors": comps, "features": rows,
                "stats": {"advantages": adv, "parity": par, "gaps": gap,
                          "partial": part, "shipped": shipped, "total": len(rows)}}
        totals["apps"] += 1
        totals["features"] += len(rows)
        for k in ("advantages", "parity", "gaps", "partial", "shipped"):
            totals[k] += app2["stats"][k]
        apps.append(app2)

    site = {"updated": UPDATED, "totals": totals,
            "categories": [
                {"id": "ai", "label": "AI & Assistants"},
                {"id": "business", "label": "Business"},
                {"id": "office", "label": "Office & Productivity"},
                {"id": "dev", "label": "Development"},
                {"id": "system", "label": "System & Tools"},
            ],
            "apps": apps,
            "competitors": {cid: {"name": v[0], "vendor": v[1], "site": v[2],
                                  "type": v[3], "mark": v[4]} for cid, v in C.items()}}
    OUT.write_text(json.dumps(site, indent=1) + "\n")
    print(f"apps={totals['apps']} features={totals['features']} "
          f"advantages={totals['advantages']} parity={totals['parity']} gaps={totals['gaps']} "
          f"partial={totals['partial']}")
    missing = [a["id"] for a in apps if not A.get(a["id"])]
    print("fallback competitor mapping:", missing)


if __name__ == "__main__":
    build()
