# Hardware Specifications

## Synthesizer Implementation Details

This document provides comprehensive technical specifications for each supported synthesizer, including MIDI implementation charts, SysEx message formats, parameter mappings, and hardware-specific considerations.

## Roland Juno 106

### MIDI Implementation Overview
- **MIDI Channels**: 1-16 (selectable)
- **Program Change**: Yes (1-64)
- **Control Change**: Limited (Volume, not all parameters)
- **SysEx Support**: Yes (comprehensive parameter control)
- **Real-time Control**: SysEx only when Function switch in position III

### SysEx Message Format
```
F0 41 36 00 23 20 01 [parameter_id] [value] F7

Where:
F0          = SysEx start
41          = Roland manufacturer ID  
36          = Juno-106 model ID
00 23 20 01 = Function codes
parameter_id = Parameter identifier (0x00-0x23)
value       = Parameter value (0x00-0x7F)
F7          = SysEx end
```

### Complete Parameter Map

| Parameter | SysEx ID | Range | Description | Scaling |
|-----------|----------|-------|-------------|---------|
| LFO Rate | 0x0E | 0-127 | Low Frequency Oscillator rate | Linear |
| LFO Delay | 0x0F | 0-127 | LFO delay time | Linear |
| DCO LFO Mod | 0x10 | 0-127 | LFO modulation depth to DCO | Linear |
| DCO PWM | 0x11 | 0-127 | Pulse width modulation depth | Linear |
| VCF Frequency | 0x13 | 0-127 | Filter cutoff frequency | Exponential |
| VCF Resonance | 0x14 | 0-127 | Filter resonance/emphasis | Linear |
| VCF LFO Mod | 0x16 | 0-127 | LFO modulation to filter | Linear |
| VCF Env Mod | 0x17 | 0-127 | Envelope modulation to filter | Linear |
| VCF Key Follow | 0x18 | 0-127 | Filter keyboard tracking | Linear |
| VCA Attack | 0x15 | 0-127 | Amplitude envelope attack | Exponential |
| VCA Decay | 0x19 | 0-127 | Amplitude envelope decay | Exponential |
| VCA Sustain | 0x1A | 0-127 | Amplitude envelope sustain | Linear |
| VCA Release | 0x1B | 0-127 | Amplitude envelope release | Exponential |

### Button States (Bit-Packed)
```
Button State 1 (0x1E): [bit pattern for switches]
Button State 2 (0x1F): [bit pattern for additional switches]

Bit assignments:
Bit 0: LFO trigger mode
Bit 1: DCO range (16'/8')  
Bit 2: DCO waveform (pulse/saw)
Bit 3: VCF slope (12dB/24dB)
Bit 4: Chorus I on/off
Bit 5: Chorus II on/off
```

### Implementation Notes
- **JAMRouter Compatibility**: Parameter changes can be converted to CC messages for DAW integration
- **Real-time Updates**: Hardware panel changes reflected in SysEx when Function switch = III
- **Patch Dumps**: Single patch request: F0 41 36 00 23 20 01 F7
- **Bank Operations**: Not supported (single patch only)

### Python Driver Implementation
```python
class Juno106Driver(SynthesizerController):
    SYSEX_HEADER = [0x41, 0x36, 0x00, 0x23, 0x20, 0x01]
    
    def build_sysex_message(self, parameter_id: int, value: float) -> list:
        """Build Juno-106 SysEx parameter message"""
        scaled_value = int(value * 127)
        return [0xF0] + self.SYSEX_HEADER + [parameter_id, scaled_value, 0xF7]
    
    def set_filter_characteristics(self, cutoff: float, resonance: float):
        """Set filter with Juno-106 specific response curves"""
        # Juno-106 filter has exponential response
        cutoff_scaled = self.apply_exponential_curve(cutoff)
        resonance_scaled = int(resonance * 127)
        
        self.send_sysex_parameter(0x13, cutoff_scaled)
        self.send_sysex_parameter(0x14, resonance_scaled)
```

## Moog Grandmother

### MIDI Implementation Overview  
- **MIDI Channels**: 1-16 (Global setting)
- **Program Change**: No
- **Control Change**: Comprehensive (most parameters)
- **SysEx Support**: Yes (global settings, alternative tuning)
- **Local Control**: Can be disabled for external sequencing

