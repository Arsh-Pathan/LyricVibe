"""Tests for PyQt6 UI components, settings dialog, and signal bridges."""

import sys
from unittest.mock import MagicMock, patch

from PyQt6.QtNetwork import QLocalServer, QLocalSocket
from PyQt6.QtWidgets import QApplication

from lyricvibe.lyrics.fetcher import LyricLine
from lyricvibe.ui.overlay import IPC_SERVER_NAME, AppSignals, FloatingLyricsWidget
from lyricvibe.ui.settings import SettingsDialog
from lyricvibe.utils.settings import DEFAULT_SETTINGS


def test_app_signals():
    signals = AppSignals()
    received = []

    def on_sync(delta):
        received.append(delta)

    signals.hotkey_sync_adjust.connect(on_sync)
    signals.hotkey_sync_adjust.emit(-0.5)
    signals.hotkey_sync_adjust.emit(0.5)

    assert received == [-0.5, 0.5]


def test_settings_dialog_lifecycle():
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)

    dlg = SettingsDialog(DEFAULT_SETTINGS)
    assert dlg.windowTitle() == "LyricVibe — Settings"
    assert dlg.settings["target_fps"] == 165
    assert dlg.settings["font_size"] == 42

    # Test preset application
    dlg._apply_preset(
        {
            "font_size": 48,
            "target_fps": 120,
        }
    )
    assert dlg.settings["font_size"] == 48
    assert dlg.settings["target_fps"] == 120

    dlg.close()


def test_floating_overlay_clickthrough_logic():
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)

    with patch("lyricvibe.ui.overlay.SpotifyClient"):
        widget = FloatingLyricsWidget(DEFAULT_SETTINGS)
        assert widget.is_locked is False
        assert len(widget._registered_hotkeys) == 6

        with patch.object(widget, "_set_window_clickthrough") as mock_set:
            widget.toggle_lock()
            assert widget.is_locked is True
            mock_set.assert_called_once()

            widget.toggle_lock()
            assert widget.is_locked is False

        # Clean shutdown without calling QApplication.quit
        widget.render_timer.stop()
        widget.poll_timer.stop()
        widget.smooth_timer.stop()
        if widget.tray_icon:
            widget.tray_icon.hide()
        widget.close()


def test_fit_font_dynamic_scaling():
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)

    with patch("lyricvibe.ui.overlay.SpotifyClient"):
        widget = FloatingLyricsWidget(DEFAULT_SETTINGS)
        font_short, _ = widget._fit_font(
            "Short line", max_w=800, base_size=42, family="Montserrat"
        )
        assert font_short.pointSize() == 42

        long_line = "This is an extraordinarily long sentence with numerous words that exceeds width"
        font_long, _ = widget._fit_font(
            long_line, max_w=200, base_size=42, family="Montserrat"
        )
        assert font_long.pointSize() < 42
        assert font_long.pointSize() >= 16

        widget.render_timer.stop()
        widget.poll_timer.stop()
        widget.smooth_timer.stop()
        if widget.tray_icon:
            widget.tray_icon.hide()
        widget.close()


def test_single_instance_ipc_server():
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)

    test_server_name = f"{IPC_SERVER_NAME}_test_uniq"
    QLocalServer.removeServer(test_server_name)

    server = QLocalServer()
    assert server.listen(test_server_name) is True

    client = QLocalSocket()
    client.connectToServer(test_server_name)
    assert client.waitForConnected(500) is True

    client.write(b"PING\n")
    client.waitForBytesWritten(200)

    server.close()
    client.disconnectFromServer()
    QLocalServer.removeServer(test_server_name)


def test_settings_dialog_escape_key_and_close():
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)

    dlg = SettingsDialog(DEFAULT_SETTINGS)
    dlg.show()
    assert dlg.isVisible() is True

    # Pressing Escape invokes reject()
    dlg.reject()
    assert dlg.isVisible() is False

    dlg.close()


def test_overlay_visibility_pauses_render_timer():
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)

    with patch("lyricvibe.ui.overlay.SpotifyClient"):
        widget = FloatingLyricsWidget(DEFAULT_SETTINGS)
        widget.show()
        assert widget.render_timer.isActive() is True

        widget.hide()
        assert widget.render_timer.isActive() is False

        widget.show()
        assert widget.render_timer.isActive() is True

        widget.render_timer.stop()
        widget.poll_timer.stop()
        widget.smooth_timer.stop()
        if widget.tray_icon:
            widget.tray_icon.hide()
        widget.close()


