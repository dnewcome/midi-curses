#!/usr/bin/env python3
"""
Curses-based MIDI Pattern Sequencer
A terminal-based MIDI sequencer with visual pattern editing and looping playback
"""

import curses
import time
import threading
from collections import defaultdict

try:
    import mido
    from mido import Message
except ImportError:
    mido = None

# Note mapping (C4 = middle C = MIDI 60)
NOTE_NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
BASE_OCTAVE = 3
NOTE_COUNT = 16  # Number of different notes to display

# Generate note list (16 notes starting from C3)
NOTES = []
for i in range(NOTE_COUNT):
    octave = BASE_OCTAVE + (i // 12)
    note_name = NOTE_NAMES[i % 12]
    midi_note = 48 + i  # Start from C3 (MIDI 48)
    NOTES.append((note_name, octave, midi_note))
NOTES.reverse()  # Higher notes at top


class Pattern:
    """Represents a musical pattern/sequence"""
    def __init__(self, steps=16, notes=None):
        self.steps = steps
        self.notes = notes or NOTES
        # Grid: [step][note_index] = velocity (0-127, 0 = off)
        self.grid = defaultdict(lambda: defaultdict(int))
        
    def toggle_note(self, step, note_idx, velocity=100):
        """Toggle a note on/off at a given step"""
        if self.grid[step][note_idx]:
            self.grid[step][note_idx] = 0
        else:
            self.grid[step][note_idx] = velocity
            
    def get_notes_at_step(self, step):
        """Get all active notes at a given step"""
        return [(note_idx, vel) for note_idx, vel in self.grid[step].items() if vel > 0]


class MIDISequencer:
    """MIDI playback engine"""
    def __init__(self, bpm=120):
        self.bpm = bpm
        self.pattern = Pattern()
        self.current_step = 0
        self.playing = False
        self.thread = None
        self.midi_out = None
        
        # Try to open MIDI output
        if mido:
            try:
                # Try to get available output ports
                ports = mido.get_output_names()
                if ports:
                    # Use first available port
                    self.midi_out = mido.open_output(ports[0])
                else:
                    # Create virtual port if no physical ports
                    self.midi_out = mido.open_output('Sequencer Output', virtual=True)
            except Exception as e:
                self.midi_out = None
                
    def get_step_interval(self):
        """Calculate time between steps based on BPM"""
        # 16th notes at given BPM
        return 60.0 / self.bpm / 4
        
    def play_step(self):
        """Play notes at current step"""
        if not self.midi_out:
            return
            
        notes_to_play = self.pattern.get_notes_at_step(self.current_step)
        
        for note_idx, velocity in notes_to_play:
            midi_note = self.pattern.notes[note_idx][2]
            try:
                msg = Message('note_on', note=midi_note, velocity=velocity)
                self.midi_out.send(msg)
                
                # Schedule note off
                def note_off():
                    time.sleep(self.get_step_interval() * 0.8)
                    if self.midi_out:
                        self.midi_out.send(Message('note_off', note=midi_note))
                threading.Thread(target=note_off, daemon=True).start()
            except:
                pass
                
    def playback_loop(self):
        """Main playback loop"""
        while self.playing:
            self.play_step()
            self.current_step = (self.current_step + 1) % self.pattern.steps
            time.sleep(self.get_step_interval())
            
    def start(self):
        """Start playback"""
        if not self.playing:
            self.playing = True
            self.current_step = 0
            self.thread = threading.Thread(target=self.playback_loop, daemon=True)
            self.thread.start()
            
    def stop(self):
        """Stop playback"""
        self.playing = False
        if self.thread:
            self.thread.join(timeout=1.0)
            
    def cleanup(self):
        """Clean up MIDI resources"""
        self.stop()
        if self.midi_out:
            try:
                self.midi_out.close()
            except:
                pass


class SequencerUI:
    """Curses-based UI for the sequencer"""
    def __init__(self, stdscr):
        self.stdscr = stdscr
        self.sequencer = MIDISequencer()
        self.cursor_step = 0
        self.cursor_note = 0
        
        # Setup colors
        curses.start_color()
        curses.use_default_colors()
        curses.init_pair(1, curses.COLOR_BLACK, curses.COLOR_WHITE)  # Cursor
        curses.init_pair(2, curses.COLOR_GREEN, -1)  # Active note
        curses.init_pair(3, curses.COLOR_YELLOW, -1)  # Current playback step
        curses.init_pair(4, curses.COLOR_CYAN, -1)    # Headers
        curses.init_pair(5, curses.COLOR_RED, -1)     # Status
        
        curses.curs_set(0)  # Hide cursor
        self.stdscr.nodelay(1)  # Non-blocking input
        self.stdscr.timeout(50)  # Refresh rate
        
    def draw_pattern(self):
        """Draw the pattern grid"""
        height, width = self.stdscr.getmaxyx()
        
        # Title
        title = "MIDI SEQUENCER"
        self.stdscr.addstr(0, (width - len(title)) // 2, title, 
                          curses.color_pair(4) | curses.A_BOLD)
        
        # Pattern grid starts at row 2
        start_row = 2
        start_col = 8
        
        # Draw note labels
        for i, (note_name, octave, _) in enumerate(self.sequencer.pattern.notes):
            label = f"{note_name}{octave}"
            row = start_row + i
            if row < height - 5:
                self.stdscr.addstr(row, 0, f"{label:>6}", curses.color_pair(4))
        
        # Draw step numbers
        for step in range(self.sequencer.pattern.steps):
            col = start_col + step * 3
            if col < width - 3:
                self.stdscr.addstr(start_row - 1, col, f"{step:2d}", curses.color_pair(4))
        
        # Draw grid
        for note_idx in range(len(self.sequencer.pattern.notes)):
            row = start_row + note_idx
            if row >= height - 5:
                break
                
            for step in range(self.sequencer.pattern.steps):
                col = start_col + step * 3
                if col >= width - 3:
                    break
                    
                # Check if this cell is active
                is_active = self.sequencer.pattern.grid[step][note_idx] > 0
                is_cursor = (step == self.cursor_step and note_idx == self.cursor_note)
                is_playing = (step == self.sequencer.current_step and self.sequencer.playing)
                
                # Choose display character and color
                char = '█' if is_active else '·'
                
                attr = 0
                if is_cursor:
                    attr = curses.color_pair(1) | curses.A_REVERSE
                elif is_playing:
                    attr = curses.color_pair(3) | curses.A_BOLD
                elif is_active:
                    attr = curses.color_pair(2) | curses.A_BOLD
                    
                try:
                    self.stdscr.addstr(row, col, char, attr)
                except:
                    pass
        
        # Draw status bar
        status_row = height - 3
        bpm_str = f"BPM: {self.sequencer.bpm}"
        status_str = "PLAYING" if self.sequencer.playing else "STOPPED"
        status_color = curses.color_pair(2) if self.sequencer.playing else curses.color_pair(5)
        
        self.stdscr.addstr(status_row, 0, bpm_str, curses.color_pair(4))
        self.stdscr.addstr(status_row, 15, status_str, status_color | curses.A_BOLD)
        
        # MIDI status
        midi_status = "MIDI: " + ("Connected" if self.sequencer.midi_out else "No Output")
        midi_color = curses.color_pair(2) if self.sequencer.midi_out else curses.color_pair(5)
        self.stdscr.addstr(status_row, 30, midi_status, midi_color)
        
        # Draw help
        help_row = height - 2
        help_text = "SPACE:Toggle  ENTER:Play/Stop  +/-:BPM  C:Clear  Q:Quit"
        self.stdscr.addstr(help_row, 0, help_text, curses.color_pair(4))
        
    def handle_input(self):
        """Handle keyboard input"""
        try:
            key = self.stdscr.getch()
        except:
            return True
            
        if key == -1:
            return True
            
        # Navigation
        if key == curses.KEY_UP:
            self.cursor_note = max(0, self.cursor_note - 1)
        elif key == curses.KEY_DOWN:
            self.cursor_note = min(len(self.sequencer.pattern.notes) - 1, 
                                   self.cursor_note + 1)
        elif key == curses.KEY_LEFT:
            self.cursor_step = (self.cursor_step - 1) % self.sequencer.pattern.steps
        elif key == curses.KEY_RIGHT:
            self.cursor_step = (self.cursor_step + 1) % self.sequencer.pattern.steps
            
        # Toggle note
        elif key == ord(' '):
            self.sequencer.pattern.toggle_note(self.cursor_step, self.cursor_note)
            
        # Playback control
        elif key == ord('\n') or key == curses.KEY_ENTER:
            if self.sequencer.playing:
                self.sequencer.stop()
            else:
                self.sequencer.start()
                
        # BPM control
        elif key == ord('+') or key == ord('='):
            self.sequencer.bpm = min(300, self.sequencer.bpm + 5)
        elif key == ord('-') or key == ord('_'):
            self.sequencer.bpm = max(40, self.sequencer.bpm - 5)
            
        # Clear pattern
        elif key == ord('c') or key == ord('C'):
            self.sequencer.pattern.grid.clear()
            
        # Quit
        elif key == ord('q') or key == ord('Q'):
            return False
            
        return True
        
    def run(self):
        """Main UI loop"""
        running = True
        while running:
            self.stdscr.clear()
            self.draw_pattern()
            self.stdscr.refresh()
            running = self.handle_input()
            
        self.sequencer.cleanup()


def main(stdscr):
    """Main entry point"""
    ui = SequencerUI(stdscr)
    ui.run()


if __name__ == '__main__':
    if mido is None:
        print("Error: 'mido' library not found.")
        print("Install with: pip install mido python-rtmidi --break-system-packages")
        exit(1)
        
    try:
        curses.wrapper(main)
    except KeyboardInterrupt:
        pass
