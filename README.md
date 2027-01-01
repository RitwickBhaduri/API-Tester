# API Tester

Test any API from your browser, with no code needed. API Tester runs on your own computer, and your requests go straight from there to the API, not through a third-party service.

## Start it

1. Click **Code > Download ZIP** on this page, then unzip it.
2. Start the tool:
   - **Mac:** double-click `Start on Mac.command`
   - **Windows:** double-click `Start on Windows.bat`
3. API Tester opens in your browser. When you're done, click **Quit** or close the tab.

You need Python 3, and nothing else. If it's missing, the launcher tells you how to get it.

**Linux, or if you prefer a terminal:** run `python3 api-tester.py`.

> **Windows:** the launcher hasn't been tested on a Windows computer yet. If something goes wrong, please open an issue.

### If your computer shows a security warning

The launchers aren't signed, so you may see a warning the first time. Only continue if you trust where you got the files.

- **Mac:** click **Done**, open **System Settings > Privacy & Security**, scroll down and click **Open Anyway**.
- **Windows:** click **More info > Run anyway**.

## What it does

- **Autofill from cURL:** paste a cURL command and the whole form fills in. In Chrome on Windows, choose "Copy as cURL (bash)".
- **Send any request:** set the method, parameters, headers, sign-in details and body.
- **Read the reply:** see the status, time, size, headers and formatted JSON.
- **Copy as cURL:** share a request with its secrets replaced by placeholders, or copy it with secrets included.
- **Recent requests:** reload any of your last 15 requests while the tab is open.

## Privacy and security

- Only your own computer can reach the tool, and only the page it opens can send requests through it.
- Secure (HTTPS) connections are checked. For internal servers with self-signed certificates, run `python3 api-tester.py --insecure`. This turns the check off, so use it only on networks you trust.
- If an API redirects to a different server, your keys and cookies aren't passed on.
- Requests and keys aren't saved to disk.

**Hiding secrets has limits.** Keys and passwords are masked in the form, but the Body box and API replies are shown in full. Secrets are recognised mostly by their names, so check a copied command before you share it.

## Not supported yet

- File uploads (`curl -F`)
- Reading the body from a file (`curl -d @file`)