def test_track_switch_race_condition_protection():
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)

    with patch("lyricvibe.ui.overlay.SpotifyClient"):
        widget = FloatingLyricsWidget(DEFAULT_SETTINGS)
        widget.current_track_id = "Artist B - Song B"
        widget._current_fetch_id = 5

        stale_lyrics = [LyricLine(1.0, "Stale song lyrics")]
        valid_lyrics = [LyricLine(1.0, "Valid song lyrics")]

        # Case 1: Out-of-order response with stale fetch_id
        widget._on_lyrics_fetched(
            fetch_id=4, req_track_id="Artist B - Song B", lyrics=stale_lyrics
        )
        assert widget.lyrics is None

        # Case 2: Out-of-order response with mismatched track_id
        widget._on_lyrics_fetched(
            fetch_id=5, req_track_id="Artist A - Song A", lyrics=stale_lyrics
        )
        assert widget.lyrics is None

        # Case 3: Matching response
        widget._on_lyrics_fetched(
            fetch_id=5, req_track_id="Artist B - Song B", lyrics=valid_lyrics
        )
        assert widget.lyrics == valid_lyrics

        widget.render_timer.stop()
        widget.poll_timer.stop()
        widget.smooth_timer.stop()
        if widget.tray_icon:
            widget.tray_icon.hide()
        widget.close()


def test_multi_monitor_coordinate_preservation():
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)

    with patch("lyricvibe.ui.overlay.SpotifyClient"):
        widget = FloatingLyricsWidget(DEFAULT_SETTINGS)

        # Simulate secondary monitor located at x = 1920
        mock_screen = MagicMock()
        mock_geo = MagicMock()
        mock_geo.x.return_value = 1920
        mock_geo.width.return_value = 2560
        mock_screen.availableGeometry.return_value = mock_geo

        with patch.object(widget, "screen", return_value=mock_screen):
            widget._on_screen_changed()
            assert widget.window_x == 1920
            assert widget.window_w == 2560
            assert widget.geometry().x() == 1920

        widget.render_timer.stop()
        widget.poll_timer.stop()
        widget.smooth_timer.stop()
        if widget.tray_icon:
            widget.tray_icon.hide()
        widget.close()


def test_word_span_cache_and_irregular_spaces():
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)

    with patch("lyricvibe.ui.overlay.SpotifyClient"):
        widget = FloatingLyricsWidget(DEFAULT_SETTINGS)

        text_with_spaces = "  Multiple   spaces   between words  "
        spans = widget._get_word_spans(text_with_spaces)
        assert len(spans) == 4
        assert [s[0] for s in spans] == ["Multiple", "spaces", "between", "words"]

        # Verify spans match actual substring indices exactly
        for word, start, end in spans:
            assert text_with_spaces[start:end] == word

        widget.render_timer.stop()
        widget.poll_timer.stop()
        widget.smooth_timer.stop()
        if widget.tray_icon:
            widget.tray_icon.hide()
        widget.close()


def test_empty_lyric_line_clears_gracefully():
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)

    with patch("lyricvibe.ui.overlay.SpotifyClient"):
        widget = FloatingLyricsWidget(DEFAULT_SETTINGS)
        widget.current_track_id = "Artist - Song"
        widget.lyrics = [
            LyricLine(10.0, "Real lyric"),
            LyricLine(20.0, "   "),
        ]

        from lyricvibe.media.client import PlaybackState

        state = PlaybackState(
            is_playing=True,
            track_name="Song",
            artist_name="Artist",
            album_name="Album",
            album_art_url="",
            progress_sec=20.0,
            duration_sec=200.0,
            track_id="Artist - Song",
            updated_at=0.0,
            local_received_at=0.0,
        )

        with patch.object(widget.spotify, "estimate_progress", return_value=20.0):
            widget._check_line_update(state)
            assert widget.current_line_text == ""
            assert widget.engine.curr_text == ""

        widget.render_timer.stop()
        widget.poll_timer.stop()
        widget.smooth_timer.stop()
        if widget.tray_icon:
            widget.tray_icon.hide()
        widget.close()


