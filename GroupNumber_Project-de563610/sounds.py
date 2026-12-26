"""
sounds.py
---------
Bonus: every sound in the game, generated in code instead of loaded from files.

A tone is a list of numbers called a waveform. pygame.mixer accepts raw 16-bit
samples, so the music loop and the sound effects below are built with math.sin()
when the game starts. Nothing is downloaded and there are no .wav files in the
project.

The sound bank is a dictionary returned by init_sounds():

    "music"           a loop of about three seconds, played again and again
    "music_channel"   the mixer channel the loop plays on
    "collect", "hit", "level", "over", "start", "warning", "pause", "menu"
                      the eight short effects
    "muted"           True while the player has switched the sound off with M

If the computer has no sound card (for example a headless test machine) the
mixer fails, init_sounds() returns {} and play() does nothing. The game still
runs normally, just silently.
"""

import array
import math

import pygame

import settings as s

SAMPLE_RATE = 22050         # the rate we ask the sound card for

# The rate the card actually gave us. It is almost always SAMPLE_RATE, but a
# card is allowed to say no, and a waveform built at the wrong rate would play
# too fast or too slow, so every waveform below is built with _rate.
_rate = SAMPLE_RATE


def _set_rate(rate):
    """Remember the real sample rate of the sound card."""
    global _rate
    _rate = rate


# The pitches used by the tunes below, in Hz. A small table keeps the note names
# readable instead of writing 440.00 in the middle of the music.
C4 = 261.63
D4 = 293.66
E4 = 329.63
G4 = 392.00
A4 = 440.00
A2 = 110.00
F2 = 87.31
C3 = 130.81
G2 = 98.00


# ---------------------------------------------------------------------------
# Building the waveforms
# ---------------------------------------------------------------------------
def _tone_samples(frequency, milliseconds, volume=0.35, second_frequency=None,
                  fade_in_ms=8, harmonics=(1.0, 0.30)):
    """Build one beep as a list of float samples, one value per frame.

    frequency           starting pitch in Hz
    milliseconds        length of the beep
    volume              0.0 to 1.0
    second_frequency    if given, the pitch slides from frequency to it
    fade_in_ms          a very short attack, so the beep does not click
    harmonics           the strength of the 1st, 2nd, ... harmonic. A little of
                        the second harmonic makes the tone sound like a small
                        instrument instead of a plain test beep.
    """
    frames = int(_rate * milliseconds / 1000)
    attack = max(1, int(_rate * fade_in_ms / 1000))
    samples = []
    for i in range(frames):
        progress = i / frames
        # The pitch can slide from the first frequency to the second one.
        if second_frequency is None:
            freq = frequency
        else:
            freq = frequency + (second_frequency - frequency) * progress
        phase = 2.0 * math.pi * freq * i / _rate
        value = 0.0
        for k, strength in enumerate(harmonics, start=1):
            value += strength * math.sin(phase * k)
        # Envelope: fade in quickly, then fade out towards the end.
        envelope = 1.0 - progress
        if i < attack:
            envelope *= i / attack
        samples.append(value * volume * envelope)
    return samples


def _silence(milliseconds):
    """A gap of quiet samples, used to put space between two beeps."""
    return [0.0] * int(_rate * milliseconds / 1000)


def _make_sound(samples):
    """Turn a list of float samples into a pygame Sound (stereo, 16 bit)."""
    data = array.array("h")
    for value in samples:
        # Clip first: a value outside -1..1 would break the conversion.
        packed = int(max(-1.0, min(1.0, value)) * 32767)
        data.append(packed)   # left channel
        data.append(packed)   # right channel
    return pygame.mixer.Sound(buffer=data.tobytes())


