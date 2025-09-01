"""
Roland Juno-106 synthesizer driver implementation.
Provides comprehensive SysEx control for the vintage analog synthesizer.
"""

import math
from typing import Dict, List, Optional, Union
from src.midi_drivers.base_controller import (
    SynthesizerController, 
    ParameterConfig, 
    MIDIProtocol
)

class Juno106Driver(SynthesizerController):
    """Roland Juno-106 hardware driver with comprehensive SysEx control."""
    
    SYSEX_HEADER = [0x41, 0x36, 0x00, 0x23, 0x20, 0x01]  # Roland Juno-106 SysEx ID
    
    def __init__(self, port_name: Optional[str] = None, mock_mode: bool = False):
        super().__init__("roland-juno-106", port_name, mock_mode)
    
    def _detect_synthesizer_port(self, available_ports: List[str]) -> Optional[str]:
        """Detect Juno-106 MIDI port."""
        juno_identifiers = ["juno", "106", "roland"]
        
        for port in available_ports:
            port_lower = port.lower()
            if any(identifier in port_lower for identifier in juno_identifiers):
                return port
        return None
    
    def _load_configuration(self):
        """Load Juno-106 specific parameter map and safety constraints."""
        self.parameter_map = {
            # LFO Section
            "lfo_rate": ParameterConfig(
                id=0x0E, protocol=MIDIProtocol.SYSEX, 
                range=(0.0, 1.0), scaling="linear"
            ),
            "lfo_delay": ParameterConfig(
                id=0x0F, protocol=MIDIProtocol.SYSEX,
                range=(0.0, 1.0), scaling="linear"
            ),
            
            # DCO Section  
            "dco_lfo_mod": ParameterConfig(
                id=0x10, protocol=MIDIProtocol.SYSEX,
                range=(0.0, 1.0), scaling="linear"
            ),
            "dco_pwm": ParameterConfig(
                id=0x11, protocol=MIDIProtocol.SYSEX,
                range=(0.0, 1.0), scaling="linear"
            ),
            
            # VCF (Filter) Section
            "filter_cutoff": ParameterConfig(
                id=0x13, protocol=MIDIProtocol.SYSEX,
                range=(0.0, 1.0), scaling="exponential"
            ),
            "filter_resonance": ParameterConfig(
                id=0x14, protocol=MIDIProtocol.SYSEX,
                range=(0.0, 1.0), scaling="linear",
                safety_critical=True  # High resonance can damage speakers
            ),
            "vcf_lfo_mod": ParameterConfig(
                id=0x16, protocol=MIDIProtocol.SYSEX,
                range=(0.0, 1.0), scaling="linear"
            ),
            "vcf_env_mod": ParameterConfig(
                id=0x17, protocol=MIDIProtocol.SYSEX,
                range=(0.0, 1.0), scaling="linear"
            ),
            "vcf_key_follow": ParameterConfig(
                id=0x18, protocol=MIDIProtocol.SYSEX,
                range=(0.0, 1.0), scaling="linear"
            ),
            
            # VCA (Envelope) Section
            "envelope_attack": ParameterConfig(
                id=0x15, protocol=MIDIProtocol.SYSEX,
                range=(0.0, 1.0), scaling="exponential"
            ),
            "envelope_decay": ParameterConfig(
                id=0x19, protocol=MIDIProtocol.SYSEX,
                range=(0.0, 1.0), scaling="exponential"
            ),
            "envelope_sustain": ParameterConfig(
                id=0x1A, protocol=MIDIProtocol.SYSEX,
                range=(0.0, 1.0), scaling="linear"
            ),
            "envelope_release": ParameterConfig(
                id=0x1B, protocol=MIDIProtocol.SYSEX,
                range=(0.0, 1.0), scaling="exponential"
            ),
        }
        
        # Juno-106 specific safety constraints
        self.safety_constraints = {
            "max_resonance_safe": 0.85,  # Prevent speaker damage
            "filter_cutoff_resonance_limit": {
                "cutoff_threshold": 0.8,
                "resonance_limit": 0.7
            }
        }
    
    def build_sysex_message(self, parameter_id: Union[int, List[int]], value: float) -> List[int]:
        """Build Juno-106 SysEx parameter change message."""
        if isinstance(parameter_id, list):
            parameter_id = parameter_id[0]  # Juno-106 uses single byte parameter IDs
        
        # Apply Juno-106 specific scaling
        scaled_value = self._apply_parameter_scaling(parameter_id, value)
        
        return self.SYSEX_HEADER + [parameter_id, scaled_value]
    
    def parse_sysex_response(self, sysex_data: List[int]) -> Dict[str, any]:
        """Parse Juno-106 SysEx responses."""
        if len(sysex_data) < len(self.SYSEX_HEADER) + 2:
            return {"error": "Invalid SysEx message length"}
        
        # Verify header
        if sysex_data[:len(self.SYSEX_HEADER)] != self.SYSEX_HEADER:
            return {"error": "Invalid Juno-106 SysEx header"}
        
        parameter_id = sysex_data[len(self.SYSEX_HEADER)]
        raw_value = sysex_data[len(self.SYSEX_HEADER) + 1]
        
        # Find parameter name
        parameter_name = None
        for name, config in self.parameter_map.items():
            if config.id == parameter_id:
                parameter_name = name
                break
        
        return {
            "parameter_id": parameter_id,
            "parameter_name": parameter_name,
            "raw_value": raw_value,
            "normalized_value": raw_value / 127.0
        }
    
    def _apply_parameter_scaling(self, parameter_id: int, value: float) -> int:
        """Apply Juno-106 specific parameter scaling curves."""
        # Find parameter config
        param_config = None
        for config in self.parameter_map.values():
            if config.id == parameter_id:
                param_config = config
                break
        
        if not param_config:
            return int(value * 127)  # Default linear scaling
        
        if param_config.scaling == "exponential":
            # Exponential curve for filter cutoff and envelope times
            scaled = (math.exp(value * 4) - 1) / (math.exp(4) - 1)
        elif param_config.scaling == "logarithmic":
            # Logarithmic curve for some parameters
            scaled = math.log(1 + value * (math.e - 1)) / math.log(math.e)
        else:
            # Linear scaling (default)
            scaled = value
        
        return int(scaled * 127)
    
    def set_filter_characteristics(self, cutoff: float, resonance: float):
        """Set filter with Juno-106 specific response curves and safety."""
        # Safety check for combined high cutoff + high resonance
        if cutoff > 0.8 and resonance > 0.7:
            raise ValueError(f"Unsafe combination: cutoff={cutoff}, resonance={resonance}. "
                           f"High cutoff + high resonance may damage speakers.")
        
        # Apply exponential curve for cutoff (Juno-106 characteristic)
        cutoff_scaled = self._apply_juno_filter_curve(cutoff)
        
        self.send_parameter_change("filter_cutoff", cutoff_scaled)
        self.send_parameter_change("filter_resonance", resonance)
    
    def _apply_juno_filter_curve(self, linear_value: float) -> float:
        """Apply Juno-106's characteristic exponential filter response curve."""
        # Juno-106 filter has exponential response, not linear
        return (math.exp(linear_value * 4) - 1) / (math.exp(4) - 1)
    
    def set_bass_sound(self):
        """Configure classic Juno-106 bass sound."""
        self.send_parameter_change("filter_cutoff", 0.3)      # Low cutoff
        self.send_parameter_change("filter_resonance", 0.4)   # Moderate resonance  
        self.send_parameter_change("envelope_attack", 0.0)    # Fast attack
        self.send_parameter_change("envelope_decay", 0.6)     # Medium decay
        self.send_parameter_change("envelope_sustain", 0.8)   # High sustain
        self.send_parameter_change("envelope_release", 0.3)   # Quick release
        
    def set_lead_sound(self):
        """Configure classic Juno-106 lead sound."""
        self.send_parameter_change("filter_cutoff", 0.7)      # Higher cutoff
        self.send_parameter_change("filter_resonance", 0.6)   # More resonance
        self.send_parameter_change("vcf_env_mod", 0.5)        # Envelope to filter
        self.send_parameter_change("envelope_attack", 0.1)    # Slight attack
        self.send_parameter_change("envelope_decay", 0.4)     # Quick decay
        self.send_parameter_change("envelope_sustain", 0.6)   # Medium sustain
        self.send_parameter_change("envelope_release", 0.4)   # Medium release
    
    def request_patch_dump(self):
        """Request current patch from Juno-106."""
        if self.mock_mode:
            return {"mock": "patch_data", "parameters": self.current_state}
            
        # Send patch dump request
        dump_request = [0xF0] + self.SYSEX_HEADER + [0xF7]
        sysex_msg = mido.Message('sysex', data=dump_request)
        self.output_port.send(sysex_msg)
        
        # In real implementation, would wait for response
        # For now, return current known state
        return self.current_state