def test_instrumental_gap_and_scrub_revival():
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)

    with patch("lyricvibe.ui.overlay.SpotifyClient"):
        widget = FloatingLyricsWidget(DEFAULT_SETTINGS)
        widget.current_track_id = "Artist - Song"
        widget.lyrics = [
            LyricLine(10.0, "Hello vocal line"),
            LyricLine(40.0, "Next line after 30s guitar solo"),
        ]

        from lyricvibe.media.client import PlaybackState

        state = PlaybackState(
            is_playing=True,
            track_name="Song",
            artist_name="Artist",
            album_name="Album",
            album_art_url="",
            progress_sec=11.0,
            duration_sec=200.0,
            track_id="Artist - Song",
            updated_at=0.0,
            local_received_at=0.0,
        )

        # 1. Active singing at 11s (adjusted ~11.2s)
        with patch.object(widget.spotify, "estimate_progress", return_value=11.0):
            widget._check_line_update(state)
            assert widget.current_line_text == "Hello vocal line"
            assert widget.engine.curr_text == "Hello vocal line"

        # 2. Reached instrumental break at 25s (line_elapsed = 15s > vocal_dur ~2.5s)
        with patch.object(widget.spotify, "estimate_progress", return_value=25.0):
            widget._check_line_update(state)
            # Text should be cleared during instrumental solo
            assert widget.engine.curr_text == ""
            assert widget.current_line_text == ""

        # 3. User rewinds back to 11.5s inside the same line's vocal window
        with patch.object(widget.spotify, "estimate_progress", return_value=11.5):
            widget._check_line_update(state)
            # Line must be revived smoothly!
            assert widget.current_line_text == "Hello vocal line"
            assert widget.engine.curr_text == "Hello vocal line"

        widget.render_timer.stop()
        widget.poll_timer.stop()
        widget.smooth_timer.stop()
        if widget.tray_icon:
            widget.tray_icon.hide()
        widget.close()


def test_color_swatch_custom_color_dialog():
    from PyQt6.QtGui import QColor

    from lyricvibe.ui.settings import ColorSwatch

    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)

    swatch = ColorSwatch("#1DB954")
    assert swatch.color() == "#1DB954"

    emitted_colors = []
    swatch.color_changed.connect(emitted_colors.append)

    # 1. Simulate user selecting a custom darker color (#4A148C)
    with patch(
        "lyricvibe.ui.settings.QColorDialog.getColor",
        return_value=QColor("#4A148C"),
    ):
        swatch._pick_custom_color()
        assert swatch.color() == "#4A148C"
        assert emitted_colors == ["#4A148C"]

    # 2. Simulate user canceling the color dialog
    invalid_color = QColor()
    with patch(
        "lyricvibe.ui.settings.QColorDialog.getColor",
        return_value=invalid_color,
    ):
        swatch._pick_custom_color()
        assert swatch.color() == "#4A148C"
        assert len(emitted_colors) == 1


def test_draw_sharp_line_highlight_slicing_no_bleed():
    from PyQt6.QtGui import QColor, QFont, QFontMetrics, QImage, QPainter

    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)

    with patch("lyricvibe.ui.overlay.SpotifyClient"):
        widget = FloatingLyricsWidget(DEFAULT_SETTINGS)

        img = QImage(800, 200, QImage.Format.Format_ARGB32_Premultiplied)
        img.fill(0)
        painter = QPainter(img)
        font = QFont("Arial", 24)
        metrics = QFontMetrics(font)
        painter.setFont(font)

        # Test line drawing with middle word highlighted
        widget._draw_sharp_line_with_highlight(
            painter=painter,
            metrics=metrics,
            text="First middle last",
            master_alpha=255,
            hl_enabled=True,
            hl_color=QColor("#1DB954"),
            hl_word_idx=1,
        )

        # Test first word highlighted
        widget._draw_sharp_line_with_highlight(
            painter=painter,
            metrics=metrics,
            text="First middle last",
            master_alpha=255,
            hl_enabled=True,
            hl_color=QColor("#D32F2F"),
            hl_word_idx=0,
        )

        # Test last word highlighted
        widget._draw_sharp_line_with_highlight(
            painter=painter,
            metrics=metrics,
            text="First middle last",
            master_alpha=255,
            hl_enabled=True,
            hl_color=QColor("#00E5FF"),
            hl_word_idx=2,
        )

        painter.end()

        widget.render_timer.stop()
        widget.poll_timer.stop()
        widget.smooth_timer.stop()
        if widget.tray_icon:
            widget.tray_icon.hide()
        widget.close()


