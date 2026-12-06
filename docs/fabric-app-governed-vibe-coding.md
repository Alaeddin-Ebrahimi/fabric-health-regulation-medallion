# Fabric app: vibe coded, but governed

**Name check:** "Fabric Apps" is the product. **Rayfin** is the SDK and CLI it is built on (`npx rayfin ...`). They are the same thing seen from two sides. ([What are Fabric Apps?](https://learn.microsoft.com/fabric/apps/overview), [Rayfin CLI tutorial](https://learn.microsoft.com/fabric/apps/create-app-with-cli))

## The idea in one line
You describe the app to a coding agent (GitHub Copilot, Claude Code) and it writes the TypeScript. The difference from a random vibe-coded web app is where it lands: a **Fabric item** inside your workspace, with Fabric sign-in, workspace roles, Git and deployment pipelines around it.

## Planned app: Health Regulation Alert Desk
A small app on top of this lakehouse for the operator who receives the alert digest.

| Screen | Data source | Connector |
|---|---|---|
| Alert inbox: today's alerts by rule and severity | `gold_alerts` | Lakehouse SQL analytics endpoint (`fabric-sqlanalytics`, read-only) |
| Practitioner lookup: registrations, notifications, investigations | `gold_dim_practitioner`, gold facts | Same lakehouse connector |
| KPIs: open investigations, avg investigation days | `sm_health_regulation` measures | Semantic model (`fabric-semanticmodel`, `executeQuery`) |
| Acknowledge or snooze an alert, with a note | App-owned entity `AlertAction` | Rayfin data model (`@entity()`), stored by the app |

The lakehouse stays read-only to the app. Anything the operator writes back goes to the app's own table, so the medallion layers are never edited by a UI.

## Build steps
```bash
npm create @microsoft/rayfin@latest -- health-alert-desk --workspace Fabric_Health_Regulation_Practice
cd health-alert-desk
npx rayfin login
npm run pack:add -- data-modeling          # app-owned AlertAction entity
npx rayfin connector search --workspace-id <id> --type fabric-sqlanalytics --json
npx rayfin dev                              # local run
npx rayfin up --dry-run && npx rayfin up    # deploy to the workspace
```
Prerequisites: Node.js and npm, Contributor (or higher) on the workspace, and a Fabric sign-in in the browser for `rayfin login`.

## Where the governance comes from
| Concern | How Fabric handles it |
|---|---|
| Who can open it | Fabric authentication is mandatory to deploy. Hosted assets can require Fabric item access. |
| Who can change it | Workspace roles (Admin, Member, Contributor, Viewer). Only Contributor and above can deploy. |
| What data it sees | Connectors use the signed-in user's access to the lakehouse and semantic model. Server functions run as the app identity (currently the item owner), so grant only what they need. |
| Version control | The app is a Fabric item that supports **Git integration**. Connect the workspace to this repo and every change is a commit. Rollback = check out the prior commit and `npx rayfin up`. |
| Dev, test, prod | **Deployment pipelines** promote the app across workspaces. **Variable libraries** hold environment-specific values. |
| Audit | The app shows up next to the lakehouse, pipeline and report in the workspace lineage and in Fabric's admin monitoring. |

## Talking points for the video
1. "Vibe coding is fine for a prototype. In a company the question is who can see the data and who can ship changes."
2. Show the prompt, the generated code, then the same app as an item in the workspace next to the lakehouse.
3. Show Source control: the commit that added the app.
4. Show a Viewer account opening it, and failing to deploy.
5. Close: "Same speed as vibe coding, but it lives inside the platform's guardrails."
