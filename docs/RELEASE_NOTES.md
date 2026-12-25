# Release Notes

## LyricVibe v1.2.0 — Fade-Away Strobe Fix, Sub-Frame SMTC Sync & 16 New Signature Animations

### Critical Bug Fixes
- **Fixed the 165Hz Fade-Away Strobe Glitch**:
  - Replaced mutable `self.engine.word_ends`-dependent hold duration with a pure `_compute_line_hold_dur()` calculation. Previously, clearing a line cleared `word_ends`, which jumped `hold_dur` upward on the next 6ms frame and immediately re-triggered the line in an infinite clear/trigger loop during every fade-away window.
- **Decoupled Visual Entrance & Audio Sync Clocks**:
  - Separated `anim_start_perf` (visual entrance, per-char physics, motion blur) from `curr_start_perf` (audio word highlight timing) so `lead_sec` and `sync_to_audio()` drift adjustments never truncate or stutter entrance animations.
- **Eliminated Per-Character Kerning Snap & Clipping**:
  - `_draw_per_char` now uses exact kerned prefix widths (cached) and respects `text_color`, preventing horizontal glyph snaps when settling into full-line rendering.
  - Enabled per-character rendering for alpha/scale-only animations (e.g., `erase_reveal`).
  - Increased overlay window height from `180px` to `240px` to prevent clipping tall fonts and vertical animations.
  - Explicitly ended `QPainter` and cleared the translucent buffer whenever visible alpha drops to `<= 0.01`.
- **Activated Real-Time RGB Chromatic Aberration Rendering**:
  - Both the overlay and `LivePreview` now render subtle decaying cyan/magenta RGB split passes when `chroma > 0.15`.

### Tighter Audio Synchronization
- **SMTC Listener (`spotify_listener.ps1`)**:
  - Polls at **~12.5 Hz (80 ms)** with a **350 ms** WinRT `Await` timeout.
  - Re-samples `GetPlaybackInfo()` and `GetTimelineProperties()` immediately after any metadata refresh so blocking calls never skew reported timestamps.
  - Factors `PlaybackRate` into real-time position extrapolation and emits `sampled_at` for IPC delay compensation.
- **Anchor-Aware Smoothing (`SpotifyClient`)**:
  - Compensates IPC latency via `sampled_at` and distinguishes unchanged SMTC anchors (gentle jitter trim) from fresh anchors (snappy resync/seek lock).
- **Frame-Rate Snapshot Pickup (`FloatingLyricsWidget`)**:
  - `_on_render_tick()` pulls fresh SMTC snapshots directly every 6ms frame instead of waiting on a 250ms timer; `poll_timer` tightened to 80ms with a 3-tick idle debounce.

### 16 Brand-New Animations (88 Total — All 72 Existing Preserved)
- **Smooth**: `silk_curtain_rise`, `moonlight_halo`
- **Kinetic**: `chromatic_slam`, `warp_speed_zoom`
- **Cinematic**: `vinyl_spin_in`, `hologram_flicker`
- **Per-Character**: `domino_wave`, `typewriter_kinetic`, `gravity_bounce_chars`, `origami_unfold`, `pendulum_drop_chars`
- **Rare & Experimental**: `cyber_glitch_rgb`, `shockwave_ripple`, `magnetic_converge`, `dna_helix_weave`, `firework_bloom`

### Settings UI Polish
- Header version pill now dynamically reads `lyricvibe.__version__` (`v1.2.0`).
- Animation category counts update dynamically across all 88 animations.
- Fixed `LivePreview` outgoing text font fitting, highlight/text color preservation, `skew_x`, `chroma`, and preset preview animation selection.

---

## LyricVibe v1.1.1 — Tighter Audio Sync & Fade-Away Rendering Fix

### Key Fixes & Improvements in v1.1.1

