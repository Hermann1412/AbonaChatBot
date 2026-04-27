Set-Location "c:\Users\User\Desktop\Rebirh\projects\Python\AI_chat_bot"

# Remote
$url = "https://github.com/Hermann1412/AbonaChatBot.git"
$remotes = git remote
if ($remotes -contains "origin") {
    git remote set-url origin $url
} else {
    git remote add origin $url
}

# Stage + commit
git add .
git commit -m "Initial commit: Abona AI Bot v2.0

- FastAPI microservice: intent detection, product/order search
- Dual backend: SQLite dev + MySQL production (read-only)
- Category browsing, Thai language, conversation session memory
- Admin handoff after 2 consecutive unknown intents
- Browser chat UI with product cards (index.html)
- Professional technical report (docs/report.html)
- Full pytest suite (tests/)

Co-Authored-By: Claude Sonnet 4.6 <noreply@anthropic.com>"

# Push
git push -u origin main
