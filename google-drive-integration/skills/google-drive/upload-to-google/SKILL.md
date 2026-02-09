---
name: upload-to-google-drive
description: Upload local files to Google Drive with automatic authentication
allowed-tools: Bash, Read, Write, Glob
---

# Upload to Google Drive Skill

This skill handles uploading local files to Google Drive with OAuth2 authentication.

## Workflow

### Step 1: Check Authentication Status
First, check if the user is authenticated with Google Drive:

```bash
python3 ~/.claude/plugins/cache/local-plugins/google-drive-integration/1.0.0/skills/google-drive/upload-to-google/scripts/check_auth.py
```

Handle the output:
- **AUTHENTICATED**: Proceed to Step 2
- **TOKEN_EXPIRED_BUT_REFRESHABLE**: Proceed to Step 2 (will auto-refresh)
- **NOT_AUTHENTICATED**: Guide user to run init_google_auth.py first
- **NOT_CONFIGURED**: Guide user to set up credentials.json from Google Cloud Console

If not authenticated, inform the user:
> "您需要先完成Google Drive认证。请运行以下命令：\n```bash\npython3 ~/.claude/plugins/cache/local-plugins/google-drive-integration/1.0.0/skills/google-drive/upload-to-google/scripts/init_google_auth.py\n```\n这将引导您完成OAuth2授权流程。"

### Step 2: Verify Files Exist
Use `ls` or `Glob` to confirm the files the user wants to upload exist:

```bash
ls -lh <file_path>
```

If files don't exist, inform the user which files are missing.

### Step 3: Execute Upload
Run the upload script with appropriate parameters:

```bash
python3 ~/.claude/plugins/cache/local-plugins/google-drive-integration/1.0.0/skills/google-drive/upload-to-google/scripts/upload_to_drive.py \
  --file "<file_path>" \
  [--folder "<folder_name>"] \
  [--name "<custom_name>"] \
  [--share <private|anyone_with_link|public>]
```

**Parameters:**
- `--file`: File path to upload (can be specified multiple times for batch upload)
- `--folder`: Target folder in Google Drive (supports nested paths like "Reports/2026/Q1")
- `--name`: Custom name for the uploaded file (only for single file uploads)
- `--share`: Sharing permission (default: private)
  - `private`: Only accessible by uploader
  - `anyone_with_link`: Anyone with link can view
  - `public`: Public on the web

**Example commands:**

Single file upload:
```bash
python3 ~/.claude/plugins/cache/local-plugins/google-drive-integration/1.0.0/skills/google-drive/upload-to-google/scripts/upload_to_drive.py \
  --file "/path/to/report.pdf"
```

Upload to specific folder with sharing:
```bash
python3 ~/.claude/plugins/cache/local-plugins/google-drive-integration/1.0.0/skills/google-drive/upload-to-google/scripts/upload_to_drive.py \
  --file "/path/to/presentation.pptx" \
  --folder "Presentations/2026" \
  --share anyone_with_link
```

Batch upload:
```bash
python3 ~/.claude/plugins/cache/local-plugins/google-drive-integration/1.0.0/skills/google-drive/upload-to-google/scripts/upload_to_drive.py \
  --file "file1.pdf" \
  --file "file2.pdf" \
  --file "file3.pdf" \
  --folder "Reports"
```

### Step 4: Parse and Present Results
The script outputs JSON. Parse it and present results to the user in a friendly format.

**Success response format:**
```json
{
  "success": true,
  "files": [
    {
      "id": "1abc...",
      "name": "report.pdf",
      "size": "1.2 MB",
      "webViewLink": "https://drive.google.com/file/d/..."
    }
  ],
  "folder": "Reports"
}
```

Present the results like:
> ✅ 成功上传到Google Drive！
>
> | 文件名 | 大小 | 链接 |
> |--------|------|------|
> | report.pdf | 1.2 MB | [查看](https://drive.google.com/...) |
>
> 文件夹: Reports

**Error response format:**
```json
{
  "success": false,
  "error": "Error message"
}
```

Present errors clearly and suggest solutions when possible.

## Usage Examples

### Example 1: Simple upload
User: "上传report.pdf到Google Drive"

Actions:
1. Check auth → AUTHENTICATED ✓
2. Verify file exists: `ls report.pdf`
3. Upload: `upload_to_drive.py --file "report.pdf"`
4. Present result with link

### Example 2: Upload generated file
User: "生成一个PPT并上传到Google Drive"

Actions:
1. Generate PPT → /tmp/output.pptx
2. Check auth → AUTHENTICATED ✓
3. Upload: `upload_to_drive.py --file "/tmp/output.pptx" --folder "Presentations" --share anyone_with_link`
4. Present result with link
5. Clean up temp file if needed

### Example 3: Batch upload
User: "把这3个PDF上传到Drive的Reports文件夹"

Actions:
1. Identify 3 PDF files
2. Check auth → AUTHENTICATED ✓
3. Upload: `upload_to_drive.py --file "file1.pdf" --file "file2.pdf" --file "file3.pdf" --folder "Reports"`
4. Present table with all results

## Error Handling

- **Authentication errors**: Guide user to run init_google_auth.py
- **File not found**: List which files are missing
- **Network errors**: Suggest checking internet connection
- **Permission errors**: Check file read permissions
- **API errors**: Display error message from Google Drive API

## Notes

- The script automatically refreshes expired tokens
- Folder paths are created if they don't exist
- Batch uploads are processed sequentially
- All uploaded files are associated with the OAuth2 app for security
