# Screen Recording Production — WhatsApp + Terminal Workflow

## Critical Pitfall: `terminal` Tool Output Isolation

The Hermes `terminal` tool executes commands in an **internal Hermes-managed shell** —
NOT in any terminal window the user has open on their desktop. Output is invisible
to screen recording tools like OBS.

**When the user opens a gnome-terminal on their desktop and you run `terminal(...)`,
the output does NOT appear in that window.** The user sees nothing change.

### Solution: Write-to-File + Display Pattern

```bash
# Step 1: Write the message to a file
write_file("/tmp/display_output.txt", "Your message here...")

# Step 2: Open it in the user's visible terminal using `cat` piped through gnome-terminal
# (requires the user to have the terminal window already open)
# OR: Open a new gnome-terminal that displays the file via a command
gnome-terminal --geometry=120x40 -- bash -c "cat /tmp/display_output.txt; sleep 999"
```

### Alternative: xdotool type into existing window

```bash
# Get the visible terminal's window ID
WINDOW_ID=$(xdotool search --name "Terminal" | head -1)
# Focus it and type
xdotool windowactivate $WINDOW_ID
xdotool type "Your text here..."
xdotool key Return
```

## WhatsApp Screen Recording Production

### The "Fluid Conversation" Problem

When recording WhatsApp for Instagram/TikTok, long messages are unusable:
- Only the top of the message is visible
- Manual scrolling looks amateur and breaks immersion
- Scrolling is laggy on emulators under load

### Production Pattern

1. **Short, split messages** — break each response into 2-4 short messages, each
   fitting in the visible chat area without scrolling.

2. **Auto-scroll via ADB** — after sending each message to WhatsApp, scroll the
   emulator/device automatically:
   ```bash
   adb -s emulator-5554 shell input swipe 720 1800 720 800 500
   ```

3. **Terminal-first, WhatsApp-second** — for tasks with visual output (graphs,
   data analysis), show the result FIRST in a visible terminal or image viewer,
   then send a short summary to WhatsApp. This creates cinematic tension: "What
   just happened?" → "Here's the result!"

### Message Formatting for Readability

Fábio prefers messages optimized for video readability:

- **Short paragraphs** (2-3 lines max)
- **Emojis** as visual anchors (🔹 📊 🎯 ⚡ 👀 🔥)
- **Visual separators**: `───` to divide sections
- **Point highlights**: `>>` prefix for key takeaways
- **No dense walls of text**

Example format:
```
Fala, Fábio! 🔍

───
🎯 DIAGNÓSTICO:
───

>> Emulador comendo 320% CPU 😱
>> RAM quase no limite
>> 15 processos zumbis

Quer que eu otimize? 👀
```

### Production Stack

| Component | Tool | Role |
|-----------|------|------|
| Screen recording | OBS Studio | Captures Monitor VGA region |
| Terminal display | gnome-terminal | Visible command output stage |
| WhatsApp display | Emulator (Pixel 8) via scrcpy or ADB | Conversation showcase |
| Auto-scroll | ADB swipe commands | Keeps conversation flowing |
| Screenshots | scrot + imagemagick (crop single monitor) | Evidence verification |
| Window layout | xdotool / wmctrl | Position windows for framing |

### Monitor Setup (Fábio's PC)

- **Monitor 1 (VGA-1)**: 1440x900 — primary workspace, filming stage
- **Monitor 2 (HDMI-1)**: 1366x768+1440+0 — secondary, not filmed
- **Emulator**: Pixel 8 (1440x3088 @560dpi) via `emulator-5554`

For single-monitor screenshots:
```bash
DISPLAY=:0 import -window root -crop 1440x900+0+0 /tmp/vga_only.png
# or
DISPLAY=:0 scrot /tmp/full.png && convert /tmp/full.png -crop 1440x900+0+0 /tmp/vga_only.png
```

## Emulator Visual Quality

### Chrome Flags for Readability

When WhatsApp or Chrome text appears blurry on recording, enable these
chrome://flags on the emulator's Chrome browser:

| Flag | Setting |
|------|---------|
| `#enable-gpu-rasterization` | Enabled |
| `#lcd-text-aa` | Enabled |
| `#enable-zero-copy` | Enabled |
| `#ignore-gpu-blocklist` | Enabled |
| `#enable-smooth-scrolling` | Enabled |

Note: The emulator's Chrome build may not have all flags. Search manually at
chrome://flags.

### WhatsApp Display Alternative

WhatsApp on emulators has restrictions (IME blocking, ROM warnings). For
production filming, **WhatsApp Web** in a dedicated Chrome window may be cleaner
than the emulator, with better font rendering and no gray background chrome.

## Fábio's Formatting Preferences

Captured from session feedback ("gosteiii, tirou onda, pode sim"):

- Greeting: "Fala, Fábio!" (not "Olá" or formal forms)
- Section headers: bold with emoji (─── 🎯 TÍTULO: ───)
- Key points: `>>` prefix
- Max paragraph: 2-3 sentences
- Emojis: 🔹 📊 🎯 ⚡ 👀 🔥 ✅ ❌ 💡 🔍
- Never: dense walls of text, markdown-heavy, overly technical without breaks