### SysEx Message Format
```
F0 04 16 23 [parameter_id] 00 [value] 00 00 00 00 00 00 00 00 00 F7

Where:
F0       = SysEx start
04       = Moog manufacturer ID
16       = Grandmother series ID  
23       = Global settings function
parameter_id = Parameter identifier
00       = Reserved byte
value    = Parameter value
00...00  = Padding bytes (12 bytes total message length)
F7       = SysEx end
```

### MIDI Control Change Mapping

| Parameter | CC# | Range | Description | Response |
|-----------|-----|-------|-------------|----------|
| Master Volume | 7 | 0-127 | Overall output level | Linear |
| Filter Cutoff | 74 | 0-127 | Filter frequency | Exponential |
| Filter Resonance | 71 | 0-127 | Filter emphasis | Linear |
| Filter Contour | 79 | 0-127 | Envelope to filter amount | Bipolar |
| Oscillator 1 Frequency | 16 | 0-127 | Coarse tuning | Linear |
| Oscillator 2 Frequency | 17 | 0-127 | Coarse tuning | Linear |
| Oscillator Mix | 18 | 0-127 | Oscillator balance | Linear |
| LFO Rate | 3 | 0-127 | LFO frequency | Exponential |
| LFO Amount | 19 | 0-127 | LFO modulation depth | Linear |
| Attack | 73 | 0-127 | Envelope attack time | Exponential |
| Decay | 75 | 0-127 | Envelope decay time | Exponential |
| Sustain | 70 | 0-127 | Envelope sustain level | Linear |
| Release | 72 | 0-127 | Envelope release time | Exponential |

### Alternative Tuning Support
The Grandmother supports alternative tunings via SysEx:
- **Input Format**: .scl files (Scala tuning format)
- **Conversion**: Use Microtuning Software (MTS) to convert .scl to .syx
- **Loading**: Send .syx file via MIDI to update tuning table

### Global Settings (SysEx)
```python
# Example global settings that can be configured via SysEx
GLOBAL_SETTINGS = {
    "midi_channel": 0x00,      # MIDI receive channel (0-15)  
    "local_control": 0x01,     # Local control on/off
    "midi_thru": 0x02,         # MIDI thru on/off
    "velocity_sensitivity": 0x03, # Velocity response curve
    "pitch_bend_range": 0x04,  # Pitch bend range in semitones
    "mod_wheel_destination": 0x05 # Modulation wheel routing
}
```

### Implementation Notes
- **Parameter ID Discrepancies**: Manual documentation may not match actual implementation - verify via MIDI monitoring
- **Tuning Changes**: Alternative tunings require system restart to take effect
- **CV Integration**: Hardware CV inputs override MIDI control for connected parameters

## Moog Sub 37

### MIDI Implementation Overview
- **MIDI Channels**: 1-16 (configurable)
- **Program Change**: Yes (1-256 preset slots)
- **Control Change**: Yes (comprehensive)
- **NRPN**: Yes (alternative to CC)
- **SysEx Support**: Yes (preset dumps, system settings)
- **Turbo Speed MIDI**: Optional faster transmission

### Advanced MIDI Features

#### System Exclusive Operations
```
Current Preset Dump Request:
F0 04 17 00 01 F7

Current Preset Dump Response: 
F0 04 17 00 02 [preset_data] F7

System Dump Request (all presets + global settings):
F0 04 17 00 03 F7
```

#### NRPN Implementation
The Sub 37 supports both Control Change and Non-Registered Parameter Numbers:
```
NRPN Format:
CC 99 [parameter_msb]    # NRPN MSB
CC 98 [parameter_lsb]    # NRPN LSB  
CC 6  [value_msb]        # Data Entry MSB
CC 38 [value_lsb]        # Data Entry LSB
```

### Control Change Mapping