def _make_music():
    """Build the background loop: a melody over a slow bass line.

    Sixteen melody notes of 190 ms each make a loop of about three seconds. The
    bass holds one low note under every four melody notes, which is what gives
    the loop a little movement instead of one flat tone. The two voices are
    added sample by sample and the sum becomes one Sound.
    """
    step_ms = 190
    step_frames = int(_rate * step_ms / 1000)
    melody = [A4, E4, C4, E4, G4, E4, C4, D4,
              A4, E4, C4, E4, G4, A4, G4, E4]
    bass = [A2, F2, C3, G2]

    total = [0.0] * (len(melody) * step_frames)

    for index, frequency in enumerate(melody):
        note = _tone_samples(frequency, step_ms, volume=0.16, fade_in_ms=6)
        start = index * step_frames
        for i, value in enumerate(note):
            total[start + i] += value

    # Four steps as an exact number of frames, so the bass notes line up with
    # the melody instead of drifting by a frame or two.
    bass_ms = step_frames * 4 * 1000.0 / _rate
    for index, frequency in enumerate(bass):
        note = _tone_samples(frequency, bass_ms, volume=0.20, fade_in_ms=12,
                             harmonics=(1.0, 0.15))
        start = index * step_frames * 4
        for i, value in enumerate(note):
            if start + i < len(total):
                total[start + i] += value

    return _make_sound(total)


def init_sounds():
    """Create the music and the sound effects. Returns {} when there is no audio device."""
    sounds = {}
    try:
        # pygame.init() may already have opened the mixer at 44100 Hz, so close
        # it and ask for our own settings.
        pygame.mixer.quit()
        pygame.mixer.init(frequency=SAMPLE_RATE, size=-16, channels=2, buffer=512)
        # The card decides the real rate, so build the waveforms at that rate.
        _set_rate(pygame.mixer.get_init()[0])
        # Channel 0 belongs to the music and is reserved, so a sound effect can
        # never take it over and cut the music off.
        pygame.mixer.set_num_channels(12)
        pygame.mixer.set_reserved(1)
        sounds["music_channel"] = pygame.mixer.Channel(0)
        sounds["music"] = _make_music()

        # --- the eight effects, shortest first ---------------------------
        sounds["menu"] = _make_sound(_tone_samples(700, 60, 0.22, 900))
        sounds["collect"] = _make_sound(_tone_samples(880, 90, 0.30, 1320))
        sounds["pause"] = _make_sound(_tone_samples(520, 80, 0.24, 380))
        sounds["warning"] = _make_sound(
            _tone_samples(320, 110, 0.30, 240) + _silence(70)
            + _tone_samples(320, 110, 0.30, 240))
        sounds["level"] = _make_sound(_tone_samples(660, 150, 0.28, 990))
        sounds["hit"] = _make_sound(_tone_samples(220, 220, 0.35, 90))
        sounds["start"] = _make_sound(
            _tone_samples(C4, 70, 0.26) + _tone_samples(E4, 70, 0.26)
            + _tone_samples(G4, 140, 0.26))
        sounds["over"] = _make_sound(_tone_samples(330, 500, 0.32, 110))
        sounds["muted"] = False
    except pygame.error:
        # No audio device: the game carries on silently.
        sounds = {}
    return sounds


# ---------------------------------------------------------------------------
# Using the bank (called from main.py)
# ---------------------------------------------------------------------------
def start_music(bank):
    """Start the background loop. It repeats until stop_music() is called."""
    channel = bank.get("music_channel")
    music = bank.get("music")
    if channel is None or music is None:
        return
    channel.set_volume(0.0 if bank.get("muted") else s.MUSIC_VOLUME)
    channel.stop()                  # cancel a fade-out left over from game over
    channel.play(music, loops=-1)


def stop_music(bank):
    """Fade the background loop out (used on game over)."""
    channel = bank.get("music_channel")
    if channel is not None:
        channel.fadeout(400)


def toggle_mute(bank):
    """Switch all the sound off, or back on. Returns the new muted state."""
    if not bank:
        return False
    bank["muted"] = not bank.get("muted", False)
    channel = bank.get("music_channel")
    if channel is not None:
        channel.set_volume(0.0 if bank["muted"] else s.MUSIC_VOLUME)
    return bank["muted"]


def play(bank, name):
    """Play one named sound if it exists. Never raises an error."""
    if not bank or bank.get("muted"):
        return
    sound = bank.get(name)
    if sound is not None:
        try:
            sound.play()
        except pygame.error:
            pass
