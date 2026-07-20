---
name: content-video-pipeline
description: "End-to-end pipeline for producing short-form video content for Instagram, TikTok, and YouTube — screen recording, terminal staging, editing templates, and posting workflow."
version: 1.0.0
platforms: [linux]
category: productivity
tags: [content-creation, video, social-media, recording, instagram, tiktok]
metadata:
  hermes:
    triggers:
      - "gravar vídeo"
      - "ambiente de gravação"
      - "conteúdo para Instagram"
      - "produzir conteúdo"
      - "filmagem"
      - "gravação de tela"
---

# Content Video Pipeline

Build, record, and publish short-form video content (Instagram Reels, TikTok, YouTube Shorts) showcasing an AI agent in action. This skill covers the full pipeline: environment setup, recording, editing templates, and posting.

## When to Use

- User wants to produce daily short-form content showing AI agent capabilities
- Setting up a screen-recording environment for social media
- Building a content calendar with video ideas
- Creating reusable editing templates for fast turnaround

## Pipeline Overview

```
Fase 1: IDEIA → Roteiro (1 frase gancho + ação + resultado + CTA)
Fase 2: AMBIENTE → Terminal + WhatsApp/Emulador posicionados no monitor
Fase 3: GRAVAÇÃO → OBS Studio captura região, execução real da tarefa
Fase 4: EDIÇÃO → Template CapCut com hook sonoro, transição, CTA
Fase 5: POSTAGEM → Manual no Instagram, programática no X/Twitter
```

## Phase 1 — Content Ideas & Scripts

### Daily Video Templates (30-90 seconds each)

1. **Voice Response** — "Mandei áudio pro meu robô e ele respondeu com VOZ em 3 segundos"
2. **Print Analysis** — "Pedi pra ele analisar este print — olha o que ele entendeu"
3. **PDF Summary** — "PDF de 40 páginas? Ele resumiu em 1 minuto"
4. **Chart Generation** — "Gráfico de ações gerado na hora"
5. **YouTube Transcription** — "Vídeo do YouTube transcrito e organizado"
6. **Photo Analysis** — "Foto de documento analisada em tempo real"
7. **Web Research** — "Pesquisa web com preços comparados automaticamente"
8. **Audio to Task** — "Áudio confuso organizado em tarefas"
9. **App Builder** — "Desafio: criar app web do zero usando só prompts"
10. **Speed Comparison** — "Eu vs robô: quem analisa dados mais rápido?"

### Script Structure (every video)
- **Hook (0-3s):** Surprising statement or question
- **Action (4-30s):** Screen recording showing the AI working
- **Result (31-45s):** Final output, impressive reveal
- **CTA (46-60s):** "Quer isso no seu WhatsApp? Link na bio"

## Phase 2 — Recording Environment

### Terminal Setup
The terminal is the "stage" where the agent's work appears. Configure for maximum visual impact:

