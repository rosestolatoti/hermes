# Audio Communication Reference

## User Preference
- **Always respond with audio when user sends audio**
- Use Python for audio transcription
- Use computer access for file processing
- Generate and return audio responses

## Audio File Locations
Common audio download locations:
- `~/Downloads/` - default download directory
- Look for `.mp3`, `.wav`, `.m4a` files

## Audio Processing Commands
```bash
# Check for audio files
ls -lh ~/Downloads/*.mp3

# Basic audio info
ffprobe -hide_banner -show_streams -show_format file.mp3

# Audio transcription (when available)
# Use appropriate transcription tools based on what's installed
```

## Text-to-Speech
- Use `text_to_speech` tool to generate audio responses
- Save to appropriate location for delivery
- Use `MEDIA:/path/to/audio` for delivery to messaging platforms

## Workflow Steps
1. Receive audio from user
2. Transcribe using available tools
3. Process and understand content
4. Generate audio response
5. Deliver response to user

## Common Audio Files Found
Based on recent session:
- YouTube audio downloads in `~/Downloads/`
- Various formats: .mp3, .wav, .m4a
- Large files common (75MB+ for long content)