- **Tighter Audio Synchronization**:
  - Increased Windows SMTC listener polling from 4 Hz (250 ms) to 10 Hz (100 ms) for faster response to track changes, seeks, and playback updates.
  - Cached SMTC media metadata (`TryGetMediaPropertiesAsync`) so it only refreshes on track/session/timeline changes (with a 1-second safety refresh), eliminating variable blocking stalls before position reporting.
  - Lowered WinRT `Await` timeout from 1200 ms to 400 ms to prevent temporary freezes from lagging lyric timing.
  - Added gentle micro-jitter smoothing in `SpotifyClient` for small SMTC deltas (`< 80 ms`) while keeping seeks and larger drifts instant.
  - Synced lyric line transition checks directly into the 165 Hz render tick instead of waiting on a coarse 50 ms timer.
  - Tightened drift correction thresholds in `AnimationEngine.sync_to_audio` for smoother word-by-word highlight locking.

- **Fade-Away & Idle Rendering Glitch Fixes**:
  - Explicitly cleared the translucent layered window with `QPainter.CompositionMode_Clear` when no lyric line is active, preventing stale/ghost pixels after a line fades out.
  - Stopped redundant 165 Hz repaints when the overlay is empty/idle to eliminate unnecessary DWM compositor churn.
  - Removed `SWP_SHOWWINDOW` from the periodic `_ensure_topmost` `SetWindowPos` call so already-visible layered overlays don't flicker during long holds or fade-outs.
  - Preserved `text_color`, active word highlight color, and hand-drawn underline during outgoing line fade-outs instead of snapping to flat white on frame 1.
  - Smoothed outgoing motion blur to ramp from `0.0` instead of jumping to `-4.0` when a line exits.
  - Added hysteresis (`hold_dur - 0.5s`) before reviving a line cleared during an extended instrumental/outro gap so boundary jitter cannot re-trigger flicker.

---

## LyricVibe v1.1.0 — Word-Level Sync, Black & White UI, Multi-Artist Matching & Setup Installer

### Key Features & Improvements in v1.1.0

- **Word-to-Word Synchronized Highlighting**:
  - Full Enhanced LRC parser decoding inner syllable and word-level timestamps (`<mm:ss.xx>`).
  - Active word-level highlight tracking that illuminates words precisely in sync with vocal phrasing.
  - Hand-drawn animated underline effect that sketches underneath the active word with natural pencil tremors.

- **Natural Phrasing & Interlude Preservation**:
  - Resolved early line disappearances: lyrical lines remain visible throughout natural vocal breathers and short pauses (`gap < 8.0s`) until the subsequent line starts.
  - Extended instrumental interludes (`gap >= 8.0s`) linger with generous padding (`min(gap * 0.75, vocal_end + 3.0)`) before fading out gracefully.

- **Obsidian Black & White Minimalist UI**:
  - Transformed the Settings customizer into a clean monochrome design.
  - Obsidian dark surfaces (`#0A0A0C`), zinc container cards (`#141417`, `#222226`), pure white typography, and white active tab indicators.
  - Redesigned 74px header featuring a framed icon badge, bold title typography, silver subtitle, and bordered version pill.

- **Multi-Artist & Field-Specific Lyrics Matching**:
  - Multi-artist extractor (`get_all_artists`) automatically detects primary composers and secondary vocalists (e.g., Pritam, Arijit Singh).
  - Exact GET and field-specific queries (`api/search?track_name=...&artist_name=...`) directly query LRCLIB composite B-tree indices to prevent HTTP 503 Server Overload errors.
  - Safe duration and metadata parsing preventing `TypeError` on null duration or missing fields.
  - Reduced negative cache TTL to 30 seconds for quick recovery from momentary connection hiccups.

- **Comprehensive Unicode & Tag Normalization**:
  - Normalizes Unicode smart quotes (`’`, `‘`, `“`, `”`) and dashes (`–`, `—`, `…`).
  - Enhanced tag stripping handles `- Explicit`, `- Acoustic`, `- Deluxe`, `- Instrumental`, `- Remastered`, and trailing `- <Artist>` tags.

- **Rare Experimental Physics Animations**:
  - Added rare high-energy animations: `supernova_burst`, `falling_down_screen`, `vortex_black_hole`, `quantum_vaporize`, `lightning_strike_glitch`, and `matrix_rain_cascade`.
  - Supports 2D character rotation and particle drift physics during line transitions.

- **Topmost Window Watchdog**:
  - Periodic Win32 `SetWindowPos` watchdog actively maintains `HWND_TOPMOST` and `WS_EX_TOPMOST` styles, preventing background apps, browsers, or games from occluding the overlay.