- **Font:** Large monospace (16pt+)
- **Colors:** Green text on black background (#00FF00 on #000000)
- **Geometry:** Wide enough to show full outputs (120x40 recommended)
- **Title:** "FABRICIO — Agente Pessoal" for branding
- **Banner:** Print a header on startup for visual identity

```bash
# Configure font size in gnome-terminal
gsettings set org.gnome.Terminal.Legacy.Profile:/org/gnome/terminal/legacy/profiles:/:<profile-id>/ font 'Monospace 16'
gsettings set org.gnome.Terminal.Legacy.Profile:/org/gnome/terminal/legacy/profiles:/:<profile-id>/ foreground-color '#00FF00'
gsettings set org.gnome.Terminal.Legacy.Profile:/org/gnome/terminal/legacy/profiles:/:<profile-id>/ background-color '#000000'
```

### Writing DIRECTLY to the Visible Terminal (Critical for Recording)

The standard `terminal` tool writes to an internal backend terminal — NOT the visible window on the user's desktop. For recording, text must appear in the terminal window the user can film. Use `xdotool`:

```bash
# 1. Identify the terminal window by name
wmctrl -l | grep -i terminal
# Example output: 0x05000006  0 hostname fabiorjvr@hostname:~

# 2. Activate the terminal window and type directly into it
TERM_ID=0x05000006
xdotool windowactivate $TERM_ID
sleep 0.5
xdotool type --window $TERM_ID "echo 'Hello from Fabricio!'"
xdotool key --window $TERM_ID Return

# 3. For multi-line formatted output, pipe a command
xdotool type --window $TERM_ID "echo '╔══════════════════╗'; echo '║  TASK COMPLETE   ║'; echo '╚══════════════════╝'"
xdotool key --window $TERM_ID Return
```

**Pitfall:** The terminal window MUST be already open and visible on the recording monitor. `xdotool` cannot open new terminal windows from the agent's backend — the user must open it first (Ctrl+Alt+T on Linux Mint).

**Emoji rendering:** Default gnome-terminal fonts may not render emojis. Install a compatible font:
```bash
sudo apt-get install -y fonts-noto-color-emoji
# Then set terminal font to one that supports emoji
```

### Layout Options

**Layout A: Terminal + WhatsApp Web (side by side)**
```
+------------------+---------+
|                  |         |
|   TERMINAL       |WTSAPP   |
|   (60%)          |WEB (35%)|
|                  |         |
+------------------+---------+
```
Good for showing conversation context along with terminal work.

**Layout B: Terminal only (centered)**
```
+---------------------------+
|                           |
|       TERMINAL            |
|       (80%)               |
|                           |
+---------------------------+
```
Best for pure technical demonstrations (charts, transcripts, data).

### WhatsApp/Emulator Integration

For showing the WhatsApp conversation as part of the video:

1. **Emulator route (preferred for mockup aesthetics):**
   - Pixel 8 emulator via ADB
   - Install WhatsApp from Play Store
   - Use a secondary phone number (not the primary to avoid disconnecting)
   - Skin: remove borders/bars for clean look (device frame generator)

2. **WhatsApp Web route:**
   - Open in Chrome, maximize for legibility
   - Position alongside terminal
   - Good readability but less "phone-realistic"

3. **Scrcpy route (most authentic):**
   - Mirrors real phone screen via USB/ADB
   - Shows actual conversations with the agent
   - No emulator borders, pure phone screen
   ```bash
   scrcpy --window-title "WhatsApp" --no-audio --max-size 1024
   ```

### Auto-Scroll WhatsApp for Fluid Recording (CRITICAL)

When the agent sends long responses, the WhatsApp conversation needs to scroll automatically so the audience can see the message unfold — WITHOUT the user touching the mouse or keyboard. This makes the recording feel cinematic and professional.

**Technique: ADB swipe between messages**

```bash
# Basic scroll down (swipe from bottom to top)
adb -s emulator-5554 shell input swipe 720 1500 720 500 500

# Parameters: X_start Y_start X_end Y_end duration_ms
# Center X (720 for Pixel 8/1080px width)
# From Y=1500 (lower) to Y=500 (upper) = scroll down
# Duration 300-500ms for smooth, natural-looking scroll
```

**Recording workflow with auto-scroll:**

1. Agent sends first short message (fits on screen without scroll)
2. Agent triggers scroll via ADB: `adb shell input swipe 720 1500 720 500 400`
3. Screen shows more of conversation
4. Agent sends next message
5. Repeat scroll + message pattern

**Scroll direction reference:**
```bash
# Scroll DOWN (show newer messages at bottom)
adb shell input swipe 720 1500 720 500 300

# Scroll UP (show older messages at top)
adb shell input swipe 720 500 720 1500 500

# Fast flick (quick scroll)
adb shell input swipe 720 1500 720 500 200

# Slow reveal (dramatic effect for video)
adb shell input swipe 720 1500 720 500 800
```

**Critical rule for video:** Send messages SHORT enough to fit on one screen. Then scroll between messages. This creates a natural "reading rhythm" for the audience — no awkward manual scrolling needed.

## Phase 3 — Recording with OBS Studio

### Recommended Settings for Vertical Video (9:16)

```
Canvas (Base): 1080x1920
Output (Scaled): 1080x1920
FPS: 30
Format: MP4
Encoder: x264 (software) — most compatible
Bitrate: 8000-12000 Kbps
```

### Scene Setup
- **Source 1:** Window Capture → Terminal window
- **Source 2:** Window Capture → WhatsApp/Emulator window
- **Source 3 (optional):** Image → Branding overlay (logo, watermark)
- Arrange sources vertically for 9:16 aspect ratio

### Recording Workflow
1. Open OBS, select "Reels" or "Vertical" profile
2. Position terminal and WhatsApp windows on target monitor
3. Verify scene captures both windows
4. Start recording
5. Execute the content task (user triggers via WhatsApp, results appear in terminal)
6. Stop recording
7. File saved to OBS output directory

## Phase 4 — Editing Templates

### CapCut Mobile Template (Fábio's workflow)

**Fast editing structure:**
1. **Trim:** Cut dead air, waiting time, typing pauses
2. **Hook overlay (first 3s):** Bold text + sound effect (whoosh/pop)
3. **Captions:** Auto-generated, centered, bold font, green accent color
4. **Transitions:** Simple cut, dissolve for before/after reveals
5. **CTA end card:** "Link na bio" with WhatsApp icon
6. **Background music:** Lo-fi or tech beat, low volume (-20dB ducking)

**Sound effects pack:**
- Opening hook: whoosh, pop, or notification ding
- Reveal moment: success chime, bell
- CTA: subtle click or tap sound

### Thumbnail Template
- Solid dark background (#0A0A0A)
- Large green text (#00FF00): hook phrase
- Small subtitle: "Robô WhatsApp" or capability name
- Brand logo/avatar in corner
- High contrast for mobile visibility

## Phase 5 — Organization & Posting

### Directory Structure

```
~/Fabricio/conteudo/
├── ideias/           # Daily video scripts (markdown)
│   └── ideia-001.md
├── gravacoes/        # Raw OBS recordings
│   └── 2026-07-10-grafico-acoes.mp4
├── edits/            # Final edited videos
│   └── 2026-07-10-grafico-acoes-final.mp4
├── thumbnails/       # Thumbnail images
│   └── 2026-07-10-thumb.png
├── legendas/         # Caption text for each platform
│   └── 2026-07-10-legenda.txt
└── calendario.md     # Content calendar with posting schedule
```

### Posting Channels

| Platform | Format | Method | Frequency |
|---|---|---|---|
| Instagram Reels | 9:16, ≤90s | Manual upload | 1/dia |
| TikTok | 9:16, ≤3min | Manual upload | 1/dia |
| YouTube Shorts | 9:16, ≤60s | Manual upload | 1/dia |
| X/Twitter | 16:9 or 9:16 | xurl CLI (programmatic) | 1/dia |

### X/Twitter Posting via xurl

```bash
# Post video + caption
xurl media upload video.mp4
xurl post "Legenda aqui..." --media-id MEDIA_ID
```

Requires one-time credential setup via `xurl auth oauth2 --app my-app` (user must do manually).

## Chrome Flags for Visual Quality (Emulator)

When using Chrome on Android emulator for recordings, enable these flags for sharper text and smoother rendering:

```
chrome://flags/#enable-gpu-rasterization     → Enabled
chrome://flags/#enable-zero-copy             → Enabled
chrome://flags/#enable-vulkan                → Enabled (if available)
chrome://flags/#ignore-gpu-blocklist         → Enabled
chrome://flags/#enable-skia-renderer         → Enabled
chrome://flags/#lcd-text-aa                  → Enabled
chrome://flags/#enable-threaded-compositing  → Enabled
chrome://flags/#enable-accelerated-2d-canvas → Enabled
chrome://flags/#enable-smooth-scrolling      → Enabled
chrome://flags/#enable-webgl                 → Enabled
chrome://flags/#enable-webgl2                → Enabled
chrome://flags/#enable-unsafe-webgpu         → Enabled
```

After changing flags, click "Relaunch" at the bottom of the page.

## Time Budget

| Phase | Target Time | Notes |
|---|---|---|
| Idea + Script | 2 min | Reuse templates, vary the capability shown |
| Environment setup | 1 min | Windows already positioned, terminal already styled |
| Recording | 3-5 min | Execute task + 1-2 takes if needed |
| Editing (CapCut) | 5-10 min | Template-based, trim + captions + hook |
| Thumbnail | 2 min | Template + text swap |
| Posting | 2 min | Manual upload, paste caption |
| **Total** | **~20 min/vídeo** | Sustainable for daily production |

## Pitfalls

- **WhatsApp disconnection:** Connecting the same number on emulator will disconnect the primary phone. Use a secondary number or WhatsApp Web instead.
- **Multi-monitor screenshot:** `scrot` captures all monitors by default. Use `DISPLAY=:0 import -window root -crop WxH+X+Y` for single monitor capture. Example: `DISPLAY=:0 import -window root -crop 1440x900+0+0 /tmp/print_vga.png`
- **ADB text input failure:** WhatsApp and Chrome flags fields reject `input text`. Use `input keyevent` keycodes or tap the virtual keyboard. Some protected fields (like WhatsApp phone number) reject ALL ADB input methods.
- **Emulator IME not showing:** Set `show_ime_with_hard_keyboard=1` to force virtual keyboard even with physical keyboard detected.
- **OBS recording lag:** Use x264 software encoder for stability. Reduce canvas to 720x1280 if GPU struggles.
- **Terminal output invisible:** The agent's `terminal` tool writes to an internal backend terminal, NOT the user's visible desktop window. Use `xdotool type --window <ID>` to write directly to the visible terminal that's being filmed.
- **Emulator performance:** The Pixel 8 emulator can consume 200-320% CPU and 4-5 GB RAM, causing system slowdown and laggy recording. See `references/system-performance-diagnostic.md` for quick diagnostics. Close the emulator when not actively recording.
- **Conversation scroll lag:** Long agent messages cause WhatsApp conversation to stall mid-screen, requiring manual scrolling that ruins the recording. Solution: send SHORT messages (fit on one screen) + programmatic auto-scroll between them via ADB swipe.