| Parameter | CC# | Range | Description | Notes |
|-----------|-----|-------|-------------|--------|
| Filter Cutoff | 74 | 0-127 | Ladder filter frequency | Exponential response |
| Filter Resonance | 71 | 0-127 | Filter emphasis | Can self-oscillate |
| Filter Contour | 79 | 0-127 | Envelope to filter | Bipolar ±64 |
| Osc 1 Frequency | 16 | 0-127 | Oscillator 1 coarse tune | ±2 octaves |
| Osc 2 Frequency | 17 | 0-127 | Oscillator 2 coarse tune | ±2 octaves |
| Osc Mix | 18 | 0-127 | Oscillator balance | 0=Osc1, 127=Osc2 |
| Sub Osc Level | 81 | 0-127 | Sub oscillator amount | -1 octave |
| Noise Level | 82 | 0-127 | Noise generator level | White noise |
| LFO 1 Rate | 3 | 0-127 | Primary LFO rate | 0.1Hz to 500Hz |
| LFO 1 Amount | 19 | 0-127 | LFO 1 modulation depth | To multiple destinations |
| LFO 2 Rate | 76 | 0-127 | Secondary LFO rate | 0.1Hz to 500Hz |
| Env Attack | 73 | 0-127 | Filter envelope attack | Exponential curve |
| Env Decay | 75 | 0-127 | Filter envelope decay | Exponential curve |
| Env Sustain | 70 | 0-127 | Filter envelope sustain | Linear level |
| Env Release | 72 | 0-127 | Filter envelope release | Exponential curve |

### Preset Management
```python
class Sub37Driver(SynthesizerController):
    def request_current_preset(self):
        """Request current preset data from Sub 37"""
        sysex_request = [0xF0, 0x04, 0x17, 0x00, 0x01, 0xF7]
        self.output_port.send(mido.Message('sysex', data=sysex_request))
    
    def load_preset(self, preset_number: int):
        """Load preset by number (1-256)"""
        # Program change message
        pc_msg = mido.Message('program_change', program=preset_number-1)
        self.output_port.send(pc_msg)
    
    def save_current_as_preset(self, preset_slot: int, preset_name: str):
        """Save current settings to preset slot"""
        # Implementation depends on SysEx preset format
        preset_data = self.build_preset_sysex(preset_slot, preset_name)
        self.output_port.send(mido.Message('sysex', data=preset_data))
```

## Elektron Digitakt

### MIDI Implementation Overview
- **MIDI Channels**: 1-16 per track (8 tracks total)
- **Program Change**: Yes (pattern selection)
- **Control Change**: Comprehensive (per track parameters)
- **SysEx Support**: Yes (pattern dumps, sample management)
- **Sequencer Control**: Start/Stop, Pattern changes

### Track Parameter Control

#### Source Parameters (per track)
| Parameter | CC# | Range | Description | Track Scope |
|-----------|-----|-------|-------------|-------------|
| Track Level | 95 | 0-127 | Track volume | Per track |
| Track Pan | 10 | 0-127 | Stereo position | Per track |
| Track Tune | 16 | 0-127 | Sample pitch | Per track |
| Play Mode | 17 | 0-127 | Playback mode | 0=One, 64=Loop, 127=Hold |
| Bit Reduction | 18 | 0-127 | Digital degradation | 0=Clean, 127=8-bit |
| Start Point | 19 | 0-127 | Sample start position | Percentage |
| Length | 20 | 0-127 | Sample length | Percentage |
| Loop Position | 21 | 0-127 | Loop point within sample | Percentage |

#### Filter Parameters (per track)  
| Parameter | CC# | Range | Description | Filter Type |
|-----------|-----|-------|-------------|-------------|
| Filter Frequency | 70 | 0-127 | Filter cutoff | Multi-mode |
| Filter Resonance | 71 | 0-127 | Filter emphasis | Can self-oscillate |
| Filter Type | 72 | 0-127 | Filter mode | LP/HP/BP/Notch |
| Filter Envelope | 73 | 0-127 | Envelope to filter | Bipolar |
| Filter Attack | 77 | 0-127 | Filter env attack | Exponential |
| Filter Hold | 78 | 0-127 | Filter env hold | Linear time |
| Filter Decay | 79 | 0-127 | Filter env decay | Exponential |
| Filter Release | 80 | 0-127 | Filter env release | Exponential |

