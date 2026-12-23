# POC sandbox setup guide

Goal: a sandbox that mirrors the prospect's real scenario within 2 working days of the technical-win call.

1. **Agree success criteria in writing** (3-5 items, e.g. "create a project from our template in under a minute", "Jira status syncs both ways", "SSO with Azure AD works").
2. **Pick the seed dataset** for the persona (`python run.py` writes `reports/demo_sandboxes/*.json`), then rename customers and templates to match the prospect's language.
3. **Load their templates.** Rebuild their top 2-3 project templates from their spreadsheets: phases, durations, dependencies, customer tasks.
4. **Integrations:** connect only what the success criteria need (CRM trigger, Jira, SSO). Note anything that needs the customer's admin (SSO metadata, Jira API token) and request it on day 1.
5. **Users and roles:** create their evaluators with the right roles. Set customer-portal users to see their own project only.
6. **Dry run** the success criteria yourself. Record a 3-minute walkthrough so evaluators can repeat it alone.
7. **Check-ins:** 15 minutes twice a week. Log every question as a POC tracker item with owner and status.
8. **Close:** review each success criterion with a pass/fail result and agree next steps.

Common blockers: SSO metadata not shared, a sandbox missing their real template, too many success criteria. Keep the scope to the 3-5 agreed criteria.
