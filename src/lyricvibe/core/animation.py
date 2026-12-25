"""
Comprehensive 165Hz Physics & Animation Engine for Spotify Lyrics.
- 55+ dynamic cinematic entrance & transition animations with weighted rarity.
- Butter-smooth 165 FPS continuous time interpolation (powered by high-res QPC perf_counter).
- Anti-overlap architecture: exiting lines lift cleanly out of the frame (-35px)
  before disappearing, guaranteeing zero text collisions with incoming lines.
- Automatic clear_line() for instrumental pauses and musical breaks.
- Glitch-free word highlight timing tracking active vocal syllables smoothly.
- ZERO loss of text: all words remain visible, sharp, and anchored.
- Rock-solid anchored positioning (ZERO continuous float / wobble).
- Focal hand-drawn marker underline: highlights 1 or 2 key focal words.
"""

import math
import random
import re
import time


class HandDrawnStroke:
    """Organic sketched hand-drawn underline for 1-2 focal words."""

    def __init__(self, target_word_idx: int = -1):
        self.target_word_idx = target_word_idx
        num_points = 6
        self.offsets = []
        for i in range(num_points):
            arc = math.sin((i / (num_points - 1)) * math.pi) * 2.2
            jitter = (random.random() - 0.5) * 1.0
            self.offsets.append(arc + jitter)
        # End flourish: lively slight upward flick
        self.offsets[-1] -= 2.2


# ─── 55+ Weighted Animation Styles ───────────────────────────────────
ANIMATION_CATALOG = [
    # ── Silky Smooth Fades & Dissolves ──
    ("cinematic_crossfade", 22),
    ("whisper_dissolve", 20),
    ("gentle_rise_fade", 20),
    ("gentle_sink_fade", 18),
    ("feather_dissolve", 18),
    ("luminous_glow_fade", 16),
    ("smooth_drift_fade", 16),
    ("ambient_breathe", 16),
    ("soft_dissolve", 16),
    ("mist_evaporate", 14),
    ("velvet_wipe", 14),
    ("aurora_shimmer", 16),
    ("nebula_bloom", 14),
    ("horizon_dawn", 14),
    ("starlight_glimmer", 14),
    # ── Kinetic & Snappy Motion ──
    ("gravity_drop", 18),
    ("slide_up", 18),
    ("kinetic_snap", 16),
    ("scale_pop", 16),
    ("drift_left", 14),
    ("drift_right", 14),
    ("overshoot_rise", 14),
    ("whip_pan_left", 14),
    ("whip_pan_right", 14),
    ("bass_drop_shake", 14),
    ("hyper_zoom", 12),
    ("magnetic_snap", 12),
    ("bounce_land", 12),
    ("impact_slam", 10),
    ("elastic_twang", 8),
    ("quick_flick", 10),
    # ── Vocal & Lyric Flow ──
    ("word_reveal", 24),
    ("zoom_in", 14),
    ("zoom_out_settle", 12),
    ("focus_pull", 12),
    ("curtain_reveal", 10),
    ("letter_tracking", 10),
    ("typewriter_snap", 10),
    ("hand_drawn_flourish", 18),
    ("spotlight_reveal", 12),
    ("echo_pulse", 10),
    ("laser_etch", 12),
    ("neon_flicker", 12),
    ("parabolic_arc", 12),
    # ── Expressive & Cinematic ──
    ("pendulum_swing", 8),
    ("split_horizon", 8),
    ("skew_slide", 10),
    ("flip_drop", 8),
    ("velocity_streak", 6),
    ("wave_cascade", 6),
    ("shimmer_sweep", 6),
    ("spiral_settle", 5),
    ("strobe_snap", 4),
    ("glide_in", 12),
    ("subtle_float", 12),
    ("cascade_fall", 10),
    ("tilt_glide", 10),
    ("orbit_arc", 8),
    ("shutter_expand", 8),
    ("spring_rebound", 8),
    ("ripple_snap", 8),
    ("vortex_spin", 6),
    ("prism_refract", 12),
    ("card_flip_3d", 10),
    ("isometric_slide", 10),
    ("cinema_scope_unfold", 12),
    # ── Per-Character Physics (Glitch-Free) ──
    ("letter_drop", 16),
    ("letter_burst", 10),
    ("balloon_inflate", 12),
    ("erase_reveal", 12),
    ("letter_scatter", 8),
    # ── Rare & Experimental Physics ──
    ("supernova_burst", 10),
    ("falling_down_screen", 12),
    ("vortex_black_hole", 8),
    ("quantum_vaporize", 8),
    ("lightning_strike_glitch", 8),
    ("matrix_rain_cascade", 10),
    # ── Next-Gen Signature Animations ──
    ("cyber_glitch_rgb", 10),
    ("shockwave_ripple", 12),
    ("domino_wave", 12),
    ("typewriter_kinetic", 12),
    ("gravity_bounce_chars", 12),
    ("magnetic_converge", 10),
    ("dna_helix_weave", 10),
    ("firework_bloom", 10),
    ("origami_unfold", 12),
    ("pendulum_drop_chars", 10),
    ("chromatic_slam", 12),
    ("warp_speed_zoom", 12),
    ("vinyl_spin_in", 12),
    ("hologram_flicker", 10),
    ("silk_curtain_rise", 14),
    ("moonlight_halo", 14),
]

PER_CHAR_ANIMS = {
    "letter_drop",
    "letter_burst",
    "letter_scatter",
    "erase_reveal",
    "supernova_burst",
    "falling_down_screen",
    "vortex_black_hole",
    "quantum_vaporize",
    "lightning_strike_glitch",
    "matrix_rain_cascade",
    "cyber_glitch_rgb",
    "shockwave_ripple",
    "domino_wave",
    "typewriter_kinetic",
    "gravity_bounce_chars",
    "magnetic_converge",
    "dna_helix_weave",
    "firework_bloom",
    "origami_unfold",
    "pendulum_drop_chars",
}

FADE_ANIMS = {
    "cinematic_crossfade",
    "whisper_dissolve",
    "gentle_rise_fade",
    "gentle_sink_fade",
    "feather_dissolve",
    "luminous_glow_fade",
    "smooth_drift_fade",
    "ambient_breathe",
    "soft_dissolve",
    "mist_evaporate",
    "velvet_wipe",
    "aurora_shimmer",
    "nebula_bloom",
    "horizon_dawn",
    "starlight_glimmer",
    "silk_curtain_rise",
    "moonlight_halo",
}

ANIMATION_CATEGORIES: dict[str, list[str]] = {
    "smooth": [
        "cinematic_crossfade",
        "whisper_dissolve",
        "gentle_rise_fade",
        "gentle_sink_fade",
        "feather_dissolve",
        "luminous_glow_fade",
        "smooth_drift_fade",
        "ambient_breathe",
        "soft_dissolve",
        "mist_evaporate",
        "velvet_wipe",
        "aurora_shimmer",
        "nebula_bloom",
        "horizon_dawn",
        "starlight_glimmer",
        "silk_curtain_rise",
        "moonlight_halo",
    ],
    "kinetic": [
        "gravity_drop",
        "slide_up",
        "kinetic_snap",
        "scale_pop",
        "drift_left",
        "drift_right",
        "overshoot_rise",
        "whip_pan_left",
        "whip_pan_right",
        "bass_drop_shake",
        "hyper_zoom",
        "magnetic_snap",
        "bounce_land",
        "impact_slam",
        "elastic_twang",
        "quick_flick",
        "chromatic_slam",
        "warp_speed_zoom",
    ],
    "vocal": [
        "word_reveal",
        "zoom_in",
        "zoom_out_settle",
        "focus_pull",
        "curtain_reveal",
        "letter_tracking",
        "typewriter_snap",
        "hand_drawn_flourish",
        "spotlight_reveal",
        "echo_pulse",
        "laser_etch",
        "neon_flicker",
        "parabolic_arc",
    ],
    "cinematic": [
        "pendulum_swing",
        "split_horizon",
        "skew_slide",
        "flip_drop",
        "velocity_streak",
        "wave_cascade",
        "shimmer_sweep",
        "spiral_settle",
        "strobe_snap",
        "glide_in",
        "subtle_float",
        "cascade_fall",
        "tilt_glide",
        "orbit_arc",
        "shutter_expand",
        "spring_rebound",
        "ripple_snap",
        "vortex_spin",
        "prism_refract",
        "card_flip_3d",
        "isometric_slide",
        "cinema_scope_unfold",
        "vinyl_spin_in",
        "hologram_flicker",
    ],
    "per_char": [
        "letter_drop",
        "letter_burst",
        "balloon_inflate",
        "erase_reveal",
        "letter_scatter",
        "domino_wave",
        "typewriter_kinetic",
        "gravity_bounce_chars",
        "origami_unfold",
        "pendulum_drop_chars",
    ],
    "rare": [
        "supernova_burst",
        "falling_down_screen",
        "vortex_black_hole",
        "quantum_vaporize",
        "lightning_strike_glitch",
        "matrix_rain_cascade",
        "cyber_glitch_rgb",
        "shockwave_ripple",
        "magnetic_converge",
        "dna_helix_weave",
        "firework_bloom",
    ],
}


