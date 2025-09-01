# System Architecture

## Executive Summary

The AI Agent System for Synthesizer Control implements a **hierarchical multi-agent architecture** that bridges natural language user intent with hardware-specific MIDI/SysEx control protocols. The system optimizes for extensibility, safety, and performance through modular design patterns.

## Multi-Tier LLM Architecture

### Tier 1: High-Level Planning Agent
**Primary LLM**: Claude Sonnet 4, Gemini Pro 2.5  
**Responsibilities**:
- Natural language intent understanding and parsing
- Task decomposition and workflow orchestration  
- User safety validation and confirmation dialogs
- Context management across multi-turn conversations
- Error handling and user feedback coordination

**Example Intent Processing**:
```
User: "Make the bass sound warmer and punchier"
Planning Agent Output:
- Task: Adjust bass timbral characteristics
- Parameters: Filter cutoff (increase), Resonance (moderate increase), Envelope attack (slight decrease)
- Target Hardware: [Detected from context or explicitly specified]
- Safety Check: Parameters within safe ranges
- Execution Plan: Sequential parameter updates with monitoring
```

### Tier 2: Domain Specialist Worker Agents  
**LLMs**: Claude Haiku, Gemini Flash++, limited Sonnet 4  
**Specialization Areas**:
- **Roland Family Agent**: Vintage analog synthesis patterns, DCO characteristics
- **Moog Family Agent**: Modern analog synthesis, ladder filter behaviors
- **Elektron Family Agent**: Digital synthesis, sequencer control, pattern management

**Specialist Agent Functions**:
```typescript
interface SpecialistAgent {
  validateParameters(params: ParameterSet): ValidationResult;
  optimizeForHardware(intent: UserIntent): HardwareCommands;
  provideSafetyConstraints(): SafetyLimits;
  translateToHardwareProtocol(params: ParameterSet): MIDICommands;
}
```

### Tier 3: Hardware Abstraction Layer
**Implementation**: TypeScript MCP Server + Python MIDI Drivers  
**Components**:
- **MCP Tools**: RESTful interface for synthesizer control
- **Python MIDI Layer**: Real-time MIDI/SysEx communication
- **Hardware State Management**: Parameter monitoring and synchronization
- **Safety Enforcement**: Physical parameter limiting and emergency stops

## Communication Flow Patterns

### Primary Workflow: Intent → Execution → Feedback

```mermaid
graph TD
    A[User Natural Language Input] --> B[Planning Agent]
    B --> C[Intent Analysis & Decomposition]
    C --> D[Specialist Agent Selection]
    D --> E[Parameter Validation & Safety Check]
    E --> F[Hardware Command Generation]
    F --> G[MCP Tool Execution]
    G --> H[Python MIDI Driver]
    H --> I[Hardware Control]
    I --> J[State Monitoring & Feedback]
    J --> K[User Response]
```

### Error Handling and Recovery Patterns

**Graceful Degradation Strategy**:
1. **Hardware Unavailable**: Simulate responses for development/testing
2. **LLM Service Interruption**: Fall back to lower-cost LLM or cached responses  
3. **MIDI Communication Failure**: Retry with exponential backoff, alert user
4. **Parameter Validation Failure**: Suggest corrected values, request user confirmation

## Component Architecture Details

### MCP Server Implementation

**Core Server Structure**:
```typescript
// core/mcp-server/src/server.ts
import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";

export class SynthesizerMCPServer {
  private server: McpServer;
  private synthesizerFactory: SynthesizerDriverFactory;
  private safetyValidator: SafetyValidator;
  
  constructor() {
    this.server = new McpServer({
      name: "synthesizer-control",
      version: "1.0.0"
    });
    this.registerTools();
    this.registerResources();
  }
  
  private registerTools() {
    this.server.registerTool("control-synthesizer", {
      title: "Synthesizer Parameter Control",
      description: "Control synthesizer parameters via MIDI/SysEx",
      inputSchema: SynthesizerControlSchema
    }, this.handleSynthesizerControl.bind(this));
    
    this.server.registerTool("load-patch", {
      title: "Load Synthesizer Patch", 
      description: "Load preset patch to synthesizer",
      inputSchema: PatchLoadSchema
    }, this.handlePatchLoad.bind(this));
  }
}
```

**Tool Registration Patterns**:
- **control-synthesizer**: Primary parameter control interface
- **load-patch**: Patch management and preset loading
- **get-synthesizer-state**: Real-time hardware status queries
- **send-sysex**: Direct SysEx message transmission for advanced users
- **midi-learn**: MIDI controller learning and CC mapping

### Python MIDI Communication Architecture

