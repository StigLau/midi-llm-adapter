"""
Base synthesizer controller providing common MIDI communication patterns.
All synthesizer-specific drivers inherit from this base class.
"""

import mido
import rtmidi
from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional, Union
from dataclasses import dataclass
from enum import Enum
import asyncio
import logging

logger = logging.getLogger(__name__)

class MIDIProtocol(Enum):
    CC = "control_change"
    SYSEX = "sysex"
    PROGRAM_CHANGE = "program_change"
    NOTE = "note"

@dataclass
class ParameterConfig:
    id: Union[int, List[int]]  # CC number or SysEx parameter ID
    protocol: MIDIProtocol
    range: tuple[float, float]  # (min, max) values
    scaling: str  # "linear", "exponential", "logarithmic"
    safety_critical: bool = False

@dataclass
class ValidationResult:
    safe: bool
    warnings: List[str]
    blockers: List[str]
    recommendations: List[str]

class SynthesizerController(ABC):
    """Abstract base class for all synthesizer controllers."""
    
    def __init__(self, synthesizer_type: str, port_name: Optional[str] = None, mock_mode: bool = False):
        self.synthesizer_type = synthesizer_type
        self.mock_mode = mock_mode
        self.parameter_map: Dict[str, ParameterConfig] = {}
        self.safety_constraints: Dict[str, Any] = {}
        self.current_state: Dict[str, float] = {}
        
        if not mock_mode:
            self.output_port = self._connect_output_port(port_name)
            self.input_port = self._connect_input_port(port_name)
        else:
            self.output_port = None
            self.input_port = None
            logger.info(f"🔧 Mock mode enabled for {synthesizer_type}")
        
        self._load_configuration()
    
    def _connect_output_port(self, port_name: Optional[str]) -> mido.ports.BaseOutput:
        """Connect to MIDI output port."""
        try:
            if port_name:
                return mido.open_output(port_name)
            else:
                # Auto-detect synthesizer port
                available_ports = mido.get_output_names()
                synth_port = self._detect_synthesizer_port(available_ports)
                if synth_port:
                    return mido.open_output(synth_port)
                else:
                    raise RuntimeError(f"No MIDI port found for {self.synthesizer_type}")
        except Exception as e:
            logger.error(f"Failed to connect output port: {e}")
            raise
    
    def _connect_input_port(self, port_name: Optional[str]) -> Optional[mido.ports.BaseInput]:
        """Connect to MIDI input port for state monitoring."""
        try:
            if port_name:
                return mido.open_input(port_name)
            else:
                available_ports = mido.get_input_names()
                synth_port = self._detect_synthesizer_port(available_ports)
                if synth_port:
                    return mido.open_input(synth_port)
                return None
        except Exception as e:
            logger.warning(f"Could not connect input port: {e}")
            return None
    
    @abstractmethod
    def _detect_synthesizer_port(self, available_ports: List[str]) -> Optional[str]:
        """Detect the correct MIDI port for this synthesizer."""
        pass
    
    @abstractmethod
    def _load_configuration(self):
        """Load synthesizer-specific parameter maps and safety constraints."""
        pass
    
    @abstractmethod
    def build_sysex_message(self, parameter_id: Union[int, List[int]], value: float) -> List[int]:
        """Build synthesizer-specific SysEx message."""
        pass
    
    @abstractmethod
    def parse_sysex_response(self, sysex_data: List[int]) -> Dict[str, Any]:
        """Parse synthesizer-specific SysEx responses."""
        pass
    
    def validate_parameter_safety(self, parameter: str, value: float) -> ValidationResult:
        """Validate parameter change against safety constraints."""
        warnings = []
        blockers = []
        recommendations = []
        
        # Check if parameter exists
        if parameter not in self.parameter_map:
            blockers.append(f"Unknown parameter: {parameter}")
            return ValidationResult(False, warnings, blockers, recommendations)
        
        param_config = self.parameter_map[parameter]
        
        # Check value range
        min_val, max_val = param_config.range
        if value < min_val or value > max_val:
            blockers.append(f"Parameter {parameter} value {value} outside safe range [{min_val}, {max_val}]")
        
        # Safety-critical parameter checks
        if param_config.safety_critical:
            if value > 0.9:
                warnings.append(f"Safety-critical parameter {parameter} set to high value {value}")
                recommendations.append(f"Consider lower value for {parameter} to prevent hardware damage")
        
        # Check parameter combination constraints
        combination_warnings = self._validate_parameter_combinations(parameter, value)
        warnings.extend(combination_warnings)
        
        return ValidationResult(
            safe=len(blockers) == 0,
            warnings=warnings,
            blockers=blockers,
            recommendations=recommendations
        )
    
    def _validate_parameter_combinations(self, parameter: str, value: float) -> List[str]:
        """Check for potentially dangerous parameter combinations."""
        warnings = []
        
        # Example: High resonance + high cutoff can damage speakers
        if parameter == "filter_resonance" and value > 0.8:
            current_cutoff = self.current_state.get("filter_cutoff", 0.5)
            if current_cutoff > 0.8:
                warnings.append("High resonance + high cutoff may damage speakers")
        
        return warnings
    
    def send_parameter_change(self, parameter: str, value: float):
        """Send parameter change using appropriate protocol."""
        # Validate safety first
        validation = self.validate_parameter_safety(parameter, value)
        if not validation.safe:
            raise ValueError(f"Unsafe parameter change: {', '.join(validation.blockers)}")
        
        # Log warnings
        for warning in validation.warnings:
            logger.warning(f"Parameter warning: {warning}")
        
        param_config = self.parameter_map.get(parameter)
        if not param_config:
            raise ValueError(f"Unknown parameter: {parameter}")
        
        if self.mock_mode:
            logger.info(f"🔧 Mock: {self.synthesizer_type} {parameter} = {value}")
            self.current_state[parameter] = value
            return
        
        # Send using appropriate protocol
        if param_config.protocol == MIDIProtocol.SYSEX:
            self._send_sysex_parameter(param_config.id, value)
        elif param_config.protocol == MIDIProtocol.CC:
            self._send_cc_parameter(param_config.id, value)
        else:
            raise ValueError(f"Unsupported protocol: {param_config.protocol}")
        
        # Update state
        self.current_state[parameter] = value
        logger.info(f"✅ {self.synthesizer_type} {parameter} set to {value}")
    
    def _send_sysex_parameter(self, parameter_id: Union[int, List[int]], value: float):
        """Send SysEx parameter change."""
        sysex_data = self.build_sysex_message(parameter_id, value)
        sysex_msg = mido.Message('sysex', data=sysex_data)
        self.output_port.send(sysex_msg)
    
    def _send_cc_parameter(self, cc_number: int, value: float):
        """Send Control Change message."""
        cc_value = int(value * 127)  # Convert 0.0-1.0 to 0-127
        cc_msg = mido.Message('control_change', control=cc_number, value=cc_value)
        self.output_port.send(cc_msg)
    
    def get_current_state(self) -> Dict[str, float]:
        """Get current synthesizer parameter state."""
        return self.current_state.copy()
    
    def emergency_stop(self):
        """Emergency stop - send all sound off."""
        if self.mock_mode:
            logger.info(f"🔧 Mock: Emergency stop for {self.synthesizer_type}")
            return
            
        # Send All Sound Off (CC 120)
        all_sound_off = mido.Message('control_change', control=120, value=0)
        self.output_port.send(all_sound_off)
        logger.info(f"🛑 Emergency stop sent to {self.synthesizer_type}")
    
    def close(self):
        """Close MIDI connections."""
        if not self.mock_mode:
            if self.output_port:
                self.output_port.close()
            if self.input_port:
                self.input_port.close()
        logger.info(f"Closed MIDI connections for {self.synthesizer_type}")