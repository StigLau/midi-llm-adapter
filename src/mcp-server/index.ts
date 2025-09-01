#!/usr/bin/env node

import { Server } from '@modelcontextprotocol/sdk/server/index.js';
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js';
import {
  CallToolRequestSchema,
  ListToolsRequestSchema,
  Tool,
} from '@modelcontextprotocol/sdk/types.js';

// Types for synthesizer operations
interface SynthesizerControlRequest {
  synthesizer: string;
  command: string;
  parameters?: Record<string, any>;
}

interface ParameterChangeRequest {
  synthesizer: string;
  parameter: string;
  value: number;
}

interface PatchLoadRequest {
  synthesizer: string;
  patch_name: string;
  patch_data?: any;
}

// MCP Server for MIDI-LLM
class MIDILLMServer {
  private server: Server;

  constructor() {
    this.server = new Server(
      {
        name: 'midi-llm-server',
        version: '1.0.0',
      },
      {
        capabilities: {
          tools: {},
        },
      }
    );

    this.setupToolHandlers();
    this.setupErrorHandling();
  }

  private setupToolHandlers() {
    // Control synthesizer through natural language
    this.server.setRequestHandler(ListToolsRequestSchema, async () => {
      return {
        tools: [
          {
            name: 'control_synthesizer',
            description: 'Control synthesizer parameters via natural language commands',
            inputSchema: {
              type: 'object',
              properties: {
                synthesizer: {
                  type: 'string',
                  description: 'Synthesizer model (e.g., juno-106, grandmother, digitakt)',
                },
                command: {
                  type: 'string',
                  description: 'Natural language command for synthesizer control',
                },
                parameters: {
                  type: 'object',
                  description: 'Optional specific parameter values',
                },
              },
              required: ['synthesizer', 'command'],
            },
          },
          {
            name: 'set_parameter',
            description: 'Set specific synthesizer parameter to exact value',
            inputSchema: {
              type: 'object',
              properties: {
                synthesizer: {
                  type: 'string',
                  description: 'Synthesizer model',
                },
                parameter: {
                  type: 'string',
                  description: 'Parameter name (e.g., filter_cutoff, resonance)',
                },
                value: {
                  type: 'number',
                  description: 'Parameter value (0.0 to 1.0)',
                },
              },
              required: ['synthesizer', 'parameter', 'value'],
            },
          },
          {
            name: 'load_patch',
            description: 'Load preset patch to synthesizer',
            inputSchema: {
              type: 'object',
              properties: {
                synthesizer: {
                  type: 'string',
                  description: 'Synthesizer model',
                },
                patch_name: {
                  type: 'string',
                  description: 'Patch/preset name',
                },
                patch_data: {
                  type: 'object',
                  description: 'Optional patch data for custom patches',
                },
              },
              required: ['synthesizer', 'patch_name'],
            },
          },
          {
            name: 'get_synthesizer_state',
            description: 'Get current state and parameters from synthesizer',
            inputSchema: {
              type: 'object',
              properties: {
                synthesizer: {
                  type: 'string',
                  description: 'Synthesizer model',
                },
              },
              required: ['synthesizer'],
            },
          },
        ] as Tool[],
      };
    });

    this.server.setRequestHandler(CallToolRequestSchema, async (request) => {
      const { name, arguments: args } = request.params;

      try {
        switch (name) {
          case 'control_synthesizer':
            return await this.handleSynthesizerControl(args as SynthesizerControlRequest);
          
          case 'set_parameter':
            return await this.handleParameterChange(args as ParameterChangeRequest);
            
          case 'load_patch':
            return await this.handlePatchLoad(args as PatchLoadRequest);
            
          case 'get_synthesizer_state':
            return await this.handleGetState(args as { synthesizer: string });
            
          default:
            throw new Error(`Unknown tool: ${name}`);
        }
      } catch (error) {
        return {
          content: [
            {
              type: 'text',
              text: `Error: ${error instanceof Error ? error.message : String(error)}`,
            },
          ],
        };
      }
    });
  }

  private async handleSynthesizerControl(args: SynthesizerControlRequest) {
    // This will delegate to Python MIDI driver
    // For now, return mock response
    return {
      content: [
        {
          type: 'text',
          text: `Synthesizer Control Request:
Synthesizer: ${args.synthesizer}
Command: ${args.command}
Parameters: ${JSON.stringify(args.parameters || {}, null, 2)}

Status: Ready to implement MIDI driver integration`,
        },
      ],
    };
  }

  private async handleParameterChange(args: ParameterChangeRequest) {
    // Validate parameter value
    if (args.value < 0 || args.value > 1) {
      throw new Error(`Parameter value must be between 0.0 and 1.0, got ${args.value}`);
    }

    return {
      content: [
        {
          type: 'text',
          text: `Parameter Change:
Synthesizer: ${args.synthesizer}
Parameter: ${args.parameter}
Value: ${args.value}

Status: Ready to implement MIDI driver integration`,
        },
      ],
    };
  }

  private async handlePatchLoad(args: PatchLoadRequest) {
    return {
      content: [
        {
          type: 'text',
          text: `Patch Load Request:
Synthesizer: ${args.synthesizer}
Patch: ${args.patch_name}

Status: Ready to implement patch management system`,
        },
      ],
    };
  }

  private async handleGetState(args: { synthesizer: string }) {
    return {
      content: [
        {
          type: 'text',
          text: `Synthesizer State Query:
Synthesizer: ${args.synthesizer}

Status: Ready to implement state monitoring system`,
        },
      ],
    };
  }

  private setupErrorHandling() {
    this.server.onerror = (error) => {
      console.error('[MCP Server Error]', error);
    };

    process.on('SIGINT', async () => {
      await this.server.close();
      process.exit(0);
    });
  }

  async start() {
    const transport = new StdioServerTransport();
    await this.server.connect(transport);
    console.error('MIDI-LLM MCP Server running on stdio');
  }
}

// Start the server
if (import.meta.url === `file://${process.argv[1]}`) {
  const server = new MIDILLMServer();
  server.start().catch((error) => {
    console.error('Failed to start server:', error);
    process.exit(1);
  });
}