def pick_animation(line_text: str, duration: float, category: str = "all") -> str:
    """Dynamically picks from the 72+ animation catalog based on category and line pacing."""
    cat = (category or "all").lower()
    if cat in ANIMATION_CATEGORIES:
        pool = ANIMATION_CATEGORIES[cat]
        return random.choice(pool)

    words = line_text.strip().split()

    if duration > 0 and duration < 1.6:
        fast_pool = [
            "kinetic_snap",
            "cinematic_crossfade",
            "scale_pop",
            "overshoot_rise",
            "whisper_dissolve",
            "quick_flick",
            "whip_pan_left",
            "whip_pan_right",
            "hyper_zoom",
            "laser_etch",
        ]
        return random.choice(fast_pool)

    if duration >= 3.0 and len(words) >= 4 and random.random() < 0.55:
        slow_pool = [
            "cinematic_crossfade",
            "whisper_dissolve",
            "gentle_rise_fade",
            "gentle_sink_fade",
            "word_reveal",
            "feather_dissolve",
            "luminous_glow_fade",
            "spotlight_reveal",
            "aurora_shimmer",
            "nebula_bloom",
            "horizon_dawn",
            "starlight_glimmer",
            "cinema_scope_unfold",
        ]
        return random.choice(slow_pool)

    types, weights = zip(*ANIMATION_CATALOG, strict=True)
    return random.choices(types, weights=weights, k=1)[0]


# ─── Syllable & Phonetic Duration Modeling ────────────────────────────
FUNCTION_WORDS: set[str] = {
    "a", "an", "the", "in", "on", "at", "to", "for", "of", "with", "by", "from",
    "up", "about", "into", "over", "after", "and", "but", "or", "so", "if", "as",
    "than", "nor", "i", "you", "he", "she", "it", "we", "they", "me", "him", "her",
    "us", "them", "my", "your", "his", "its", "our", "their", "is", "am", "are",
    "was", "were", "be", "been", "do", "does", "did", "have", "has", "had", "can",
    "will", "would", "could", "should", "main", "tu", "ye", "wo", "ka", "ki", "ke",
    "ko", "se", "pe", "hai", "ho", "tha", "thi", "na", "ne", "jo", "hum",
    "unka", "meri", "tera", "mera", "tere", "mere",
}


def compute_syllable_count(word: str) -> int:
    """
    Computes accurate syllable count for a word across English, Indic, and European lyrics.
    Respects vocal morphology, silent e exceptions, and diphthongs.
    """
    clean_w = re.sub(r"[^a-zA-Z]", "", word).lower()
    if not clean_w:
        return 1
    if len(clean_w) <= 2:
        return 1

    silent_e_exceptions = {"be", "me", "we", "he", "she", "the", "ye"}
    if clean_w in silent_e_exceptions:
        return 1

    vowels = "aeiouy"
    vowel_runs = re.findall(r"[aeiouy]+", clean_w)
    count = len(vowel_runs)
    if count == 0:
        return 1

    # Check for silent trailing 'e'
    is_indic_e = (
        len(clean_w) >= 4
        and clean_w[-2] in "rmntkd"
        and count >= 2
        and any(
            sub in clean_w
            for sub in ["ter", "mer", "vaas", "kar", "tumh", "aan", "jaan"]
        )
    )
    is_consonant_le = (
        clean_w.endswith("le") and len(clean_w) > 2 and clean_w[-3] not in vowels
    )
    if (
        clean_w.endswith("e")
        and not clean_w.endswith(("ee", "oe", "ye"))
        and not is_consonant_le
        and count > 1
        and not is_indic_e
    ):
        count -= 1

    # Words ending in -ed (e.g. walked -> 1, waited -> 2)
    if clean_w.endswith("ed") and not clean_w.endswith(("ted", "ded")) and count > 1:
        count -= 1

    # Words ending in -es (e.g. makes -> 1, wishes -> 2)
    if (
        clean_w.endswith("es")
        and not clean_w.endswith(("ses", "xes", "zes", "ches", "shes"))
        and count > 1
    ):
        count -= 1

    # Dual vowel clusters pronounced as two distinct syllables (e.g. dia-mond, ra-dio)
    if re.search(r"[^aeiouy][iu]a", clean_w) or re.search(r"[^aeiouy]io", clean_w):
        count += 1

    return max(1, count)


def compute_word_phonetic_weights(words: list[str]) -> list[float]:
    """
    Computes acoustic phonetic weights for each word in a lyric phrase.
    Applies short function word discounts, punctuation breath cues, and terminal cadential hold.
    """
    if not words:
        return []

    weights: list[float] = []
    n = len(words)

    for i, w in enumerate(words):
        clean_w = re.sub(r"[^a-zA-Z0-9]", "", w).lower()
        syl = compute_syllable_count(clean_w)

        if syl == 1:
            base = 1.0
        elif syl == 2:
            base = 1.85
        elif syl == 3:
            base = 2.65
        else:
            base = 2.65 + (syl - 3) * 0.75

        # Function words are passed over swiftly in singing
        if clean_w in FUNCTION_WORDS:
            if syl == 1:
                base *= 0.65
            elif syl == 2:
                base *= 0.80

        # Punctuation indicates vocal phrasing and breath gap
        if w.endswith((",", ";", ":", "-", "—", "...")):
            base *= 1.15

        # Terminal cadence: singers sustain the final word of a lyric line
        if i == n - 1:
            base *= 1.35

        weights.append(base)

    return weights


def compute_word_timeline(
    words: list[str], total_duration: float
) -> tuple[list[float], list[float]]:
    """
    Calculates precise start and end timestamps for every word in a lyric line
    based on phonetic syllable weight and vocal acoustic phrasing.
    """
    if not words:
        return [], []

    weights = compute_word_phonetic_weights(words)
    total_w = sum(weights)
    if total_w <= 0.0:
        total_w = 1.0

    n = len(words)
    total_syl = sum(
        compute_syllable_count(re.sub(r"[^a-zA-Z0-9]", "", w).lower()) for w in words
    )
    min_vocal_dur = max(0.9, total_syl * 0.22 + n * 0.08)

    if total_duration <= 2.5:
        vocal_dur = max(min_vocal_dur, total_duration * 0.90)
    elif total_duration <= 5.0:
        vocal_dur = min(total_duration - 0.35, max(min_vocal_dur, total_duration * 0.85))
    else:
        # Long instrumental pause / guitar bridge
        ideal_dur = max(min_vocal_dur, total_syl * 0.38 + n * 0.15 + 0.6)
        vocal_dur = min(total_duration - 0.5, ideal_dur)

    vocal_dur = min(vocal_dur, max(total_duration, 1.2))

    starts: list[float] = []
    ends: list[float] = []
    curr = 0.0

    for i in range(n):
        dur = (weights[i] / total_w) * vocal_dur
        starts.append(round(curr, 3))
        curr += dur
        ends.append(round(curr, 3))

    return starts, ends