def test_font_family_resolution_all_nine_fonts():
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)

    with patch("lyricvibe.ui.overlay.SpotifyClient"):
        widget = FloatingLyricsWidget(DEFAULT_SETTINGS)

        expected = [
            ("7clouds Signature (Edo SZ)", "Edo SZ"),
            ("7clouds Modern (Montserrat Black)", "Montserrat"),
            ("Poppins Bold (Modern Geometric)", "Poppins"),
            ("Bahnschrift Bold (DIN Geometric)", "Bahnschrift"),
            ("Impact Classic (Bold Poster)", "Impact"),
            ("Franklin Gothic (Vintage Headline)", "Franklin Gothic Medium"),
            ("Trebuchet Bold (Dynamic Modern)", "Trebuchet MS"),
            ("Georgia Bold (Editorial Serif)", "Georgia"),
            ("System Clean (Segoe UI)", "Segoe UI"),
        ]

        for setting_val, expected_family in expected:
            widget.settings["font_family"] = setting_val
            resolved = widget._get_active_font_family()
            assert resolved == expected_family, f"Expected {expected_family} for {setting_val}, got {resolved}"

        widget.render_timer.stop()
        widget.poll_timer.stop()
        widget.smooth_timer.stop()
        if widget.tray_icon:
            widget.tray_icon.hide()
        widget.close()


def test_settings_dialog_presets_tab_and_preview():
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)

    dlg = SettingsDialog(DEFAULT_SETTINGS)

    assert hasattr(dlg, "preset_preview")
    assert dlg.preset_preview is not None

    sample_preset = {
        "font_family": "Bahnschrift Bold (DIN Geometric)",
        "highlight_color": "#00E5FF",
        "font_size": 44,
        "target_fps": 144,
        "animation_style": "kinetic",
    }
    dlg._preview_preset(sample_preset)
    assert dlg.preset_preview.settings["highlight_color"] == "#00E5FF"
    assert dlg.preset_preview.settings["font_family"] == "Bahnschrift Bold (DIN Geometric)"

    dlg._apply_preset(sample_preset)
    assert dlg.combo_font.currentText() == "Bahnschrift Bold (DIN Geometric)"
    assert dlg.settings["highlight_color"] == "#00E5FF"
    assert dlg.settings["target_fps"] == 144

    dlg.close()


def test_settings_dialog_header_version_pill_no_active_pill():
    from PyQt6.QtWidgets import QLabel

    from lyricvibe import __version__

    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)

    dlg = SettingsDialog(DEFAULT_SETTINGS)

    labels = dlg.findChildren(QLabel)
    texts = [lbl.text() for lbl in labels]

    assert not any("● Active" in t for t in texts)
    assert not any(t.strip() == "Active" for t in texts)
    assert any(f"v{__version__}" in t for t in texts)

    dlg.close()


def test_settings_dialog_effects_tab_categories():
    from lyricvibe.core.animation import ANIMATION_CATALOG, ANIMATION_CATEGORIES

    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)

    dlg = SettingsDialog(DEFAULT_SETTINGS)
    assert hasattr(dlg, "effects_preview")
    assert dlg.effects_preview is not None
    assert hasattr(dlg, "combo_fx_anim")

    # Test filtering to 'smooth'
    dlg._filter_animation_category("smooth")
    smooth_keys = [dlg.combo_fx_anim.itemData(i) for i in range(1, dlg.combo_fx_anim.count())]
    for anim in ANIMATION_CATEGORIES["smooth"]:
        assert anim in smooth_keys

    # Test filtering back to 'all'
    dlg._filter_animation_category("all")
    all_keys = [dlg.combo_fx_anim.itemData(i) for i in range(1, dlg.combo_fx_anim.count())]
    assert len(all_keys) == len(ANIMATION_CATALOG)

    dlg.close()


