# 🎮 Fortnite Reminder – Slackbot

En liten Slackbot som skickar en påminnelse i DM **kl. 13:00 varje vardag** om att det blir Fortnite på kvällen.

Ingen server behövs: boten körs gratis med **GitHub Actions** och skriptet använder bara Pythons standardbibliotek.
Byt text i `messages.txt` så kan den påminna om vad som helst.

## Så funkar det

1. GitHub Actions startar `reminder.py` måndag–fredag.
2. Skriptet slumpar ett meddelande från `messages.txt`.
3. Boten öppnar en DM med mottagaren och skickar meddelandet.

GitHub Actions räknar tid i UTC, så workflowen körs både 11:00 och 12:00 UTC. Skriptet skickar bara på den körning som blir 13 lokal tid,
så sommartid och vintertid hanteras automatiskt.

## Kom igång

### 1. Skapa Slack-appen

1. Gå till <https://api.slack.com/apps> → **Create New App** → **From a manifest**.
2. Välj workspace och klistra in innehållet i [`slack-app-manifest.yml`](slack-app-manifest.yml).
3. Klicka **Install to Workspace**.
4. Kopiera **Bot User OAuth Token** (börjar med `xoxb-`) under **OAuth & Permissions**.

Boten behöver bara behörigheterna `chat:write` och `im:write`.

### 2. Hitta mottagarens användar-ID

Öppna kollegans profil i Slack → **⋮** → **Copy member ID** (ser ut som `U0123ABCD`).
Vill du skicka till flera personer, separera ID:na med kommatecken.

### 3. Lägg in hemligheterna i GitHub

Forka eller klona repot, gå sedan till **Settings → Secrets and variables → Actions** och lägg till:

| Typ | Namn | Värde |
|---|---|---|
| Secret | `SLACK_BOT_TOKEN` | `xoxb-...` |
| Secret | `SLACK_USER_ID` | `U0123ABCD` |
| Variable (valfri) | `REMINDER_TZ` | t.ex. `Europe/Stockholm` (standard) |
| Variable (valfri) | `REMINDER_HOUR` | t.ex. `13` (standard) |

> Lägg **aldrig** in token direkt i koden. Den ska bara finnas som secret.

### 4. Testa

Gå till fliken **Actions** → **Daily DM reminder** → **Run workflow**. Med "Send now" ikryssat skickas en påminnelse direkt.

## Köra lokalt

```bash
DRY_RUN=true FORCE_SEND=true python3 reminder.py
```

```bash
SLACK_BOT_TOKEN=xoxb-... SLACK_USER_ID=U0123ABCD FORCE_SEND=true python3 reminder.py
```

Kräver Python 3.9 eller senare.

## Bra att veta

- **Fördröjning:** schemalagda GitHub Actions kan starta några minuter sent när GitHub har hög belastning. Påminnelsen kommer alltså runt 13:00, inte exakt på sekunden.
- **Inaktiva repon:** GitHub pausar schemalagda workflows i publika repon efter 60 dagar utan commits. Du får ett mejl innan, och du kan slå på dem igen under Actions-fliken.
- **Helgdagar:** boten skickar alla vardagar, även röda dagar.

## Anpassa

- **Meddelanden:** redigera `messages.txt` (en rad per meddelande).
- **Tid:** ändra variabeln `REMINDER_HOUR`. Ligger den nya tiden långt från 13 behöver du också justera cron-raden i `.github/workflows/reminder.yml` så att den täcker rätt timme i UTC.
- **Dagar:** ändra `1-5` i cron-raden (0 = söndag, 6 = lördag).

## Licens

MIT – se [LICENSE](LICENSE).
