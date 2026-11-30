---
name: resume-autofill
description: >-
  Use this skill whenever the user gives a job application or resume URL and asks
  to fill out, update, complete, or edit their online resume/application form
  (填简历、改简历、网申填写) using the Kimi Browser Extension (kimi-webbridge)
  based on their personal profile summary (profile.txt or 个人信息汇总.txt).
---

# Resume Autofill via Kimi Browser Extension (`kimi-webbridge`)

Fill and update online job-application / resume forms in the user's real Chrome browser (preserving existing login sessions) through the local **Kimi Browser Extension** (`kimi-webbridge`) daemon, using the user's local master profile as the single source of truth.

## 1. Profile & Attachment Sources

Always read the user's local master profile before touching the page (see `examples/profile.example.txt` for the recommended schema):

1. **Primary profile** (check in order):
   - Workspace-relative: `profile.txt` or `个人信息\个人信息汇总.txt`
   - Ask the user for the path if neither exists.
2. **Supplemental sources** (read on demand if the portal asks for detailed research/project write-ups).
3. **Attachments** (verify existence & size limits before uploading):
   - Resume PDF, transcripts, honor certificates, and ID photo (note: many portals reject photos > 2 MB — compress a copy if needed).

## 2. Ensure Kimi WebBridge Is Running & Connected

The local binary is `%USERPROFILE%\.kimi-webbridge\bin\kimi-webbridge.exe` (Windows) and listens on `http://127.0.0.1:10086` by default.

1. Check status:
   ```powershell
   & "$env:USERPROFILE\.kimi-webbridge\bin\kimi-webbridge.exe" status
   ```
2. **If `running: false`**:
   - If status reports a stale PID file (`PID file exists but HTTP probe failed`), verify with `tasklist /fi "PID eq <pid>"`. If no such process exists, remove `%USERPROFILE%\.kimi-webbridge\daemon.pid` and `daemon.addr`.
   - **Windows / Antigravity important rule**: Do NOT rely on one-shot `kimi-webbridge.exe start` alone — the shell job object can kill the spawned background daemon when the command exits. Instead, launch the daemon with `run_command` using **`IsDaemon: true`**:
     ```powershell
     & "$env:USERPROFILE\.kimi-webbridge\bin\kimi-webbridge.exe" start --foreground
     ```
   - Wait 2–3 seconds, then confirm `running: true` via `status` or a `list_browser_tabs` call.
3. **If `extension_connected: false`** (or a command returns `extension_not_connected`):
   - Tell the user to check Chrome's Kimi Browser Extension connection and retry once connected.
   - Never run `stop` / `restart` / `upgrade` / `uninstall` automatically on a healthy running daemon.

## 3. Send Commands Safely on Windows (UTF-8 Clean)

**Never** pass non-ASCII text inline via PowerShell `curl` arguments or pipes — Windows shells corrupt non-ASCII bytes to `?`.

Use the bundled Python helper [webbridge.py](./scripts/webbridge.py) (which POSTs UTF-8 JSON directly to `http://127.0.0.1:10086/command`):

```powershell
# List all open Chrome tabs
python "<skill_dir>\scripts\webbridge.py" list_browser_tabs

# Attach to an existing tab (preserves login & avoids duplicate tabs)
python "<skill_dir>\scripts\webbridge.py" attach_tab '{"tabId": 123456}' resume-autofill

# Or open a new tab in a named session group
python "<skill_dir>\scripts\webbridge.py" navigate '{"url":"https://...","newTab":true,"group_title":"简历填写"}' resume-autofill
```

For multi-step form filling on a page, write a short Python script importing `cmd`, `eval_js`, `select_ant_option`, and `click_visible` from `scripts/webbridge.py` (using a consistent `session` name across the whole task, e.g. `resume-<site>`).

## 4. Standard Resume-Filling Workflow

1. **Locate or open the target page**:
   - Call `list_browser_tabs` first. If the target URL (or same job/resume page) is already open, call `attach_tab(tabId)` so the tab is borrowed and never overwritten or closed on cleanup.
   - Otherwise call `navigate(url, newTab=True, group_title="简历填写")`.
   - If the page redirects to a login wall, call `mark_tab(keep="handoff")` and ask the user to log in first.

2. **Full audit before editing**:
   - Capture an ARIA snapshot (`snapshot` with `format:"aria", max_chars:60000`) and run a DOM inspection via `evaluate` to find:
     - All sections and their completion state (e.g., sidebar checkmarks, `.no-finish`, `.error-field-notice`, `.item-integrity-notice`, red asterisks, missing-field tips).
     - Existing filled values vs the user's profile (catch outdated GPA, graduation year, contact info, internships, projects, honors, family info).
   - Never blindly overwrite already-accurate rich entries when only specific fields are missing or outdated.