def test_overlay_ensure_topmost_safely_calls_win32():
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)

    with patch("lyricvibe.ui.overlay.SpotifyClient"):
        widget = FloatingLyricsWidget(DEFAULT_SETTINGS)

        # Calling _ensure_topmost should succeed without raising any exception
        widget._ensure_topmost()

        # Calling toggle_lock should invoke _set_window_clickthrough and _ensure_topmost
        with patch.object(widget, "_ensure_topmost") as mock_top:
            widget.toggle_lock()
            mock_top.assert_called_once()
            widget.toggle_lock()

        widget.render_timer.stop()
        widget.poll_timer.stop()
        widget.smooth_timer.stop()
        if widget.tray_icon:
            widget.tray_icon.hide()
        widget.close()


def test_overlay_per_character_rotation_rendering():
    from PyQt6.QtGui import QColor, QFont, QFontMetrics, QImage, QPainter

    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)

    with patch("lyricvibe.ui.overlay.SpotifyClient"):
        widget = FloatingLyricsWidget(DEFAULT_SETTINGS)

        img = QImage(800, 200, QImage.Format.Format_ARGB32_Premultiplied)
        img.fill(0)
        painter = QPainter(img)
        font = QFont("Arial", 24)
        metrics = QFontMetrics(font)
        painter.setFont(font)

        test_text = "Bursting letters"
        n = len(test_text)
        ox = [2.0] * n
        oy = [-5.0] * n
        alphas = [0.8] * n
        scales = [1.1] * n
        rotations = [15.0] * n

        # Test _draw_per_char with character rotations and scaling
        widget._draw_per_char(
            painter=painter,
            metrics=metrics,
            text=test_text,
            offsets_x=ox,
            offsets_y=oy,
            char_alphas=alphas,
            char_scales=scales,
            char_rotations=rotations,
            master_alpha=255,
            hl_enabled=True,
            hl_color=QColor("#1DB954"),
            hl_word_idx=0,
        )

        painter.end()

        widget.render_timer.stop()
        widget.poll_timer.stop()
        widget.smooth_timer.stop()
        if widget.tray_icon:
            widget.tray_icon.hide()
        widget.close()


def test_line_does_not_disappear_early_during_standard_gaps():
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)

    with patch("lyricvibe.ui.overlay.SpotifyClient"):
        widget = FloatingLyricsWidget(DEFAULT_SETTINGS)
        widget.current_track_id = "Artist - Song"
        widget.lyrics = [
            LyricLine(10.0, "Short line"),
            LyricLine(15.0, "Next line after 5s gap"),
        ]

        from lyricvibe.media.client import PlaybackState

        state = PlaybackState(
            is_playing=True,
            track_name="Song",
            artist_name="Artist",
            album_name="Album",
            album_art_url="",
            progress_sec=10.5,
            duration_sec=200.0,
            track_id="Artist - Song",
            updated_at=0.0,
            local_received_at=0.0,
        )

        # 1. At 10.5s: Line is active
        with patch.object(widget.spotify, "estimate_progress", return_value=10.5):
            widget._check_line_update(state)
            assert widget.current_line_text == "Short line"
            assert widget.engine.curr_text == "Short line"

        # 2. At 13.5s (gap = 5.0s, elapsed = 3.7s): Line MUST NOT disappear early!
        with patch.object(widget.spotify, "estimate_progress", return_value=13.5):
            widget._check_line_update(state)
            assert widget.current_line_text == "Short line"
            assert widget.engine.curr_text == "Short line"

        widget.render_timer.stop()
        widget.poll_timer.stop()
        widget.smooth_timer.stop()
        if widget.tray_icon:
            widget.tray_icon.hide()
        widget.close()


def test_settings_dialog_black_and_white_theme():
    from lyricvibe.ui.settings import MD3

    assert MD3.PRIMARY == "#FFFFFF"
    assert MD3.ON_PRIMARY == "#000000"
    assert MD3.SURFACE == "#0A0A0C"

    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)

    dlg = SettingsDialog(DEFAULT_SETTINGS)
    assert dlg.windowTitle() == "LyricVibe — Settings"
    dlg.close()