#### Effects Parameters
```python
# Delay parameters (global)
DELAY_PARAMS = {
    "delay_time": 85,      # CC 85: Delay time (sync to tempo)
    "delay_feedback": 86,  # CC 86: Delay feedback amount
    "delay_filter": 87,    # CC 87: Delay filter cutoff
    "delay_reverb": 88,    # CC 88: Delay send to reverb
    "delay_volume": 89,    # CC 89: Delay output level
    "delay_pan": 90,       # CC 90: Delay stereo position
    "delay_overdrive": 91, # CC 91: Delay overdrive amount
    "delay_width": 92      # CC 92: Delay stereo width
}

# Reverb parameters (global)
REVERB_PARAMS = {
    "reverb_pre_delay": 24,  # CC 24: Pre-delay time
    "reverb_decay": 25,      # CC 25: Decay time  
    "reverb_frequency": 26,  # CC 26: Filter frequency
    "reverb_gain": 27,       # CC 27: Filter gain
    "reverb_mix": 28,        # CC 28: Dry/wet balance
    "reverb_volume": 29,     # CC 29: Reverb output level
    "reverb_pan": 30,        # CC 30: Reverb stereo position
    "reverb_width": 31       # CC 31: Reverb stereo width
}
```

### Pattern and Sequencer Control
```python
class DigitaktDriver(SynthesizerController):
    def change_pattern(self, pattern_number: int):
        """Change to specified pattern (A01-H16)"""
        # Patterns mapped to program change 0-127
        pc_msg = mido.Message('program_change', program=pattern_number)
        self.output_port.send(pc_msg)
    
    def mute_track(self, track: int, mute: bool):
        """Mute/unmute specific track"""
        # Track muting via CC (track-specific channel)
        channel = track - 1  # Tracks 1-8 = channels 0-7
        mute_cc = mido.Message('control_change', 
                              channel=channel, 
                              control=94,  # Mute CC
                              value=0 if mute else 127)
        self.output_port.send(mute_cc)
    
    def set_swing_amount(self, swing: float):
        """Set global swing amount (0.0-1.0)"""
        swing_value = int(swing * 127)
        swing_cc = mido.Message('control_change',
                               channel=0,  # Global channel
                               control=15,  # Swing CC
                               value=swing_value)
        self.output_port.send(swing_cc)
```

## Elektron Digitone

### MIDI Implementation Overview
- **MIDI Channels**: 1-16 per track (4 tracks total)  
- **Program Change**: Yes (pattern selection)
- **Control Change**: Comprehensive FM synthesis parameters
- **SysEx Support**: Yes (pattern dumps, sound management)
- **FM Synthesis**: 4-operator FM with 8 algorithms

### FM Synthesis Parameters

#### Algorithm and Operator Control
| Parameter | CC# | Range | Description | Algorithm Dependency |
|-----------|-----|-------|-------------|---------------------|
| Algorithm | 90 | 0-127 | FM algorithm (1-8) | Changes operator routing |
| Operator 1 Ratio | 91 | 0-127 | Frequency ratio | Harmonic/inharmonic |
| Operator 2 Ratio | 92 | 0-127 | Frequency ratio | Harmonic/inharmonic |
| Op 1 Harmonic | 16 | 0-127 | Harmonic number | Integer harmonics |
| Op 1 Detune | 17 | 0-127 | Fine frequency offset | ±50 cents |
| Op 2 Harmonic | 18 | 0-127 | Harmonic number | Integer harmonics |
| Op 2 Detune | 19 | 0-127 | Fine frequency offset | ±50 cents |

#### Operator Envelope Control
```python
# Envelope parameters for each operator (4 operators × 4 params = 16 CCs)
OPERATOR_ENVELOPES = {
    "op1_attack": 75,   "op1_decay": 76,   "op1_end": 77,   "op1_level": 78,
    "op2_attack": 79,   "op2_decay": 80,   "op2_end": 81,   "op2_level": 82,
    "op3_attack": 83,   "op3_decay": 84,   "op3_end": 85,   "op3_level": 86,
    "op4_attack": 87,   "op4_decay": 88,   "op4_end": 89,   "op4_level": 90
}
```