3. **Fill section by section & save each section**:
   - **Standard `<input>` / `<textarea>` / `[contenteditable]` (ProseMirror/Tiptap/Lexical)**: use `fill(selector, value)`.
   - **Ant Design / ElementUI / Vue / React custom controls** (common on 国聘 iguopin, 北森, Moka, 智联, 央国企 portals):
     - Scroll the element into center view (`scrollIntoView({block:'center'})`) first.
     - Use **`mouse_click`** (real pointer event) rather than synthetic `el.click()` on `.ant-select-selector`, `.ant-picker`, `.ant-radio-wrapper`, `.ant-radio-button-wrapper`, cascaders, and `.submit-btn` / `保 存` buttons.
     - Exception: hover-only action buttons (like `.item-section-tpl .manager` `编辑` buttons that are hidden until mouse hover) will fail `mouse_click` with `not_visible`; trigger those with synthetic `el.click()` inside `evaluate`.
     - After clicking a dropdown, query the visible dropdown overlay (`.ant-select-dropdown:not(.ant-select-dropdown-hidden) .ant-select-item-option`) and click the matching option.
     - **Moka / Sugar Design (`sd-*`) specifics**:
       - Scoped dropdowns: query `[class*="sd-Menu-container"]` inside `el.closest('[class*="sd-Dropdown-container"]')` (do not query globally, as previous menus may remain in DOM).
       - **Autocomplete inputs** (`学校名称`, `专业名称`, etc.): `fill` alone does not commit the selection—`mouse_click` the input, `fill` the text, wait for the suggestion list inside `sd-Dropdown-container`, and click the matching option (or `添加专业全称`).
       - **Real blur commit**: Many Moka text inputs/textareas (`校内担任职务`, `个人特长`, `补充信息`, etc.) only validate and commit on real blur; after `mouse_click(input)` + `fill`, `mouse_click` a safe blank area/header to trigger blur and confirm no red `!` / `必填项未填写` badge remains.
   - **Field mapping rules**:
     - Strictly follow facts from the user's profile. Never fabricate degrees, scores, companies, or awards.
     - Common defaults when a required field isn't explicitly listed in the profile:
       - `既往病史` / `个人受惩处情况` / `其他需要说明的情况` / `任职回避情况` / `系统内近亲属`: `无`
       - `是否有违法、违纪或其他不良行为`: `否`
       - `是否服从调剂`: `是` (note in final report if set)
       - `期望税前年收入` / `期望薪资`: `面议` (if text is accepted; note in final report so the user can change to a specific number if preferred)
       - `毕业年份`: use the highest ongoing degree's graduation year from the profile.
     - **Conditional honor rule (no-PDF awards)**: For honor entries marked as lacking a PDF certificate in the profile:
       - If the portal's honors/awards section **requires uploading a proof PDF/image**, **skip** that item.
       - If the portal does **not** require uploading proof files, **include** it.
     - For any truly ambiguous required preference (e.g., MBTI, expected numeric salary, specific branch choice), ask the user instead of guessing.

4. **File uploads (`upload`)**:
   - Check if the portal has an in-site library (e.g., `选择我的证书`) or `<input type="file">`.
   - Call `upload(selector, files=[abs_path])` one file at a time when `multiple` is false.
   - **If Kimi extension returns `"Allow access to file URLs"` permission error**:
     - Do **not** attempt any workaround or bypass.
     - Tell the user to open `chrome://extensions` → find **Kimi** → **详细信息 (Details)** → enable **「允许访问文件网址 / Allow access to file URLs」**, then confirm so you can finish uploading automatically (or let them upload manually using the exact file paths you list).

5. **Human-only gates & submission safety**:
   - Never bypass CAPTCHAs, SMS codes, or mobile handwritten signatures (e.g., `去手机签名`). Pre-fill all other fields in that section and leave the form ready for the user.
   - **Do NOT click the final submit/apply button (`申请职位` / `提交投递` / `预览并提交`)** unless the user explicitly asked to submit. Always save individual resume sections, call `mark_tab(keep="handoff")` (or `keep="deliverable"` if 100% done), and keep the tab open for final user review.

## 5. Verification & Final Report

Before replying to the user:

1. Re-inspect the DOM / sidebar checklist to verify which sections are saved & marked complete (`finished`) and which remain pending.
2. Give a concise, structured report covering:
   - **Completed & saved updates** (exact sections and field changes made).
   - **Pre-filled / pending human actions** (e.g., authorization checkbox, mobile signature, Chrome file-access toggle for PDF uploads, or any field using a default like `面议`).
   - **Exact local file paths** for any files waiting to be uploaded.
   - Reminder to review and click final submission when ready.