**Dual Library Strategy**:
- **mido**: High-level MIDI operations, SysEx construction, patch management
- **python-rtmidi**: Low-latency real-time operations, monitoring, performance-critical paths

```python
# core/hardware-abstraction/midi-communication/controller.py
import mido
import rtmidi
from abc import ABC, abstractmethod

class SynthesizerController(ABC):
    def __init__(self, synthesizer_type: str, port_name: str = None):
        self.synthesizer_type = synthesizer_type
        self.output_port = self.connect_output_port(port_name)
        self.input_port = self.connect_input_port(port_name) 
        self.parameter_map = self.load_parameter_map(synthesizer_type)
        self.safety_constraints = self.load_safety_constraints(synthesizer_type)
    
    @abstractmethod
    def build_sysex_message(self, parameter_id: int, value: float) -> list:
        """Build synthesizer-specific SysEx message"""
        pass
    
    @abstractmethod  
    def parse_sysex_response(self, sysex_data: list) -> dict:
        """Parse synthesizer-specific SysEx responses"""
        pass
    
    def send_parameter_change(self, parameter: str, value: float):
        """Send parameter change using appropriate protocol"""
        # Validate parameter safety
        if not self.validate_parameter_safety(parameter, value):
            raise SafetyViolationError(f"Parameter {parameter}={value} violates safety constraints")
        
        param_config = self.parameter_map.get(parameter)
        if param_config["protocol"] == "sysex":
            self.send_sysex_parameter(param_config["id"], value)
        elif param_config["protocol"] == "cc":
            self.send_cc(param_config["channel"], param_config["controller"], value)
```

### Hardware-Specific Driver Implementation

**Juno-106 Example**:
```python
# synthesizers/roland/juno-106/sysex/driver.py
class Juno106Driver(SynthesizerController):
    """Roland Juno-106 hardware driver with SysEx control"""
    
    SYSEX_ID = [0x41, 0x36, 0x00, 0x23, 0x20, 0x01]  # Roland Juno-106 SysEx header
    
    PARAMETER_MAP = {
        "lfo_rate": {"id": 0x0E, "range": [0, 127], "scaling": "linear"},
        "vcf_frequency": {"id": 0x13, "range": [0, 127], "scaling": "exponential"},  
        "vcf_resonance": {"id": 0x14, "range": [0, 127], "scaling": "linear"},
        "vca_attack": {"id": 0x15, "range": [0, 127], "scaling": "exponential"}
    }
    
    def build_sysex_message(self, parameter_id: int, value: float) -> list:
        """Build Juno-106 SysEx parameter change message"""
        scaled_value = self.scale_parameter_value(parameter_id, value)
        return self.SYSEX_ID + [parameter_id, scaled_value, 0xF7]
    
    def set_filter_cutoff(self, value: float):
        """Set VCF frequency with Juno-106 specific characteristics"""
        # Apply Juno-106 specific scaling curve
        scaled_value = self.apply_juno_filter_curve(value)
        self.send_sysex_parameter(0x13, scaled_value)
        
    def apply_juno_filter_curve(self, linear_value: float) -> float:
        """Apply Juno-106's exponential filter response curve"""
        # Juno-106 has exponential filter response, not linear
        import math
        return (math.exp(linear_value * 4) - 1) / (math.exp(4) - 1)
```

## Multi-LLM Orchestration Patterns

### Intelligent LLM Routing

**Cost Optimization Strategy**:
Based on research showing 37-46% cost reduction through intelligent LLM routing, the system implements dynamic LLM selection:

```typescript
// core/llm-orchestration/router.ts
class LLMOrchestrator {
  private adapters: Map<string, LLMAdapter>;
  private costMatrix: CostMatrix;
  private latencyProfiles: LatencyProfiles;
  
  async routeRequest(request: LLMRequest): Promise<LLMResponse> {
    const complexity = this.assessComplexity(request);
    const urgency = this.assessUrgency(request);
    const context = this.getContextRequirements(request);
    
    // Route simple parameter changes to fast, cheap models
    if (complexity === 'simple' && urgency === 'high') {
      return await this.adapters.get('gemini-flash').processRequest(request);
    }
    
    // Route complex multi-parameter coordination to capable models  
    if (complexity === 'complex' || context === 'multi-synthesizer') {
      return await this.adapters.get('claude-sonnet-4').processRequest(request);
    }
    
    // Default to balanced cost/performance option
    return await this.adapters.get('gemini-pro-2.5').processRequest(request);
  }
}
```

### Parallel Agent Coordination

