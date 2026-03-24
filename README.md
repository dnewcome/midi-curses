# Curses MIDI Sequencer

A terminal-based MIDI pattern sequencer with visual grid editing and looping playback.

## Features

- **Visual Pattern Grid**: See your patterns displayed graphically in the terminal
- **16-step Sequencing**: Standard 16-step pattern (easily expandable)
- **16 Notes**: Chromatic range from C3 to D#4
- **Looping Playback**: Continuous pattern looping
- **Adjustable BPM**: Control tempo from 40-300 BPM
- **MIDI Output**: Sends real MIDI notes to your DAW or synthesizer
- **Interactive Editing**: Edit patterns in real-time while playing

## Installation

1. Install Python dependencies:

```bash
pip install mido python-rtmidi --break-system-packages
```

2. Make the script executable:

```bash
chmod +x midi_sequencer.py
```

## Usage

Run the sequencer:

```bash
python3 midi_sequencer.py
```

### Controls

| Key | Action |
|-----|--------|
| **Arrow Keys** | Move cursor around the grid |
| **SPACE** | Toggle note on/off at cursor position |
| **ENTER** | Start/Stop playback |
| **+/-** | Increase/Decrease BPM (±5) |
| **C** | Clear entire pattern |
| **Q** | Quit |

### Interface Layout

```
                    MIDI SEQUENCER
                    
     C4  ·  ·  ·  █  ·  ·  ·  █  ·  ·  ·  █  ·  ·  ·  ·
     B3  ·  ·  █  ·  ·  ·  █  ·  ·  ·  █  ·  ·  ·  ·  ·
     A#3 ·  █  ·  ·  ·  █  ·  ·  ·  █  ·  ·  ·  ·  ·  ·
     A3  █  ·  ·  ·  █  ·  ·  ·  █  ·  ·  ·  ·  ·  ·  ·
     ...

BPM: 120       PLAYING        MIDI: Connected

SPACE:Toggle  ENTER:Play/Stop  +/-:BPM  C:Clear  Q:Quit
```

- **·** = Empty step
- **█** = Active note
- Cursor position is highlighted
- Current playback step is shown in yellow

## MIDI Setup

### Linux

The sequencer will automatically create a virtual MIDI port called "Sequencer Output". Connect it to your software synthesizer using:

- **QjackCtl** (for JACK)
- **aconnect** command line tool
- Your DAW's MIDI routing

Example with aconnect:
```bash
# List available MIDI ports
aconnect -l

# Connect sequencer to synth (replace X:Y with actual port numbers)
aconnect 128:0 129:0
```

### macOS

Install the RtMidi backend:
```bash
brew install rtmidi
pip install python-rtmidi --break-system-packages
```

The sequencer will show available MIDI outputs. Connect to built-in synth or your DAW.

### Windows

Install:
```bash
pip install python-rtmidi --break-system-packages
```

The sequencer will detect your MIDI devices automatically.

## Customization

You can easily modify the code to:

- **Change step count**: Edit `Pattern(steps=16)` to use 32, 64, or any number of steps
- **Change note range**: Modify `BASE_OCTAVE` and `NOTE_COUNT` variables
- **Add velocity control**: The code supports velocity (currently fixed at 100)
- **Add multiple patterns**: Extend the Pattern class for pattern switching
- **Add effects**: Implement swing, gate length, or other sequencer features

## Example Pattern

Try creating a simple beat:

1. Start the sequencer
2. Move to the kick drum note (lowest note)
3. Press SPACE on steps 0, 4, 8, 12 (quarter notes)
4. Move up a few notes for a snare sound
5. Press SPACE on steps 4, 12 (backbeat)
6. Press ENTER to play
7. Use +/- to adjust tempo

## Troubleshooting

**No MIDI output detected:**
- Make sure `python-rtmidi` is installed correctly
- On Linux, you may need to start JACK or ALSA
- The sequencer will still run but won't produce sound

**Terminal too small:**
- Resize your terminal to at least 80x25 characters
- The grid will adapt to available space

**Notes not playing:**
- Check MIDI connections with `aconnect -l` (Linux)
- Ensure a software synthesizer is running and connected
- Verify MIDI routing in your DAW

## Dependencies

- Python 3.6+
- `mido` - MIDI message handling
- `python-rtmidi` - Real-time MIDI I/O
- `curses` - Terminal UI (built-in on Unix systems)

## License

Free to use and modify. Build something awesome!
