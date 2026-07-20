# ADB Emulator Control Patterns

Reliable techniques for controlling Android emulators via ADB when `input text` fails or UI is blocked by app protections.

## Core Commands

| Command | Purpose |
|---|---|
| `adb devices` | List connected emulators/devices |
| `adb -s emulator-5554 shell input tap X Y` | Click at pixel coordinates |
| `adb -s emulator-5554 shell input text "string"` | Type text (fails on protected fields) |
| `adb -s emulator-5554 shell input keyevent N` | Simulate physical key press |
| `adb -s emulator-5554 shell input swipe X1 Y1 X2 Y2 DURATION` | Scroll/swipe (duration in ms) |
| `adb -s emulator-5554 shell am start -n pkg/activity` | Launch app |
| `adb -s emulator-5554 shell am force-stop pkg` | Force stop app |
| `adb -s emulator-5554 shell pm list packages \| grep <term>` | Check if app installed |
| `adb -s emulator-5554 exec-out screencap -p > file.png` | Screenshot |

## Keycodes (Android)

```
KEYCODE_0 = 7     KEYCODE_5 = 12
KEYCODE_1 = 8     KEYCODE_6 = 13
KEYCODE_2 = 9     KEYCODE_7 = 14
KEYCODE_3 = 10    KEYCODE_8 = 15
KEYCODE_4 = 11    KEYCODE_9 = 16
KEYCODE_ENTER = 66
KEYCODE_DEL = 67
KEYCODE_TAB = 61
KEYCODE_SPACE = 62
```

## Programmatic Scroll for WhatsApp Recording

When recording video content, the WhatsApp conversation needs to scroll automatically between messages so the audience sees text unfold without the user touching the screen. This is essential for fluid, professional-looking recordings.

### Scroll Down (show newer messages at bottom)

```bash
adb -s emulator-5554 shell input swipe 720 1500 720 500 400
# Parameters: X_start Y_start X_end Y_end duration_ms
# Center X = screen_width/2 (720 for Pixel 8 at 1440px)
# Swipe from lower Y to upper Y = scroll down
# Duration 300-500ms = natural speed
```

### Scroll Up (go back to older messages)

```bash
adb -s emulator-5554 shell input swipe 720 500 720 1500 500
# Reverse: from upper Y to lower Y = scroll up
```

### Speed Variants for Video Effect

```bash
# Fast flick (quick navigation)
adb -s emulator-5554 shell input swipe 720 1500 720 500 200

# Slow dramatic reveal (cinematic effect)
adb -s emulator-5554 shell input swipe 720 1500 720 500 800

# Very slow (step-by-step reveal for suspense)
adb -s emulator-5554 shell input swipe 720 1500 720 500 1000
```

### Recording Workflow Pattern

```
1. Agent sends short message → fits on screen
2. Trigger scroll down: adb swipe 720 1500 720 500 400
3. New message area revealed
4. Agent sends next short message
5. Repeat
```

### Golden Rule for Video

Send messages SHORT enough to fit on one emulator screen without scroll. Then programmatically scroll between messages. This creates a natural reading rhythm — no manual mouse scrolling needed.

## uiautomator — Finding Exact Coordinates

When taps miss, use uiautomator to dump the UI hierarchy and find exact element bounds:

```bash
# Dump current screen hierarchy
adb -s emulator-5554 shell uiautomator dump /sdcard/ui_dump.xml

# Find clickable elements by text
adb -s emulator-5554 shell cat /sdcard/ui_dump.xml | grep -oP 'text="BUTTON_TEXT"[^>]*bounds="\[[0-9]+,[0-9]+\]\[[0-9]+,[0-9]+\]"'

# Find EditText fields (input fields)
adb -s emulator-5554 shell cat /sdcard/ui_dump.xml | grep -oP 'class="android.widget.EditText"[^>]*bounds="\[[0-9]+,[0-9]+\]\[[0-9]+,[0-9]+\]"'

# Find buttons by resource-id
adb -s emulator-5554 shell cat /sdcard/ui_dump.xml | grep -oP 'resource-id="com.whatsapp:id/button_name"[^>]*bounds="\[[0-9]+,[0-9]+\]\[[0-9]+,[0-9]+\]"'
```

Bounds format: `[x1,y1][x2,y2]` → Center is at `((x1+x2)/2, (y1+y2)/2)`.

## Force Virtual Keyboard (IME)

Apps like WhatsApp suppress the virtual keyboard when they detect a physical keyboard (even if it doesn't work). Fix:

```bash
# Force IME to show even with hardware keyboard
adb -s emulator-5554 shell settings put system show_ime_with_hard_keyboard 1

# Verify
adb -s emulator-5554 shell settings get system show_ime_with_hard_keyboard

# List installed input methods
adb -s emulator-5554 shell ime list -a

# Force-restart the app after changing the setting
adb -s emulator-5554 shell am force-stop com.whatsapp
adb -s emulator-5554 shell am start -n com.whatsapp/com.whatsapp.Main
```

## Alert Dialog Handling

When an alert dialog blocks interaction, find its buttons:

```bash
# Dump UI, look for dialog buttons
adb -s emulator-5554 shell uiautomator dump /sdcard/ui_dump.xml
adb -s emulator-5554 shell cat /sdcard/ui_dump.xml | grep -i "button\|alert\|dialog"

# Click the "OK" or dismiss button
adb -s emulator-5554 shell input tap <button_center_x> <button_center_y>
```

## WhatsApp-Specific Notes

- The phone number field on WhatsApp registration **rejects** both `input text` and `input keyevent` — this is app-level protection against automation
- The alert about "custom ROM" appears when WhatsApp detects emulator environment
- Connecting the same phone number on emulator will **disconnect** the primary phone
- Workaround: use a secondary phone number for emulator, or use WhatsApp Web instead