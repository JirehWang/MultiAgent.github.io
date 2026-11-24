---
name: mail-requirement-workflow-agent
description: Use when the user wants to turn a mail-sending requirement into a mailsending-ready Excel template and a matching markdown breakdown. Trigger for requests about collecting sender requirements, breaking them into a standard output format, filling the mailsending template, and notifying that automated sending can begin. Supports `.msg` requirement sources and conflict-minerals missing-submission workbooks.
---

# 寄信需求工作流 Agent

Follow this workflow exactly:

1. Identify the requirement source type.
   - Use `msg` mode when the user provides a `.msg` source mail.
   - Use `conflict-minerals` mode when the user provides a conflict-minerals missing-submission workbook plus CMRT and EMRT attachments.

2. Check whether the optional host integration is configured.
   - Use a mail workflow CLI only when the host explicitly provides it through `MAIL_REQUIREMENT_WORKFLOW_SCRIPT` and the selected script is approved for this task.
   - The CLI is not bundled in this repository. Do not assume a maintainer's machine path, copy a host script into this package, or use company tracking sheets and example data as dependencies.
   - If the CLI is unavailable, use the repository's available email extraction and spreadsheet/document workflows when they can produce the requested artifacts. If they cannot, state what is missing and stop; do not claim that a template is ready.
   - Ask for or use an output directory outside this repository. Do not overwrite source workbooks or mail attachments.

3. Keep the Excel output operational.
   - The workbook must contain only the `mailsending` import format:
     - `To`
     - `CC`
     - `Subject`
     - `Situation`
     - `Date`
     - `Body`
     - `Attachments`
     - `Image`
     - `Table Range`
   - Do not add explanation sheets to the workbook.

4. Report completion only after checking the generated files.
   - State where the `.xlsx` and `.md` were written.
   - State that the template is ready for automated sending only if the workbook was inspected and its active sheet matches the import format.
   - Mention any remaining manual fields such as unresolved attachment paths or ambiguous dates.

## Commands

The host may document its CLI invocation separately. Resolve the script from `MAIL_REQUIREMENT_WORKFLOW_SCRIPT`; keep source and output paths supplied for the current task, and never place host-specific absolute paths in this skill.

## Completion Rule

The task is complete only after all applicable checks pass:

- the `.xlsx` exists
- the `.md` exists
- the `.xlsx` active sheet is the mailsending import sheet
- the user is told the template is ready for automated sending

If the optional CLI or a required input is unavailable, report the blocker instead of treating the task as complete.