**Multi-Agent Processing Pattern**:
```typescript
class SynthesizerAgentCoordinator {
  async processComplexRequest(request: SynthesizerRequest): Promise<SynthesizerResponse> {
    // Decompose request into parallel tasks by synthesizer family
    const tasks = this.decomposeByFamily(request);
    
    // Execute specialist agents in parallel
    const agentPromises = tasks.map(async task => {
      const specialist = this.getSpecialistAgent(task.family);
      return {
        family: task.family,
        result: await specialist.processRequest(task)
      };
    });
    
    const results = await Promise.all(agentPromises);
    
    // Coordinate and synchronize results across synthesizers
    return this.coordinateResults(results);
  }
}
```

## Hierarchical Context System

### Prompt Inheritance Architecture

**Three-Layer Context Compilation**:

```
Context Layers:
├── General (Universal synthesizer knowledge)
│   ├── MIDI fundamentals and protocols
│   ├── Synthesis basics and terminology  
│   └── Universal safety guidelines
├── Family (Manufacturer-specific patterns)
│   ├── Roland: DCO characteristics, SysEx patterns
│   ├── Moog: Ladder filters, analog behaviors
│   └── Elektron: Digital synthesis, sequencer control
└── Specific (Individual synthesizer details)
    ├── Parameter maps and ranges
    ├── Hardware-specific quirks and limitations
    └── Optimal parameter combinations
```

**Context Compilation Implementation**:
```typescript
class PromptContextManager {
  async buildContextForSynthesizer(synthesizer: string): Promise<PromptContext> {
    const [manufacturer, model] = synthesizer.split('-');
    
    // Load hierarchical contexts
    const generalContext = await this.loadGeneralContext();
    const familyContext = await this.loadFamilyContext(manufacturer); 
    const specificContext = await this.loadSpecificContext(synthesizer);
    
    // Compile with inheritance rules (specific overrides family overrides general)
    return this.compileInheritedContext({
      general: generalContext,
      family: familyContext,
      specific: specificContext
    });
  }
}
```

## Safety and Security Architecture

### Multi-Layer Safety Validation

**Defense in Depth Strategy**:

1. **Intent Layer Validation**: Validate user requests don't contain harmful intent
2. **Parameter Layer Validation**: Check all parameters against safe ranges
3. **Hardware Layer Validation**: Enforce physical hardware limitations
4. **Monitoring Layer**: Continuous parameter monitoring with automatic intervention

```typescript
class SafetyValidator {
  async validateParameterChange(
    synthesizer: string,
    parameter: string, 
    value: number,
    currentState: HardwareState
  ): Promise<ValidationResult> {
    
    // Load synthesizer-specific safety constraints
    const constraints = await this.loadSafetyConstraints(synthesizer);
    const paramConstraint = constraints[parameter];
    
    // Multi-layer validation
    const checks = await Promise.all([
      this.validateRange(value, paramConstraint.range),
      this.validateRate(parameter, value, currentState.lastChange),
      this.validateCombination(parameter, value, currentState.parameters),
      this.validateHardwareLimits(synthesizer, parameter, value)
    ]);
    
    return {
      safe: checks.every(check => check.passed),
      warnings: checks.flatMap(check => check.warnings),
      blockers: checks.flatMap(check => check.blockers),
      recommendations: this.generateSafeRecommendations(parameter, value, constraints)
    };
  }
}
```

## Performance and Scalability Patterns

### Real-Time Performance Optimization

**Latency Minimization Strategies**:
- **MIDI Communication**: Sub-10ms latency through rtmidi direct hardware access
- **Parameter Caching**: In-memory state synchronization to avoid redundant hardware queries
- **Batch Operations**: Group multiple parameter changes into single SysEx messages
- **Predictive Preloading**: Anticipate likely parameter changes based on user patterns

```python
class RealTimeMIDIHandler:
    def __init__(self):
        self.rtmidi_out = rtmidi.MidiOut()
        self.parameter_cache = {}
        self.batch_queue = []
        
    async def optimized_parameter_change(self, parameter: str, value: float):
        """Optimized parameter change with caching and batching"""
        
        # Skip if value unchanged (reduces MIDI traffic)
        if self.parameter_cache.get(parameter) == value:
            return
            
        # Add to batch queue for efficiency
        self.batch_queue.append((parameter, value))
        
        # Process batch if queue size threshold reached or timeout
        if len(self.batch_queue) >= 8 or self.time_since_last_batch() > 0.05:
            await self.process_batch_queue()
```

### Scalability Architecture

**Horizontal Scaling Patterns**:
- **Multi-Synthesizer Support**: Independent driver instances per hardware unit
- **Distributed LLM Processing**: Load balancing across multiple LLM providers
- **Modular Component Architecture**: Independent scaling of MCP server, MIDI layer, and LLM orchestration

---

**Next Section**: [Implementation Guide](./implementation.md) - Detailed step-by-step implementation instructions.