- **Professional Windows Setup Installer**:
  - Native Windows installer (`LyricVibe-Setup-v1.1.0.exe`) built with Inno Setup 6.
  - Guided setup wizard with options for Desktop shortcut, Start Menu folder, and clean uninstaller in Windows Add or Remove Programs.
  - Self-contained portable executable (`LyricVibe.exe`) and portable zip archive (`LyricVibe-v1.1.0-Windows.zip`).

- **Test Suite & CI/CD Stability**:
  - 117 automated tests passing across Python 3.10, 3.11, 3.12, and 3.13.
  - Fully mocked registry and isolated headless test runs for reliable GitHub Actions execution.

---

## LyricVibe v1.0.0 — Cinematic 165Hz Floating Lyrics Overlay for Spotify

**Real-time synchronized lyrics floating borderless on your screen — no Spotify Premium required.**

---

### Demo Video & Screenshots

<div align="center">
  <a href="https://youtu.be/0j6qynWk0WA" target="_blank" rel="noopener noreferrer">
    <img src="https://raw.githubusercontent.com/Arsh-Pathan/LyricVibe/main/assets/youtube-preview.png" width="100%" alt="Watch LyricVibe Demo on YouTube" />
  </a>
  <p><a href="https://youtu.be/0j6qynWk0WA" target="_blank" rel="noopener noreferrer"><b>Watch Full 1080p 60FPS Video Demonstration on YouTube &rarr;</b></a></p>
</div>

<div align="center">
  <img src="https://raw.githubusercontent.com/Arsh-Pathan/LyricVibe/main/assets/overlay-preview.png" width="100%" alt="Floating Lyrics Overlay" />
  <p><i>Real-time synchronized floating lyrics with active word highlight and smooth continuous physics.</i></p>
</div>

<div align="center">
  <img src="https://raw.githubusercontent.com/Arsh-Pathan/LyricVibe/main/assets/settings-preview.png" width="520" alt="LyricVibe Customization Panel" />
  <p><i>Modern dark-themed customization panel with live preview.</i></p>
</div>

---

### Key Highlights

- **Pure Floating Overlay**: Zero window borders, zero background — only pure typography floating seamlessly on top of your games, browsers, and desktop.
- **No Spotify Premium Required**: Reads playback telemetry via Windows System Media Transport Controls (WinRT SMTC). Works out of the box with Spotify Free and Premium.
- **Zero API Keys & Zero Configuration**: Instant startup without needing Spotify developer tokens or Spotify login credentials.
- **165Hz Fluid Rendering**: Hardware-accelerated PyQt6 rendering at your display's native refresh rate (60Hz–240Hz).
- **Continuous Fade Physics**: 100% glitch-free smooth baseline transitions with zero sudden text snapping or jumps.
- **Versatile Highlight Palette**: Rich darker tones (Spotify Green, Deep Emerald, Crimson, Royal Purple, Midnight Indigo, Deep Teal) and ultra-bright neon colors that rotate automatically per song, or can be chosen via the custom color picker.
- **Universal Multi-Script Transliteration**: Automatically converts Devanagari (Hindi), Perso-Arabic (Urdu), Gurmukhi (Punjabi), Bengali, and Gujarati lyrics into clean Latin Roman text with zero missing glyph boxes.
- **55+ Dynamic Animations**: Scale fades, kinetic snaps, word-by-word reveals, soft glows, and directional motion blur.
- **Smart LRCLIB Matching**: Automatically strips movie suffixes, artist tags, remaster notes, producer credits, and viral modifiers for high-accuracy lyrics lookup.

---

### Installation & Quick Start

#### Standalone Executable (No Python Required)
1. Download `LyricVibe.exe` or `LyricVibe-v1.0.0-Windows.zip` below.
2. Run `LyricVibe.exe`.
3. Play music on Spotify — the lyrics will appear automatically!

#### Global Hotkeys
- **Ctrl + Alt + S** or double-click text: Open Settings Customizer
- **Ctrl + Alt + L**: Lock overlay / click-through mode
- **Ctrl + Alt + H**: Hide / Show overlay
- **Ctrl + Alt + [ / ]**: Adjust audio sync offset (-0.5s / +0.5s)
- **Ctrl + Alt + Q**: Quit overlay