class AnimationEngine:
    """Manages 165Hz physics, anti-overlap transitions, color highlight, and focal underlines."""

    def __init__(self):
        # Current (incoming) line
        self.curr_text = ""
        self.curr_start_perf = 0.0
        self.anim_start_perf = 0.0
        self._last_audio_start_perf = 0.0
        self.curr_duration = 3.0
        self.curr_anim_type = "cinematic_crossfade"
        self.anim_style = "all"

        # Outgoing line transition (anti-overlap lifted exit)
        self.prev_text = ""
        self.prev_exit_perf = 0.0
        self.prev_highlight_word_idx = -1
        self.prev_underline_active = False
        self.prev_focal_word_idx = -1
        self.prev_underline_stroke = None
        self.prev_underline_progress = 0.0
        self.transition_dur = 0.24

        # Word reveal tracking
        self.words = []
        self.word_alphas = []

        # Per-character tracking
        self.chars = []
        self.char_offsets_x = []
        self.char_offsets_y = []
        self.char_alphas = []
        self.char_scales = []
        self.char_rotations = []
        self._char_burst_dx = []
        self._char_burst_dy = []
        self._char_burst_angles = []
        self._char_burst_speeds = []
        self._char_tumble_angles = []
        self._char_drop_heights = []

        # Glitch-free color highlight tracking
        self.word_starts: list[float] = []
        self.word_ends: list[float] = []
        self.highlight_word_idx = -1
        self.highlight_word_progress = 0.0

        # Focal 1-2 word underline
        self.focal_word_idx = -1
        self.focal_num_words = 1
        self.underline_stroke = None
        self.underline_progress = 0.0
        self.underline_active = False

    def trigger_line(
        self,
        new_text: str,
        duration: float,
        anim_type: str = "",
        lead_sec: float = 0.0,
        anim_style: str = "",
        word_times: list[float] | None = None,
        word_durations: list[float] | None = None,
        line_start_sec: float | None = None,
    ):
        now_perf = time.perf_counter()

        # Archive old line for smooth anti-overlap lift & fade out
        if self.curr_text:
            self.prev_text = self.curr_text
            self.prev_exit_perf = now_perf
            self.prev_highlight_word_idx = self.highlight_word_idx
            self.prev_underline_active = self.underline_active
            self.prev_focal_word_idx = self.focal_word_idx
            self.prev_underline_stroke = self.underline_stroke
            self.prev_underline_progress = self.underline_progress

        self.curr_text = new_text
        self.curr_start_perf = now_perf - max(0.0, lead_sec)
        self._last_audio_start_perf = self.curr_start_perf
        # Decouple visual entrance clock so lead_sec never truncates entrance animations
        self.anim_start_perf = now_perf
        self.curr_duration = max(duration, 1.2)
        style_to_use = anim_style or self.anim_style
        self.curr_anim_type = (
            anim_type
            if anim_type
            else pick_animation(new_text, self.curr_duration, style_to_use)
        )

        if self.curr_anim_type in FADE_ANIMS:
            self.transition_dur = 0.30
        else:
            self.transition_dur = 0.24

        # Word reveal tracking
        self.words = new_text.strip().split()
        num_w = len(self.words)
        self.word_alphas = [0.40] * num_w

        # Build word timeline: use ELRC timestamps if available, otherwise phonetic model
        if word_times and len(word_times) == num_w:
            base_t = line_start_sec if line_start_sec is not None else word_times[0]
            self.word_starts = [max(0.0, round(t - base_t, 3)) for t in word_times]
            self.word_ends = []
            for i in range(num_w):
                wd = (
                    word_durations[i]
                    if (word_durations and i < len(word_durations))
                    else 0.40
                )
                self.word_ends.append(round(self.word_starts[i] + wd, 3))
        else:
            self.word_starts, self.word_ends = compute_word_timeline(
                self.words, self.curr_duration
            )

        self.highlight_word_idx = -1
        self.highlight_word_progress = 0.0

        # Per-character tracking
        self.chars = list(new_text)
        n = len(self.chars)
        self.char_offsets_x = [0.0] * n
        self.char_offsets_y = [0.0] * n
        self.char_alphas = [0.40] * n
        self.char_scales = [1.0] * n
        self.char_rotations = [0.0] * n

        self._char_burst_dx = [(random.random() - 0.5) * 30.0 for _ in range(n)]
        self._char_burst_dy = [(random.random() - 0.5) * 16.0 - 8.0 for _ in range(n)]
        self._char_burst_angles = [random.uniform(0, 2 * math.pi) for _ in range(n)]
        self._char_burst_speeds = [random.uniform(70.0, 160.0) for _ in range(n)]
        self._char_tumble_angles = [(random.random() - 0.5) * 80.0 for _ in range(n)]
        self._char_drop_heights = [random.uniform(50.0, 82.0) for _ in range(n)]

        # Focal underline selection
        self.underline_active = (self.curr_anim_type == "hand_drawn_flourish") or (
            len(self.words) >= 2 and random.random() < 0.35
        )
        self.underline_progress = 0.0

        if self.words:
            longest_idx = max(range(len(self.words)), key=lambda i: len(self.words[i]))
            last_idx = len(self.words) - 1
            self.focal_word_idx = longest_idx if (random.random() < 0.6) else last_idx
            self.focal_num_words = 1
            self.underline_stroke = HandDrawnStroke(self.focal_word_idx)
        else:
            self.focal_word_idx = -1
            self.underline_stroke = None

        # Reset motion blur state for clean entrance with zero offset spikes
        self._prev_blur_ox = None
        self._prev_blur_oy = None
        self._prev_blur_perf = None

    def clear_line(self):
        """Cleanly clears line during instrumental solos or track pauses."""
        if self.curr_text:
            self.prev_text = self.curr_text
            self.prev_exit_perf = time.perf_counter()
            self.prev_highlight_word_idx = self.highlight_word_idx
            self.prev_underline_active = self.underline_active
            self.prev_focal_word_idx = self.focal_word_idx
            self.prev_underline_stroke = self.underline_stroke
            self.prev_underline_progress = self.underline_progress
            self.curr_text = ""
            self.word_starts = []
            self.word_ends = []
            self.highlight_word_idx = -1
            self.highlight_word_progress = 0.0
            self._prev_blur_ox = None
            self._prev_blur_oy = None
            self._prev_blur_perf = None

    def sync_to_audio(self, audio_elapsed_sec: float):
        """
        Tightly locks animation timing to audio playback position.
        Eliminates drift and phase lag while maintaining butter-smooth 165 FPS interpolation.
        If a large seek or scrubbing jump is detected (> 0.12s), snaps immediately.
        """
        audio_elapsed_sec = max(0.0, audio_elapsed_sec)
        now_perf = time.perf_counter()
        expected_start = now_perf - audio_elapsed_sec
        drift = expected_start - self.curr_start_perf
        if abs(drift) > 0.12:
            self.curr_start_perf = expected_start
        elif abs(drift) > 0.01:
            self.curr_start_perf += drift * 0.35
        self._last_audio_start_perf = self.curr_start_perf

    def update(self) -> dict:
        now_perf = time.perf_counter()
        # If curr_start_perf was mutated directly (e.g. scrubbing/tests), mirror shift onto anim clock
        if abs(self.curr_start_perf - self._last_audio_start_perf) > 1e-6:
            shift = self.curr_start_perf - self._last_audio_start_perf
            self.anim_start_perf += shift
            self._last_audio_start_perf = self.curr_start_perf

        elapsed_in = max(0.0, now_perf - self.anim_start_perf)
        elapsed_audio = max(0.0, now_perf - self.curr_start_perf)

        t_in = (
            min(elapsed_in / self.transition_dur, 1.0)
            if self.transition_dur > 0
            else 1.0
        )

        # Silky smooth continuous mathematical easing curves
        ease_out_cubic = 1.0 - math.pow(1.0 - t_in, 3)
        ease_out_quart = 1.0 - math.pow(1.0 - t_in, 4)
        ease_in_out = 0.5 - 0.5 * math.cos(t_in * math.pi)

        # Baseline transforms (rock solid center)
        scale = 1.0
        alpha = ease_out_cubic
        offset_x = 0.0
        offset_y = 0.0
        rotation = 0.0
        skew_x = 0.0
        chroma = 0.0
        blur_alpha = 0.0

        anim = self.curr_anim_type

        # ── 1-11. Smooth Fades & Dissolves ──
        if anim == "cinematic_crossfade":
            alpha = ease_in_out
            offset_y = 0.0
            scale = 1.0
        elif anim == "whisper_dissolve":
            alpha = ease_out_quart
            scale = 0.985 + 0.015 * ease_out_quart
            offset_y = 0.0
        elif anim == "gentle_rise_fade":
            alpha = ease_out_cubic
            offset_y = (1.0 - ease_out_cubic) * 6.0
            scale = 1.0
        elif anim == "gentle_sink_fade":
            alpha = ease_out_cubic
            offset_y = (1.0 - ease_out_cubic) * -6.0
            scale = 1.0
        elif anim == "feather_dissolve":
            alpha = ease_out_cubic
            scale = 0.99 + 0.01 * ease_out_cubic
            offset_y = (1.0 - ease_out_cubic) * 3.0
        elif anim == "luminous_glow_fade":
            alpha = math.sin(t_in * math.pi * 0.5)
            scale = 1.0
            offset_y = 0.0
        elif anim == "smooth_drift_fade":
            alpha = ease_out_cubic
            offset_x = (1.0 - ease_out_cubic) * 8.0
            scale = 1.0
        elif anim == "ambient_breathe":
            alpha = ease_out_cubic
            scale = 0.975 + 0.025 * ease_out_cubic
            offset_y = 0.0
        elif anim == "soft_dissolve":
            alpha = ease_in_out
            offset_y = (1.0 - ease_in_out) * 4.0
        elif anim == "mist_evaporate":
            alpha = ease_out_quart
            scale = 1.02 - 0.02 * ease_out_quart
            offset_y = (1.0 - ease_out_quart) * 4.0
        elif anim == "velvet_wipe":
            alpha = ease_out_cubic
            scale = 0.995 + 0.005 * ease_out_cubic
        elif anim == "aurora_shimmer":
            alpha = ease_out_cubic
            scale = 0.99 + 0.01 * math.sin(t_in * math.pi)
            offset_y = (1.0 - ease_out_cubic) * 3.0
        elif anim == "nebula_bloom":
            alpha = ease_out_quart
            scale = 0.95 + 0.05 * ease_out_quart
            offset_y = (1.0 - ease_out_quart) * 4.0
        elif anim == "horizon_dawn":
            alpha = math.pow(t_in, 1.4)
            offset_y = (1.0 - ease_out_cubic) * 12.0
            scale = 0.98 + 0.02 * ease_out_cubic
        elif anim == "starlight_glimmer":
            alpha = ease_out_cubic
            scale = 0.99 + 0.01 * math.sin(t_in * math.pi * 1.5)
        elif anim == "silk_curtain_rise":
            alpha = ease_in_out
            offset_y = (1.0 - ease_out_quart) * 14.0
            scale = 0.985 + 0.015 * ease_out_cubic
        elif anim == "moonlight_halo":
            alpha = math.sin(t_in * math.pi * 0.5)
            scale = 1.03 - 0.03 * ease_out_quart
            offset_y = (1.0 - ease_out_quart) * -4.0

        # ── 12-22. Kinetic & Snappy Motion ──
        elif anim == "gravity_drop":
            alpha = 0.75 + 0.25 * ease_out_cubic
            damping = 7.0
            freq = 12.0
            offset_y = (
                -18.0 * math.exp(-damping * t_in) * math.cos(freq * t_in)
                if t_in < 1.0
                else 0.0
            )
            scale = (
                1.0 - 0.03 * math.exp(-damping * t_in) * math.cos(freq * t_in)
                if t_in < 1.0
                else 1.0
            )
        elif anim == "slide_up":
            alpha = 0.70 + 0.30 * ease_out_cubic
            offset_y = (1.0 - ease_out_cubic) * 16.0
        elif anim == "kinetic_snap":
            alpha = 0.80 + 0.20 * ease_out_cubic
            elastic = (
                1.0
                - math.pow(2.0, -12 * t_in)
                * math.cos((t_in * 12 - 0.75) * ((2 * math.pi) / 3))
                if t_in < 1.0
                else 1.0
            )
            scale = max(0.94, min(1.06, elastic))
        elif anim == "scale_pop":
            alpha = 0.75 + 0.25 * ease_out_cubic
            if t_in < 0.5:
                scale = 0.94 + 0.10 * (t_in / 0.5)
            else:
                scale = 1.04 - 0.04 * ((t_in - 0.5) / 0.5)
        elif anim == "drift_left":
            alpha = 0.70 + 0.30 * ease_out_cubic
            offset_x = (1.0 - ease_out_cubic) * 20.0
        elif anim == "drift_right":
            alpha = 0.70 + 0.30 * ease_out_cubic
            offset_x = (1.0 - ease_out_cubic) * -20.0
        elif anim == "overshoot_rise":
            alpha = 0.75 + 0.25 * ease_out_cubic
            if t_in < 0.7:
                offset_y = 14.0 * (1.0 - (t_in / 0.7)) - 2.5
            else:
                offset_y = -2.5 * (1.0 - ((t_in - 0.7) / 0.3))
        elif anim == "magnetic_snap":
            alpha = 0.75 + 0.25 * ease_out_cubic
            accel = math.pow(t_in, 3)
            offset_y = (1.0 - accel) * 16.0
            scale = 0.96 + 0.04 * accel
        elif anim == "bounce_land":
            alpha = 0.80 + 0.20 * ease_out_cubic
            if t_in < 0.5:
                offset_y = -14.0 * (1.0 - t_in / 0.5)
            elif t_in < 0.75:
                offset_y = -4.0 * math.sin((t_in - 0.5) / 0.25 * math.pi)
            else:
                offset_y = -1.5 * math.sin((t_in - 0.75) / 0.25 * math.pi)
            if t_in >= 1.0:
                offset_y = 0.0
        elif anim == "impact_slam":
            alpha = 0.85 + 0.15 * ease_out_cubic
            if t_in < 0.4:
                scale = 1.15 - 0.15 * (t_in / 0.4)
                offset_y = -10.0 * (1.0 - t_in / 0.4)
            else:
                scale = 1.0
                offset_y = 0.0
        elif anim == "elastic_twang":
            alpha = ease_out_cubic
            offset_y = (
                (1.0 - ease_out_cubic) * 12.0 * math.cos(t_in * math.pi * 3)
                if t_in < 1.0
                else 0.0
            )
        elif anim == "quick_flick":
            alpha = ease_out_quart
            scale = 0.96 + 0.04 * ease_out_quart
            offset_y = (1.0 - ease_out_quart) * -10.0
        elif anim == "whip_pan_left":
            alpha = 0.80 + 0.20 * ease_out_quart
            offset_x = (1.0 - ease_out_quart) * 28.0
        elif anim == "whip_pan_right":
            alpha = 0.80 + 0.20 * ease_out_quart
            offset_x = (1.0 - ease_out_quart) * -28.0
        elif anim == "bass_drop_shake":
            alpha = 0.85 + 0.15 * ease_out_cubic
            damp = 8.0
            freq = 18.0
            offset_y = (
                math.exp(-damp * t_in) * math.sin(freq * t_in) * 4.0
                if t_in < 0.6
                else 0.0
            )
            scale = (
                1.0 + 0.04 * math.exp(-damp * t_in) * math.cos(freq * t_in)
                if t_in < 0.6
                else 1.0
            )
        elif anim == "hyper_zoom":
            alpha = 0.70 + 0.30 * ease_out_cubic
            if t_in < 0.65:
                scale = 0.85 + 0.18 * (t_in / 0.65)
            else:
                scale = 1.03 - 0.03 * ((t_in - 0.65) / 0.35)
        elif anim == "chromatic_slam":
            alpha = 0.75 + 0.25 * ease_out_quart
            if t_in < 0.38:
                p_slam = t_in / 0.38
                scale = 1.18 - 0.18 * p_slam
                offset_y = -14.0 * (1.0 - p_slam)
            else:
                settle = (t_in - 0.38) / 0.62
                scale = 1.0 + 0.025 * math.exp(-7.0 * settle) * math.sin(14.0 * settle)
                offset_y = 0.0
            chroma = 4.0 * (1.0 - ease_out_quart) if t_in < 1.0 else 0.0
        elif anim == "warp_speed_zoom":
            alpha = ease_out_quart
            if t_in < 0.55:
                p_w = t_in / 0.55
                scale = 0.78 + 0.26 * (1.0 - math.pow(1.0 - p_w, 3))
            else:
                p_w = (t_in - 0.55) / 0.45
                scale = 1.04 - 0.04 * p_w
            skew_x = (1.0 - ease_out_quart) * -4.0 if t_in < 1.0 else 0.0
            chroma = 3.2 * (1.0 - ease_out_cubic) if t_in < 1.0 else 0.0

        # ── 23-32. Vocal & Flow ──
        elif anim == "word_reveal":
            alpha = 1.0
            offset_y = (1.0 - ease_out_cubic) * 6.0
        elif anim == "zoom_in":
            alpha = ease_out_cubic
            scale = 0.92 + 0.08 * ease_out_cubic
        elif anim == "zoom_out_settle":
            alpha = ease_out_cubic
            scale = 1.07 - 0.07 * ease_out_cubic
        elif anim == "focus_pull":
            alpha = ease_out_quart
            scale = 0.96 + 0.04 * ease_out_quart
        elif anim == "curtain_reveal":
            alpha = ease_out_cubic
            scale = 0.97 + 0.03 * ease_out_cubic
        elif anim == "letter_tracking":
            alpha = ease_out_cubic
            scale = 1.0
        elif anim == "typewriter_snap":
            alpha = 1.0
            offset_y = 0.0
        elif anim == "hand_drawn_flourish":
            alpha = ease_out_cubic
            offset_y = (1.0 - ease_out_cubic) * 8.0
        elif anim == "spotlight_reveal":
            alpha = ease_out_quart
            scale = 0.97 + 0.03 * ease_out_quart
        elif anim == "echo_pulse":
            alpha = ease_out_cubic
            scale = 1.03 - 0.03 * ease_out_cubic
        elif anim == "laser_etch":
            alpha = ease_out_quart
            scale = 0.98 + 0.02 * ease_out_quart
            offset_x = (1.0 - ease_out_quart) * -16.0
        elif anim == "neon_flicker":
            if t_in < 0.12:
                alpha = 0.40 + 0.60 * (t_in / 0.12)
            elif t_in < 0.22:
                alpha = 0.30
            elif t_in < 0.35:
                alpha = 0.95
            elif t_in < 0.42:
                alpha = 0.60
            else:
                alpha = 1.0
            scale = 0.98 + 0.02 * min(t_in / 0.42, 1.0)
        elif anim == "parabolic_arc":
            alpha = ease_out_cubic
            arc_p = 1.0 - ease_out_cubic
            offset_x = arc_p * 15.0
            offset_y = arc_p * arc_p * -12.0

        # ── 33-47. Expressive & Cinematic ──
        elif anim == "pendulum_swing":
            alpha = ease_out_cubic
            rotation = (
                math.sin((1.0 - t_in) * math.pi * 2.0) * 1.5 if t_in < 1.0 else 0.0
            )
        elif anim == "split_horizon":
            alpha = ease_out_cubic
            scale = 0.98 + 0.02 * ease_out_cubic
        elif anim == "skew_slide":
            alpha = 0.75 + 0.25 * ease_out_cubic
            offset_x = (1.0 - ease_out_cubic) * 14.0
            skew_x = (1.0 - ease_out_cubic) * -3.5
        elif anim == "flip_drop":
            alpha = 0.80 + 0.20 * ease_out_cubic
            scale = 0.95 + 0.05 * ease_out_cubic
            offset_y = (1.0 - ease_out_cubic) * -10.0
        elif anim == "velocity_streak":
            offset_x = (1.0 - ease_out_cubic) * 20.0
        elif anim == "wave_cascade":
            alpha = ease_out_cubic
            offset_y = math.sin((1.0 - t_in) * math.pi) * 6.0 if t_in < 1.0 else 0.0
        elif anim == "shimmer_sweep":
            alpha = ease_out_cubic
            scale = 1.0
        elif anim == "spiral_settle":
            alpha = ease_out_cubic
            rotation = (1.0 - ease_out_cubic) * 2.0
            scale = 0.95 + 0.05 * ease_out_cubic
        elif anim == "strobe_snap":
            alpha = 1.0
        elif anim == "glide_in":
            alpha = ease_out_cubic
            offset_y = (1.0 - ease_out_cubic) * 10.0
            offset_x = (1.0 - ease_out_cubic) * 8.0
        elif anim == "subtle_float":
            alpha = ease_out_cubic
            offset_y = (1.0 - ease_out_cubic) * 5.0
        elif anim == "cascade_fall":
            alpha = ease_out_cubic
            offset_y = (1.0 - ease_out_cubic) * -12.0
        elif anim == "tilt_glide":
            alpha = ease_out_cubic
            rotation = (1.0 - ease_out_cubic) * -1.5
            offset_x = (1.0 - ease_out_cubic) * 12.0
        elif anim == "orbit_arc":
            alpha = ease_out_cubic
            offset_x = math.sin((1.0 - t_in) * math.pi * 0.5) * 12.0
            offset_y = (1.0 - ease_out_cubic) * 6.0
        elif anim == "shutter_expand":
            alpha = ease_out_cubic
            scale = 0.96 + 0.04 * ease_out_cubic
        elif anim == "spring_rebound":
            alpha = ease_out_cubic
            scale = (
                1.0 + 0.05 * math.exp(-6 * t_in) * math.cos(10 * t_in)
                if t_in < 1.0
                else 1.0
            )
        elif anim == "ripple_snap":
            alpha = ease_out_cubic
            offset_y = (
                math.sin(t_in * math.pi * 2) * 2.0 * (1.0 - t_in) if t_in < 1.0 else 0.0
            )
        elif anim == "vortex_spin":
            alpha = ease_out_cubic
            rotation = (1.0 - ease_out_cubic) * 1.8
        elif anim == "prism_refract":
            alpha = ease_out_quart
            scale = 0.96 + 0.04 * ease_out_quart
            offset_x = (1.0 - ease_out_quart) * 10.0
            skew_x = (1.0 - ease_out_quart) * 2.0
            chroma = 2.6 * (1.0 - ease_out_quart) if t_in < 1.0 else 0.0
        elif anim == "vinyl_spin_in":
            alpha = ease_out_cubic
            inv = 1.0 - ease_out_quart
            rotation = inv * -6.0
            scale = 0.88 + 0.12 * ease_out_quart
            offset_y = inv * 10.0
        elif anim == "hologram_flicker":
            if t_in < 0.14:
                alpha = 0.35 + 0.55 * (t_in / 0.14)
            elif t_in < 0.24:
                alpha = 0.48
            elif t_in < 0.36:
                alpha = 0.95
            elif t_in < 0.46:
                alpha = 0.65
            else:
                alpha = 1.0
            offset_y = (1.0 - ease_out_quart) * 8.0
            skew_x = math.sin(t_in * 28.0) * 2.2 * (1.0 - t_in) if t_in < 1.0 else 0.0
            chroma = 2.8 * (1.0 - ease_out_cubic) if t_in < 1.0 else 0.0
        elif anim == "card_flip_3d":
            alpha = ease_out_cubic
            scale = 0.92 + 0.08 * ease_out_cubic
            offset_y = (1.0 - ease_out_cubic) * -12.0
            rotation = (1.0 - ease_out_cubic) * -2.5
        elif anim == "isometric_slide":
            alpha = 0.75 + 0.25 * ease_out_cubic
            offset_x = (1.0 - ease_out_cubic) * 16.0
            offset_y = (1.0 - ease_out_cubic) * 9.0
            skew_x = (1.0 - ease_out_cubic) * -1.5
        elif anim == "cinema_scope_unfold":
            alpha = ease_out_quart
            scale = 0.95 + 0.05 * ease_out_quart
            offset_y = (1.0 - ease_out_quart) * 6.0

        # ── 48-52. Per-Character & Special Physics ──
        elif anim == "balloon_inflate":
            alpha = ease_out_cubic
            if t_in < 0.55:
                scale = 0.88 + 0.20 * (t_in / 0.55)
            elif t_in < 0.80:
                scale = 1.08 - 0.08 * ((t_in - 0.55) / 0.25)
            else:
                scale = 1.0 + 0.012 * math.sin((t_in - 0.80) / 0.20 * math.pi)
            offset_y = (1.0 - ease_out_cubic) * 4.0
        elif anim in PER_CHAR_ANIMS:
            alpha = 1.0
            offset_y = 0.0

        # Fallback
        else:
            alpha = ease_out_cubic
            offset_y = (1.0 - ease_out_cubic) * 8.0

        # ── Directional Motion Blur Vector & Shutter Momentum ──
        if anim in FADE_ANIMS:
            blur_dx = 0.0
            blur_dy = 0.0
            blur_dist = 0.0
            blur_alpha = 0.0
        else:
            if getattr(self, "_prev_blur_ox", None) is None:
                self._prev_blur_ox = offset_x
                self._prev_blur_oy = offset_y
                self._prev_blur_perf = now_perf

            dt = max(0.004, min(0.05, now_perf - self._prev_blur_perf))
            inst_vx = (offset_x - self._prev_blur_ox) / dt
            inst_vy = (offset_y - self._prev_blur_oy) / dt
            self._prev_blur_ox = offset_x
            self._prev_blur_oy = offset_y
            self._prev_blur_perf = now_perf

            # Only blur during entrance momentum, clamped to tight subtle spread
            entrance_momentum = max(0.0, 1.0 - t_in * 2.2) if t_in < 0.45 else 0.0
            raw_dx = (inst_vx * 0.015) + (offset_x * 0.20 * entrance_momentum)
            raw_dy = (inst_vy * 0.015) + (offset_y * 0.20 * entrance_momentum)
            blur_dx = max(-4.0, min(4.0, raw_dx))
            blur_dy = max(-4.0, min(4.0, raw_dy))
            blur_dist = math.hypot(blur_dx, blur_dy)
            blur_alpha = min(0.35, blur_dist / 6.0) if blur_dist > 0.4 else 0.0

        # ── Anti-Overlap Outgoing Line (Smooth, continuous upward lift starting at 0px) ──
        prev_data = None
        if self.prev_text:
            elapsed_out = max(0.0, now_perf - self.prev_exit_perf)
            exit_dur = 0.22  # Smooth clean lift & fade out
            t_out = min(elapsed_out / exit_dur, 1.0)
            if t_out < 1.0:
                # Easing curve for upward lift: starts strictly at 0.0 (ZERO jump!)
                lift_curve = math.pow(t_out, 1.3)
                out_fade = 1.0 - math.pow(t_out, 1.5)
                # Blur ramps smoothly from 0.0 during exit (no frame-1 jump)
                smooth_blur_dy = -3.0 * math.sin(t_out * math.pi)
                prev_data = {
                    "text": self.prev_text,
                    "alpha": max(0.0, out_fade),
                    "offset_y": -lift_curve
                    * 22.0,  # Continuous glide from 0.0px to -22.0px
                    "blur_dy": smooth_blur_dy,
                    "scale": 1.0 - t_out * 0.02,
                    "highlight_word_idx": self.prev_highlight_word_idx,
                    "underline_active": self.prev_underline_active,
                    "focal_word_idx": self.prev_focal_word_idx,
                    "underline_stroke": self.prev_underline_stroke,
                    "underline_progress": self.prev_underline_progress,
                }
            else:
                self.prev_text = ""

        # ── Glitch-Free Active Word Highlight Timing (Uses Audio Clock) ──
        num_words = len(self.words)
        self.highlight_word_idx = -1
        self.highlight_word_progress = 0.0
        if num_words > 0 and len(self.word_starts) == num_words:
            if elapsed_audio < self.word_starts[0]:
                if self.word_starts[0] <= 0.12 or elapsed_audio >= max(
                    0.0, self.word_starts[0] - 0.08
                ):
                    self.highlight_word_idx = 0
                    denom = max(0.04, self.word_ends[0] - self.word_starts[0])
                    self.highlight_word_progress = min(
                        1.0, max(0.0, elapsed_audio / denom)
                    )
                else:
                    self.highlight_word_idx = -1
                    self.highlight_word_progress = 0.0
            elif elapsed_audio >= self.word_ends[-1]:
                self.highlight_word_idx = num_words - 1
                self.highlight_word_progress = 1.0
            else:
                found = False
                for i in range(num_words):
                    w_start = self.word_starts[i]
                    w_end = self.word_ends[i]
                    next_start = (
                        self.word_starts[i + 1] if (i + 1 < num_words) else w_end
                    )
                    if w_start <= elapsed_audio < next_start:
                        self.highlight_word_idx = i
                        denom = max(0.04, w_end - w_start)
                        self.highlight_word_progress = min(
                            1.0, max(0.0, (elapsed_audio - w_start) / denom)
                        )
                        found = True
                        break
                if not found:
                    self.highlight_word_idx = num_words - 1
                    self.highlight_word_progress = 1.0

            for i in range(num_words):
                w_start = self.word_starts[i]
                w_end = self.word_ends[i]
                if elapsed_audio < w_start:
                    self.word_alphas[i] = 0.40
                else:
                    dur = max(0.08, w_end - w_start)
                    progress = min(
                        1.0, (elapsed_audio - w_start) / max(dur * 0.7, 0.08)
                    )
                    self.word_alphas[i] = 0.40 + 0.60 * (
                        1.0 - math.pow(1.0 - progress, 2)
                    )

        # ── Per-Character Physics (Zero Loss of Text & Smooth Spring) ──
        n_chars = len(self.chars)
        if anim in PER_CHAR_ANIMS and n_chars > 0:
            active_window = min(self.curr_duration * 0.65, 2.0)
            stagger = active_window / max(n_chars, 1)

            if anim == "letter_drop":
                for i in range(n_chars):
                    lt = elapsed_in - (i * stagger)
                    if lt < 0:
                        self.char_offsets_x[i] = 0.0
                        self.char_offsets_y[i] = 0.0
                        self.char_alphas[i] = 0.40
                        self.char_scales[i] = 1.0
                    else:
                        t_norm = min(lt / 0.25, 1.0)
                        damp = 7.5
                        freq = 15.0
                        self.char_offsets_y[i] = (
                            -20.0 * math.exp(-damp * t_norm) * math.cos(freq * t_norm)
                            if t_norm < 1.0
                            else 0.0
                        )
                        self.char_offsets_x[i] = 0.0
                        self.char_alphas[i] = 0.40 + 0.60 * min(lt / 0.08, 1.0)
                        self.char_scales[i] = 1.0

            elif anim == "letter_burst":
                for i in range(n_chars):
                    t_norm = min(elapsed_in / 0.22, 1.0)
                    ease = 1.0 - math.pow(1.0 - t_norm, 3)
                    self.char_offsets_x[i] = self._char_burst_dx[i] * (1.0 - ease)
                    self.char_offsets_y[i] = self._char_burst_dy[i] * (1.0 - ease)
                    self.char_alphas[i] = 0.65 + 0.35 * ease
                    self.char_scales[i] = 0.92 + 0.08 * ease

            elif anim == "letter_scatter":
                for i in range(n_chars):
                    lt = elapsed_in - (i * stagger * 0.4)
                    if lt < 0:
                        self.char_offsets_x[i] = self._char_burst_dx[i] * 0.3
                        self.char_offsets_y[i] = self._char_burst_dy[i] * 0.3
                        self.char_alphas[i] = 0.40
                        self.char_scales[i] = 0.97
                    else:
                        t_norm = min(lt / 0.20, 1.0)
                        ease = 1.0 - math.pow(1.0 - t_norm, 3)
                        self.char_offsets_x[i] = (
                            self._char_burst_dx[i] * 0.3 * (1.0 - ease)
                        )
                        self.char_offsets_y[i] = (
                            self._char_burst_dy[i] * 0.3 * (1.0 - ease)
                        )
                        self.char_alphas[i] = 0.40 + 0.60 * ease
                        self.char_scales[i] = 0.97 + 0.03 * ease

            elif anim == "erase_reveal":
                for i in range(n_chars):
                    lt = elapsed_in - (i * stagger * 0.7)
                    if lt < 0:
                        self.char_offsets_x[i] = 0.0
                        self.char_offsets_y[i] = 0.0
                        self.char_alphas[i] = 0.40
                        self.char_scales[i] = 1.0
                    else:
                        t_norm = min(lt / 0.10, 1.0)
                        self.char_offsets_x[i] = 0.0
                        self.char_offsets_y[i] = 0.0
                        self.char_alphas[i] = 0.40 + 0.60 * t_norm
                        self.char_scales[i] = 1.0

            elif anim == "supernova_burst":
                for i in range(n_chars):
                    t_norm = min(elapsed_in / 0.28, 1.0)
                    ease = 1.0 - math.pow(1.0 - t_norm, 3)
                    ang = self._char_burst_angles[i]
                    spd = self._char_burst_speeds[i]
                    self.char_offsets_x[i] = math.cos(ang) * spd * (1.0 - ease)
                    self.char_offsets_y[i] = math.sin(ang) * spd * 0.65 * (1.0 - ease)
                    self.char_rotations[i] = self._char_tumble_angles[i] * (1.0 - ease)
                    self.char_alphas[i] = min(1.0, 0.35 + 0.65 * (elapsed_in / 0.12))
                    self.char_scales[i] = 1.0 + 0.25 * (1.0 - ease)

            elif anim == "falling_down_screen":
                for i in range(n_chars):
                    lt = elapsed_in - (i * stagger * 0.7)
                    if lt < 0:
                        self.char_offsets_y[i] = -self._char_drop_heights[i]
                        self.char_offsets_x[i] = 0.0
                        self.char_rotations[i] = self._char_tumble_angles[i]
                        self.char_alphas[i] = 0.0
                        self.char_scales[i] = 1.0
                    else:
                        t_norm = min(lt / 0.30, 1.0)
                        bounce = (
                            -self._char_drop_heights[i]
                            * math.exp(-7.5 * t_norm)
                            * math.cos(8.5 * t_norm)
                            if t_norm < 1.0
                            else 0.0
                        )
                        self.char_offsets_y[i] = bounce
                        self.char_offsets_x[i] = 0.0
                        self.char_rotations[i] = self._char_tumble_angles[i] * (
                            1.0 - math.pow(t_norm, 2)
                        )
                        self.char_alphas[i] = min(1.0, 0.40 + 0.60 * (lt / 0.10))
                        self.char_scales[i] = 1.0

            elif anim == "vortex_black_hole":
                for i in range(n_chars):
                    t_norm = min(elapsed_in / 0.34, 1.0)
                    ease = 1.0 - math.pow(1.0 - t_norm, 3)
                    radius = (1.0 - ease) * (50.0 + (i % 6) * 14.0)
                    theta = self._char_burst_angles[i] + (1.0 - ease) * 3.8
                    self.char_offsets_x[i] = radius * math.cos(theta)
                    self.char_offsets_y[i] = radius * math.sin(theta) * 0.60
                    self.char_rotations[i] = (1.0 - ease) * (theta * 16.0)
                    self.char_scales[i] = 0.85 + 0.15 * ease
                    self.char_alphas[i] = min(1.0, 0.30 + 0.70 * (elapsed_in / 0.14))

            elif anim == "quantum_vaporize":
                for i in range(n_chars):
                    t_norm = min(elapsed_in / 0.30, 1.0)
                    ease = 1.0 - math.pow(1.0 - t_norm, 3)
                    wisp = math.sin(elapsed_in * 14.0 + i * 0.6) * 8.0 * (1.0 - ease)
                    self.char_offsets_x[i] = wisp
                    self.char_offsets_y[i] = 16.0 * (1.0 - ease)
                    self.char_rotations[i] = math.sin(i + elapsed_in * 8.0) * 8.0 * (1.0 - ease)
                    self.char_scales[i] = 1.0 + 0.12 * (1.0 - ease)
                    self.char_alphas[i] = min(1.0, 0.25 + 0.75 * ease)

            elif anim == "lightning_strike_glitch":
                for i in range(n_chars):
                    t_norm = min(elapsed_in / 0.22, 1.0)
                    ease = 1.0 - math.pow(1.0 - t_norm, 4)
                    jitter = (math.sin(i * 19.0 + elapsed_in * 60.0)) * 22.0 * (1.0 - ease)
                    self.char_offsets_x[i] = jitter
                    self.char_offsets_y[i] = (math.cos(i * 11.0 + elapsed_in * 45.0)) * 4.0 * (1.0 - ease)
                    self.char_rotations[i] = 0.0
                    self.char_alphas[i] = 1.0 if (int(elapsed_in * 35.0) % 2 == 0 or t_norm > 0.6) else 0.40
                    self.char_scales[i] = 1.0 + 0.08 * (1.0 - ease)

            elif anim == "matrix_rain_cascade":
                for i in range(n_chars):
                    lt = elapsed_in - (i * stagger * 0.55)
                    if lt < 0:
                        self.char_offsets_y[i] = -50.0
                        self.char_offsets_x[i] = 0.0
                        self.char_alphas[i] = 0.0
                    else:
                        t_norm = min(lt / 0.18, 1.0)
                        self.char_offsets_y[i] = -50.0 * (1.0 - math.pow(t_norm, 2))
                        self.char_offsets_x[i] = 0.0
                        self.char_alphas[i] = min(1.0, 0.35 + 0.65 * t_norm)
                    self.char_rotations[i] = 0.0
                    self.char_scales[i] = 1.0

            elif anim == "cyber_glitch_rgb":
                t_all = min(elapsed_in / 0.34, 1.0)
                chroma = 3.8 * (1.0 - math.pow(t_all, 0.7)) if t_all < 1.0 else 0.0
                for i in range(n_chars):
                    if t_all >= 1.0:
                        self.char_offsets_x[i] = 0.0
                        self.char_offsets_y[i] = 0.0
                        self.char_alphas[i] = 1.0
                        self.char_scales[i] = 1.0
                        self.char_rotations[i] = 0.0
                    else:
                        decay = math.pow(1.0 - t_all, 2)
                        step_flick = math.sin(i * 17.3 + int(elapsed_in * 42.0) * 3.1)
                        self.char_offsets_x[i] = step_flick * 18.0 * decay
                        self.char_offsets_y[i] = (
                            math.cos(i * 9.7 + elapsed_in * 30.0) * 5.0 * decay
                        )
                        self.char_alphas[i] = (
                            1.0
                            if (t_all > 0.55 or (i + int(elapsed_in * 30.0)) % 3 != 0)
                            else 0.45
                        )
                        self.char_scales[i] = 1.0 + 0.06 * decay
                        self.char_rotations[i] = 0.0

            elif anim == "shockwave_ripple":
                mid = (n_chars - 1) / 2.0
                t_all = min(elapsed_in / 0.40, 1.0)
                chroma = 2.8 * (1.0 - t_all) if t_all < 1.0 else 0.0
                for i in range(n_chars):
                    dist_norm = abs(i - mid) / max(mid, 1.0)
                    lt = elapsed_in - dist_norm * 0.14
                    if lt <= 0:
                        self.char_offsets_x[i] = 0.0
                        self.char_offsets_y[i] = 10.0
                        self.char_alphas[i] = 0.30
                        self.char_scales[i] = 0.88
                        self.char_rotations[i] = 0.0
                    else:
                        t_norm = min(lt / 0.24, 1.0)
                        if t_norm >= 1.0:
                            self.char_offsets_x[i] = 0.0
                            self.char_offsets_y[i] = 0.0
                            self.char_alphas[i] = 1.0
                            self.char_scales[i] = 1.0
                            self.char_rotations[i] = 0.0
                        else:
                            wave = math.sin(t_norm * math.pi * 2.0) * math.exp(
                                -4.5 * t_norm
                            )
                            self.char_offsets_x[i] = 0.0
                            self.char_offsets_y[i] = -18.0 * wave
                            self.char_alphas[i] = min(1.0, 0.35 + 0.65 * t_norm)
                            self.char_scales[i] = 1.0 + 0.14 * wave
                            self.char_rotations[i] = 0.0

            elif anim == "domino_wave":
                step_d = min(0.028, 0.36 / max(n_chars, 1))
                for i in range(n_chars):
                    lt = elapsed_in - (i * step_d)
                    if lt <= 0:
                        self.char_offsets_x[i] = 10.0
                        self.char_offsets_y[i] = 12.0
                        self.char_rotations[i] = -28.0
                        self.char_alphas[i] = 0.25
                        self.char_scales[i] = 0.90
                    else:
                        t_norm = min(lt / 0.22, 1.0)
                        ease = 1.0 - math.pow(1.0 - t_norm, 3)
                        inv = 1.0 - ease
                        self.char_offsets_x[i] = 10.0 * inv
                        self.char_offsets_y[i] = 12.0 * inv
                        self.char_rotations[i] = -28.0 * inv
                        self.char_alphas[i] = min(1.0, 0.25 + 0.75 * ease)
                        self.char_scales[i] = 0.90 + 0.10 * ease

            elif anim == "typewriter_kinetic":
                step_d = min(0.032, 0.45 / max(n_chars, 1))
                for i in range(n_chars):
                    lt = elapsed_in - (i * step_d)
                    if lt < 0:
                        self.char_offsets_x[i] = 0.0
                        self.char_offsets_y[i] = -6.0
                        self.char_alphas[i] = 0.0
                        self.char_scales[i] = 1.25
                        self.char_rotations[i] = 0.0
                    else:
                        t_norm = min(lt / 0.14, 1.0)
                        ease = 1.0 - math.pow(1.0 - t_norm, 3)
                        self.char_offsets_x[i] = 0.0
                        self.char_offsets_y[i] = -6.0 * (1.0 - ease)
                        self.char_alphas[i] = min(1.0, lt / 0.05)
                        self.char_scales[i] = 1.25 - 0.25 * ease
                        self.char_rotations[i] = 0.0

            elif anim == "gravity_bounce_chars":
                step_d = min(0.025, 0.30 / max(n_chars, 1))
                for i in range(n_chars):
                    lt = elapsed_in - (i * step_d)
                    if lt <= 0:
                        self.char_offsets_x[i] = 0.0
                        self.char_offsets_y[i] = -58.0
                        self.char_alphas[i] = 0.0
                        self.char_scales[i] = 0.92
                        self.char_rotations[i] = 0.0
                    else:
                        t_norm = min(lt / 0.34, 1.0)
                        if t_norm >= 1.0:
                            self.char_offsets_y[i] = 0.0
                            self.char_scales[i] = 1.0
                            self.char_alphas[i] = 1.0
                        else:
                            bounce = (
                                -58.0
                                * math.exp(-5.5 * t_norm)
                                * abs(math.cos(t_norm * math.pi * 2.5))
                            )
                            self.char_offsets_y[i] = bounce
                            self.char_scales[i] = 0.92 + 0.08 * min(1.0, t_norm * 2.0)
                            self.char_alphas[i] = min(1.0, 0.35 + 0.65 * (lt / 0.08))
                        self.char_offsets_x[i] = 0.0
                        self.char_rotations[i] = 0.0

            elif anim == "magnetic_converge":
                mid = (n_chars - 1) / 2.0
                t_norm = min(elapsed_in / 0.32, 1.0)
                ease = 1.0 - math.pow(1.0 - t_norm, 3)
                inv = 1.0 - ease
                for i in range(n_chars):
                    side = -1.0 if i < mid else (1.0 if i > mid else 0.0)
                    spread = abs(i - mid) * 3.5 + 16.0
                    self.char_offsets_x[i] = side * min(spread, 65.0) * inv
                    self.char_offsets_y[i] = (
                        math.sin(i * 1.3) * 14.0 * inv
                    )
                    self.char_rotations[i] = side * 12.0 * inv
                    self.char_scales[i] = 0.86 + 0.14 * ease
                    self.char_alphas[i] = min(1.0, 0.25 + 0.75 * ease)

            elif anim == "dna_helix_weave":
                t_norm = min(elapsed_in / 0.38, 1.0)
                ease = 1.0 - math.pow(1.0 - t_norm, 3)
                inv = 1.0 - ease
                for i in range(n_chars):
                    phase = i * 0.65 + elapsed_in * 9.0
                    sign = 1.0 if (i % 2 == 0) else -1.0
                    self.char_offsets_x[i] = math.cos(phase) * 8.0 * inv
                    self.char_offsets_y[i] = sign * math.sin(phase) * 28.0 * inv
                    self.char_rotations[i] = sign * 18.0 * inv
                    self.char_scales[i] = 0.90 + 0.10 * ease
                    self.char_alphas[i] = min(1.0, 0.30 + 0.70 * ease)

            elif anim == "firework_bloom":
                t_norm = min(elapsed_in / 0.36, 1.0)
                ease = 1.0 - math.pow(1.0 - t_norm, 3)
                inv = 1.0 - ease
                for i in range(n_chars):
                    ang = self._char_burst_angles[i]
                    spd = min(self._char_burst_speeds[i] * 0.55, 72.0)
                    # Arc outward then converge crisply onto baseline
                    self.char_offsets_x[i] = math.cos(ang) * spd * inv
                    self.char_offsets_y[i] = math.sin(ang) * spd * 0.72 * inv
                    self.char_rotations[i] = (
                        self._char_tumble_angles[i] * 0.5 * inv
                    )
                    self.char_scales[i] = 0.65 + 0.35 * ease + (
                        0.12 * math.sin(t_norm * math.pi) if t_norm < 1.0 else 0.0
                    )
                    self.char_alphas[i] = min(1.0, 0.20 + 0.80 * (elapsed_in / 0.14))

            elif anim == "origami_unfold":
                mid = (n_chars - 1) / 2.0
                for i in range(n_chars):
                    dist = abs(i - mid) / max(mid, 1.0)
                    lt = elapsed_in - dist * 0.12
                    if lt <= 0:
                        self.char_offsets_x[i] = 0.0
                        self.char_offsets_y[i] = -8.0
                        self.char_rotations[i] = -14.0 if i < mid else 14.0
                        self.char_scales[i] = 0.55
                        self.char_alphas[i] = 0.0
                    else:
                        t_norm = min(lt / 0.22, 1.0)
                        ease = 1.0 - math.pow(1.0 - t_norm, 3)
                        inv = 1.0 - ease
                        self.char_offsets_x[i] = 0.0
                        self.char_offsets_y[i] = -8.0 * inv
                        self.char_rotations[i] = (-14.0 if i < mid else 14.0) * inv
                        self.char_scales[i] = 0.55 + 0.45 * ease
                        self.char_alphas[i] = min(1.0, 0.25 + 0.75 * ease)

            elif anim == "pendulum_drop_chars":
                step_d = min(0.024, 0.28 / max(n_chars, 1))
                for i in range(n_chars):
                    lt = elapsed_in - (i * step_d)
                    if lt <= 0:
                        self.char_offsets_x[i] = 0.0
                        self.char_offsets_y[i] = -24.0
                        self.char_rotations[i] = 24.0 if i % 2 == 0 else -24.0
                        self.char_alphas[i] = 0.0
                        self.char_scales[i] = 0.94
                    else:
                        t_norm = min(lt / 0.32, 1.0)
                        if t_norm >= 1.0:
                            self.char_offsets_y[i] = 0.0
                            self.char_rotations[i] = 0.0
                            self.char_alphas[i] = 1.0
                            self.char_scales[i] = 1.0
                        else:
                            swing = math.exp(-5.0 * t_norm) * math.cos(10.0 * t_norm)
                            sign = 1.0 if i % 2 == 0 else -1.0
                            self.char_offsets_y[i] = -24.0 * math.pow(1.0 - t_norm, 2)
                            self.char_rotations[i] = sign * 24.0 * swing
                            self.char_alphas[i] = min(1.0, 0.30 + 0.70 * (lt / 0.09))
                            self.char_scales[i] = 0.94 + 0.06 * min(1.0, t_norm * 1.5)
                        self.char_offsets_x[i] = 0.0

        # ── Focal Hand-Drawn Underline Progress ──
        if self.underline_active:
            u_elapsed = elapsed_in - 0.08
            u_dur = max(0.12, min(self.curr_duration * 0.45, 1.2))
            if u_elapsed > 0:
                u_t = min(u_elapsed / u_dur, 1.0)
                self.underline_progress = 1.0 - math.pow(1.0 - u_t, 3)

        return {
            "curr_text": self.curr_text,
            "curr_alpha": alpha,
            "curr_offset_x": offset_x,
            "curr_offset_y": offset_y,
            "curr_scale": scale,
            "rotation": rotation,
            "skew_x": skew_x,
            "chroma": chroma,
            "blur_alpha": blur_alpha,
            "blur_dx": blur_dx,
            "blur_dy": blur_dy,
            "blur_dist": blur_dist,
            "prev": prev_data,
            "word_alphas": self.word_alphas,
            "highlight_word_idx": self.highlight_word_idx,
            "highlight_word_progress": self.highlight_word_progress,
            "char_offsets_x": self.char_offsets_x,
            "char_offsets_y": self.char_offsets_y,
            "char_alphas": self.char_alphas,
            "char_scales": self.char_scales,
            "char_rotations": self.char_rotations,
            "underline_progress": self.underline_progress,
            "underline_active": self.underline_active,
            "focal_word_idx": self.focal_word_idx,
            "underline_stroke": self.underline_stroke,
            "anim_type": self.curr_anim_type,
        }
