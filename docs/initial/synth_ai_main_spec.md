# AI Agent System for Synthesizer Control

## Project Overview

A sophisticated multi-tier LLM system for controlling synthesizers and groove boxes through natural language interfaces. The system bridges high-level user intent with low-level hardware control through Model Context Protocol (MCP) servers and Python MIDI/SysEx communication.

## Quick Start

```bash
# Clone and setup
git clone [repository-url]
cd synthesizer-ai-control
npm install
pip install -r requirements.txt

# Start MCP server
npm run start:mcp

# Test basic functionality
npm run test:integration
```

## Documentation Structure

- **[Architecture Overview](./docs/architecture.md)** - System design and component relationships
- **[Implementation Guide](./docs/implementation.md)** - Step-by-step implementation instructions
- **[API Reference](./docs/api-reference.md)** - Complete API documentation
- **[Hardware Specifications](./docs/hardware-specs.md)** - Synthesizer-specific technical details
- **[Extension Guide](./docs/extension-guide.md)** - Adding new synthesizer support
- **[Testing Framework](./docs/testing.md)** - Comprehensive testing strategies
- **[References](./docs/references.md)** - Research sources and citations

## Core Capabilities

### Multi-Tier LLM Architecture
- **High-Level Planning Agent**: Natural language interface and intent understanding
- **Domain Specialist Workers**: Hardware family-specific knowledge and validation
- **Hardware Abstraction Layer**: MCP tools and Python MIDI communication

### Supported Hardware
- **Roland**: Juno 106 (with extensible Roland family patterns)
- **Moog**: Grandmother, Sub 37 (modern Moog synthesis capabilities)
- **Elektron**: Digitakt, Digitone (comprehensive sequencer control)

### Key Features
- Natural language synthesizer control
- Real-time parameter monitoring and feedback
- Multi-vendor hardware abstraction
- Extensible architecture for new synthesizer families
- Safety protocols and parameter validation
- Continuous system adaptation and optimization

## Project Structure

```
synthesizer-ai-control/
├── README.md                      # This file
├── docs/                          # Complete documentation set
│   ├── architecture.md
│   ├── implementation.md
│   ├── api-reference.md
│   ├── hardware-specs.md
│   ├── extension-guide.md
│   ├── testing.md
│   └── references.md
├── core/                          # Core system components
│   ├── mcp-server/               # TypeScript MCP server
│   ├── hardware-abstraction/     # Python MIDI layer
│   └── llm-orchestration/        # Multi-LLM coordination
├── synthesizers/                  # Hardware-specific modules
│   ├── roland/juno-106/
│   ├── moog/grandmother/
│   ├── moog/sub-37/
│   ├── elektron/digitakt/
│   └── elektron/digitone/
├── interfaces/                    # Developer vs end-user contexts
│   ├── developer/
│   └── end-user/
├── testing/                       # Comprehensive test suite
└── examples/                      # Complete usage examples
```

## System Requirements

### Software Dependencies
- **Node.js** 18+ (for TypeScript MCP server)
- **Python** 3.8+ (for MIDI communication)
- **MIDI Interface** (USB or hardware MIDI ports)

### Hardware Requirements
- Supported synthesizer with MIDI/SysEx capability
- Computer with available USB ports or MIDI interface
- macOS or Linux operating system (primary development platforms)

### LLM Access
- Claude Sonnet 4 (high-level planning)
- Gemini Pro 2.5 or Claude Haiku (worker agents)
- API keys and rate limit considerations

## Development Workflow

### For Claude Code Development
This project is designed for development with Claude Code, enabling iterative system building through AI-assisted development patterns.

```bash
# Initialize with Claude Code
claude-code init synthesizer-ai-control
cd synthesizer-ai-control

# Generate initial project structure
claude-code generate --template mcp-typescript-python

# Iterative development pattern
claude-code develop --component mcp-server
claude-code develop --component midi-layer
claude-code develop --component integration-tests
```

### Manual Development
Traditional development workflow for developers working without Claude Code integration.

```bash
# Setup development environment
npm install
pip install -r requirements.txt

# Development server
npm run dev

# Run tests
npm run test
pytest tests/
```

## Quick Examples

### Basic Parameter Control
```typescript
// Natural language to hardware control
const result = await mcp.call("control-synthesizer", {
  synthesizer: "juno-106",
  command: "Make the bass warmer and add some resonance",
  parameters: {}
});
```

### Direct Parameter Setting
```python
# Direct Python MIDI control
controller = Juno106Controller()
controller.set_filter_cutoff(0.6)  # 60% of maximum
controller.set_resonance(0.3)      # 30% of maximum
```

### Real-time Monitoring
```typescript
// Monitor synthesizer state
const state = await mcp.getResource("synth://hardware-state/juno-106");
console.log(`Current filter cutoff: ${state.filter_cutoff}`);
```

## Contributing

### Adding New Synthesizers
1. Follow the [Extension Guide](./docs/extension-guide.md)
2. Create synthesizer-specific directory structure
3. Implement MIDI driver and parameter maps
4. Add LLM context and safety constraints
5. Submit pull request with tests and documentation

### Development Guidelines
- TypeScript for MCP server components
- Python for MIDI communication layer
- Comprehensive testing for all hardware interfaces
- Documentation updates for all new features
- Security and safety validation for all parameter changes

## License

[License details to be determined based on project requirements]

## Support and Community

- **Issues**: [GitHub Issues](link-to-issues)
- **Discussions**: [GitHub Discussions](link-to-discussions)
- **Documentation**: Complete documentation set in `/docs/`
- **Examples**: Working examples in `/examples/`

---

**Next Steps**: Start with the [Architecture Overview](./docs/architecture.md) to understand the system design, then proceed to the [Implementation Guide](./docs/implementation.md) for step-by-step setup instructions.