def test_fade_away_long_gap_does_not_strobe_or_retrigger():
    """Regression test: long instrumental/outro fade-away must clear ONCE and never strobe."""
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)

    with patch("lyricvibe.ui.overlay.SpotifyClient"):
        widget = FloatingLyricsWidget(DEFAULT_SETTINGS)
        widget.current_track_id = "Artist - Song"
        widget.lyrics = [
            LyricLine(10.0, "One two three four five six seven eight"),
            LyricLine(35.0, "Next line after long instrumental break"),
        ]

        from lyricvibe.media.client import PlaybackState

        state = PlaybackState(
            is_playing=True,
            track_name="Song",
            artist_name="Artist",
            album_name="Album",
            album_art_url="",
            progress_sec=10.5,
            duration_sec=200.0,
            track_id="Artist - Song",
            updated_at=0.0,
            local_received_at=0.0,
        )

        trigger_calls = 0
        clear_calls = 0
        orig_trigger = widget.engine.trigger_line
        orig_clear = widget.engine.clear_line

        def count_trigger(*args, **kwargs):
            nonlocal trigger_calls
            trigger_calls += 1
            return orig_trigger(*args, **kwargs)

        def count_clear(*args, **kwargs):
            nonlocal clear_calls
            clear_calls += 1
            return orig_clear(*args, **kwargs)

        with (
            patch.object(widget.engine, "trigger_line", side_effect=count_trigger),
            patch.object(widget.engine, "clear_line", side_effect=count_clear),
        ):
            # Trigger line initially at 10.5s
            with patch.object(widget.spotify, "estimate_progress", return_value=10.5):
                widget._check_line_update(state)
            assert trigger_calls == 1
            assert clear_calls == 0

            # Simulate 60 consecutive frames sweeping from 14.0s to 26.0s across hold_dur
            for step in range(60):
                t = 14.0 + step * 0.2
                with patch.object(widget.spotify, "estimate_progress", return_value=t):
                    widget._check_line_update(state)

            assert clear_calls == 1, f"Expected 1 clear, got {clear_calls}"
            assert trigger_calls == 1, f"Line strobed/re-triggered ({trigger_calls} calls)"
            assert widget.engine.curr_text == ""

            # Deliberate rewind far inside vocal window revives line once
            with patch.object(widget.spotify, "estimate_progress", return_value=11.0):
                widget._check_line_update(state)
            assert trigger_calls == 2
            assert widget.engine.curr_text == "One two three four five six seven eight"

        widget.render_timer.stop()
        widget.poll_timer.stop()
        widget.smooth_timer.stop()
        if widget.tray_icon:
            widget.tray_icon.hide()
        widget.close()


def test_overlay_chroma_and_per_char_kerned_rendering():
    from PyQt6.QtGui import QColor, QFont, QFontMetrics, QImage, QPainter

    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)

    with patch("lyricvibe.ui.overlay.SpotifyClient"):
        widget = FloatingLyricsWidget(DEFAULT_SETTINGS)

        # Verify window height increased to avoid clipping dramatic vertical animations
        assert widget.window_h >= 240

        # Test alpha-only per-char animation (erase_reveal) and chroma animation (cyber_glitch_rgb)
        for anim in ("erase_reveal", "cyber_glitch_rgb", "chromatic_slam"):
            widget.engine.trigger_line("Kerned chroma test", duration=3.0, anim_type=anim)
            state = widget.engine.update()
            assert state["anim_type"] == anim

        img = QImage(800, 240, QImage.Format.Format_ARGB32_Premultiplied)
        img.fill(0)
        painter = QPainter(img)
        font = QFont("Arial", 24)
        metrics = QFontMetrics(font)
        painter.setFont(font)

        widget._draw_per_char(
            painter=painter,
            metrics=metrics,
            text="AV Wa Te",
            offsets_x=[0.0] * 8,
            offsets_y=[0.0] * 8,
            char_alphas=[0.5, 0.7, 1.0, 1.0, 0.8, 0.6, 0.9, 1.0],
            char_scales=[1.0] * 8,
            char_rotations=[0.0] * 8,
            master_alpha=255,
            hl_enabled=True,
            hl_color=QColor("#1DB954"),
            hl_word_idx=1,
        )
        painter.end()
        assert len(widget._char_x_cache) >= 1

        widget.render_timer.stop()
        widget.poll_timer.stop()
        widget.smooth_timer.stop()
        if widget.tray_icon:
            widget.tray_icon.hide()
        widget.close()
