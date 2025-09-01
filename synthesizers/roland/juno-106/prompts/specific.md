# Roland Juno-106 Specific Context

## Hardware Overview
The Roland Juno-106 is a vintage analog synthesizer from 1984 featuring DCO (Digitally Controlled Oscillator) technology with comprehensive SysEx control.

## Key Characteristics
- **DCO Technology**: Stable tuning with analog filter and envelope
- **SysEx Control**: All parameters controllable via SysEx messages
- **Vintage Analog**: Classic warm analog sound with slight DCO character
- **Function Switch**: Must be in position III for real-time SysEx control

## Parameter Specializations

### Filter Behavior
- **Exponential Response**: Filter cutoff has exponential frequency response
- **Self-Oscillation**: Filter can self-oscillate at high resonance settings
- **Speaker Safety**: High resonance + high cutoff combination dangerous
- **Sweet Spot**: Cutoff 0.3-0.7, Resonance 0.4-0.6 for classic sounds

### Envelope Characteristics
- **Exponential Curves**: Attack, Decay, Release use exponential timing
- **Vintage Behavior**: Slightly slower than modern envelopes
- **Musical Response**: Envelope times feel natural and musical

### DCO Specific Features
- **Pulse Width Modulation**: Real-time PWM via SysEx
- **LFO Modulation**: Vibrato and tremolo effects
- **Stable Tuning**: DCO provides rock-solid pitch stability

## Classic Sound Presets

### Bass Sound
```
Filter Cutoff: 0.3 (low, warm)
Filter Resonance: 0.4 (moderate punch)
Envelope Attack: 0.0 (immediate)
Envelope Decay: 0.6 (medium)
Envelope Sustain: 0.8 (high)
Envelope Release: 0.3 (quick)
```

### Lead Sound  
```
Filter Cutoff: 0.7 (bright)
Filter Resonance: 0.6 (singing quality)
VCF Envelope Mod: 0.5 (filter sweep)
Envelope Attack: 0.1 (slight attack)
Envelope Decay: 0.4 (quick decay)
Envelope Sustain: 0.6 (medium)
Envelope Release: 0.4 (medium)
```

### Pad Sound
```
Filter Cutoff: 0.5 (balanced)
Filter Resonance: 0.2 (gentle)
LFO Rate: 0.3 (slow)
DCO LFO Mod: 0.2 (subtle vibrato)
Envelope Attack: 0.6 (slow attack)
Envelope Release: 0.8 (long release)
```

## Safety Constraints

### Critical Safety Rules
- **Maximum Resonance**: Never exceed 0.85 to prevent speaker damage
- **Combined Limits**: If cutoff > 0.8, limit resonance to < 0.7
- **Rate Limiting**: SysEx messages should be spaced 10ms apart minimum
- **Emergency Stop**: All Sound Off (CC 120) immediately stops all notes

### Hardware Limitations
- **SysEx Buffer**: Can handle bursts but not continuous rapid messages
- **Panel Override**: Hardware panel changes override SysEx temporarily
- **Function Switch**: Real-time control requires Function switch = III

## Common User Requests Translation

### "Make it warmer"
- Decrease filter cutoff (0.2-0.4 range)
- Slight increase in resonance (0.3-0.5)
- Consider longer attack/release

### "More aggressive"  
- Increase filter cutoff (0.6-0.8)
- Increase resonance (0.5-0.7)
- Shorter, punchier envelope

### "Classic Juno bass"
- Use bass preset template above
- Emphasize low filter cutoff with moderate resonance

### "Singing lead"
- Higher filter cutoff with envelope modulation
- Moderate to high resonance for character
- VCF envelope modulation for movement

## Technical Implementation Notes

### SysEx Message Format
```
F0 41 36 00 23 20 01 [parameter_id] [value] F7
```

### Parameter Scaling
- Most parameters: Linear 0-127
- Filter Cutoff: Exponential scaling for musical response
- Envelope Times: Exponential scaling for natural feel

### Real-time Performance
- Target <10ms latency for parameter changes
- Batch related parameter changes when possible
- Monitor for SysEx buffer overflow on rapid changes

## Troubleshooting

### Common Issues
- **No Response**: Check Function switch position (must be III)
- **Parameters Jumping**: Hardware panel overriding SysEx
- **Timing Issues**: Reduce SysEx message rate
- **Filter Instability**: Check resonance + cutoff combination safety

### Hardware Health
- Regular calibration recommended for vintage units
- Monitor for DCO drift (rare but possible)
- Keep away from strong magnetic fields
- Ensure proper grounding for noise reduction