# meeting-to-tasks

A Claude Code skill that turns meetings into tasks on one ongoing board.

Give it a Fathom share link, a transcript file or pasted text. It opens a board page on claude.ai where you review the tasks and their suggested owners before they are added. The board has:

- a board: Unclear, To do, In progress and Done
- a client tag on each task, with filters for client and owner
- a separate meeting log tab, where each meeting opens to its summary and timed key notes
- an Add meeting button: paste a Fathom link, check the suggested tasks, and add them without leaving the page (needs Fathom connected on claude.ai, or paste the transcript)
- a **Board summary** you can edit, copy, or send to a Slack channel you pick

## Install

In Claude Code:

    /plugin marketplace add matthew-the-kiln/meeting-to-tasks
    /plugin install meeting-to-tasks@meeting-to-tasks

## Use

    /meeting-to-tasks:meeting-to-tasks https://fathom.video/share/...

Or just ask: "turn this call into tasks".

## What you need

- Python 3 and `curl`
- Claude Code signed in to claude.ai, with the claude-artifacts tools, to create the page
- Slack connected in claude.ai under Settings > Connectors, only to use **Send to Slack**

## Who can do what

Boards start private. The owner shares one from its Share menu and picks a role for each person:

| Role | View the board and log | Add, edit, move or delete tasks and meetings, change settings | Change the page itself |
| --- | --- | --- | --- |
| Viewer or Commenter | Yes | No | No |
| Contributor | Yes | Yes | No |
| Editor or Owner | Yes | Yes | Yes |

- Give teammates **Contributor** if they work on tasks, and **Viewer** if they only need to follow along.
- People outside your organization can only make changes as Editors.
- Everyone needs to be signed in to claude.ai to see the tasks. Anyone who can open the board can also open its recording links.

## Good to know

- It asks which board to use each time. For a new board it asks for the name and settings, then for the first meeting, which you can skip and add later.
- Meetings added from a Fathom link keep that link, so anyone who can open the board can play the call. Ask for no recording link to leave it out.
- Nothing is sent to Slack by itself. Someone picks a channel and confirms, and it posts from their own Slack account. To disconnect or switch accounts, use the link in the pop-up, which opens claude.ai's connector settings.
- With The Kiln's `brand-guide` plugin installed, pages use the Kiln brand. Without it, they use a plain default style.
