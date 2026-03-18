# Email Attachment Handling

When processing emails that have attachments, follow this protocol.

## Detection

When reading an email via IMAP or Office365 MCP, check for attachment indicators in the response.

## Text Extraction (Fast Path)

For IMAP emails, use `imap_get_email` with `includeAttachmentText: true` (default).
This extracts text content from PDFs, Word docs, etc. - up to 100K characters.
If the text content is sufficient for analysis, no download is needed.

## Binary Download (When Needed)

When you need to actually view/analyze a file (images, spreadsheets, complex PDFs with tables/charts), download it using the fetch script:

```bash
# For IMAP accounts
python3 scripts/fetch-attachment.py --account "[AccountName]" --uid [UID]
```

### Options:
- `--list` - list attachments without downloading
- `--output [dir]` - save to custom directory (default: `INBOX/`)
- `--folder [folder]` - IMAP folder (default: `INBOX`)

## After Download

Files land in `INBOX/`. Then:
1. Use the **Read** tool to analyze them (supports PDF, images, text files)
2. Extract relevant information into the brain (person files, project files, etc.)
3. Delete the file from INBOX/ after processing, or leave for `/process-inbox`

## When to Download

Download attachments when:
- The user explicitly asks to check/review an attachment
- The email references an attached document that's important for context (contracts, proposals, invoices)
- Text extraction via IMAP `includeAttachmentText` isn't enough (e.g. spreadsheet with formatting, image, scanned PDF)

Do NOT auto-download every attachment - only when the content is needed for the current task.