#### FM-Specific Features
```python
class DigitoneDriver(SynthesizerController):
    FM_ALGORITHMS = {
        1: "4→3→2→1 (Classic FM)",
        2: "4→3+2→1 (Parallel carriers)", 
        3: "4→3, 2→1 (Dual stacks)",
        4: "4+3→2→1 (Feedback + modulation)",
        5: "4→3+2+1 (Triple carriers)",
        6: "4+3+2→1 (Triple modulators)",
        7: "4+3→2+1 (Dual pairs)",
        8: "4+3+2+1 (All carriers)"
    }
    
    def set_fm_algorithm(self, algorithm: int):
        """Set FM algorithm (1-8)"""
        if algorithm not in range(1, 9):
            raise ValueError("Algorithm must be 1-8")
        
        # Algorithm CC maps 1-8 to values ~0-127 in steps
        algo_value = int((algorithm - 1) * 127 / 7)
        algo_cc = mido.Message('control_change',
                              channel=self.channel,
                              control=90,
                              value=algo_value)
        self.output_port.send(algo_cc)
    
    def create_fm_patch(self, algorithm: int, ratios: list, levels: list):
        """Create complete FM patch with algorithm and operator settings"""
        # Set algorithm first
        self.set_fm_algorithm(algorithm)
        
        # Set operator ratios
        for i, ratio in enumerate(ratios[:2]):  # Only Op1, Op2 have ratio CCs
            ratio_cc = 91 + i  # CC 91, 92
            ratio_value = int(ratio * 127 / 32)  # Ratio range 0-32
            self.send_cc(ratio_cc, ratio_value)
        
        # Set operator levels
        level_ccs = [78, 82, 86, 90]  # Op1-4 level CCs
        for i, level in enumerate(levels[:4]):
            if i < len(level_ccs):
                level_value = int(level * 127)
                self.send_cc(level_ccs[i], level_value)
```

### Pattern Sequencer Integration
```python
# Digitone-specific sequencer features
def set_pattern_length(self, length: int):
    """Set pattern length in steps (1-64)"""
    length_cc = mido.Message('control_change',
                            channel=0,  # Global channel
                            control=93,  # Pattern length CC
                            value=min(127, length * 2))  # Scale to CC range
    self.output_port.send(length_cc)

def set_track_scale(self, track: int, scale_mode: int):
    """Set track to different scale/key"""
    # Track-specific channel
    channel = track - 1
    scale_cc = mido.Message('control_change',
                           channel=channel,
                           control=14,  # Scale CC
                           value=scale_mode)
    self.output_port.send(scale_cc)
```

## Hardware Integration Considerations

### Timing and Latency
- **MIDI Latency**: Target <10ms for real-time parameter changes
- **SysEx Transmission**: Some synthesizers require delays between messages
- **Bulk Operations**: Rate limiting to prevent MIDI buffer overflow

### Error Handling and Recovery
```python
class HardwareErrorHandler:
    def handle_midi_timeout(self, synthesizer: str, command: dict):
        """Handle MIDI communication timeouts"""
        self.log_error(f"MIDI timeout for {synthesizer}: {command}")
        
        # Retry strategy with exponential backoff
        for attempt in range(3):
            delay = 2 ** attempt  # 1s, 2s, 4s delays
            await asyncio.sleep(delay)
            
            if self.retry_command(synthesizer, command):
                self.log_recovery(f"Recovered {synthesizer} after {attempt+1} attempts")
                return True
                
        self.mark_synthesizer_offline(synthesizer)
        return False
    
    def validate_parameter_response(self, synthesizer: str, expected: dict, actual: dict):
        """Validate synthesizer responded correctly to parameter changes"""
        mismatches = []
        for param, expected_value in expected.items():
            actual_value = actual.get(param)
            if actual_value is None:
                mismatches.append(f"Missing response for {param}")
            elif abs(actual_value - expected_value) > 0.02:  # 2% tolerance
                mismatches.append(f"{param}: expected {expected_value}, got {actual_value}")
        
        if mismatches:
            self.log_warning(f"Parameter validation failed for {synthesizer}: {mismatches}")
            return False
        return True
```

### Hardware State Synchronization
```python
class SynthesizerStateManager:
    def __init__(self):
        self.hardware_states = {}
        self.sync_intervals = {}
    
    async def maintain_state_sync(self, synthesizer: str):
        """Continuously synchronize software state with hardware"""
        while True:
            try:
                # Request current parameter values from hardware
                current_state = await self.query_hardware_state(synthesizer)
                
                # Update our cached state
                self.hardware_states[synthesizer] = current_state
                
                # Notify any listeners of state changes
                await self.notify_state_changed(synthesizer, current_state)
                
                # Wait for next sync interval
                interval = self.sync_intervals.get(synthesizer, 1.0)  # Default 1 second
                await asyncio.sleep(interval)
                
            except Exception as e:
                self.log_error(f"State sync failed for {synthesizer}: {e}")
                await asyncio.sleep(5.0)  # Back off on errors
```

---

**Next Section**: [API Reference](./api-reference.md) - Complete API documentation for all interfaces.