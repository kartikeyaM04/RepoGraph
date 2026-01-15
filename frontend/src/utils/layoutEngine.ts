import ELK from 'elkjs/lib/elk.bundled.js';
import { Node, Edge } from 'reactflow';

const elk = new ELK();

const elkOptions = {
  'elk.algorithm': 'layered',
  'elk.direction': 'DOWN',
  'elk.spacing.nodeNode': '80',
  'elk.layered.spacing.nodeNodeBetweenLayers': '100',
  'elk.layered.nodePlacement.strategy': 'SIMPLE',
};

export interface LayoutOptions {
  algorithm?: 'layered' | 'force' | 'mrtree';
  direction?: 'DOWN' | 'RIGHT' | 'UP' | 'LEFT';
  spacing?: {
    node: number;
    rank: number;
  };
}

export const calculateLayout = async (
  nodes: Node[],
  edges: Edge[],
  options: LayoutOptions = {}
): Promise<{ nodes: Node[]; edges: Edge[] }> => {
  const graph = {
    id: 'root',
    layoutOptions: {
      ...elkOptions,
      'elk.algorithm': options.algorithm || 'layered',
      'elk.direction': options.direction || 'DOWN',
      'elk.spacing.nodeNode': String(options.spacing?.node || 80),
      'elk.layered.spacing.nodeNodeBetweenLayers': String(options.spacing?.rank || 100),
    },
    children: nodes.map((node) => ({
      id: node.id,
      width: 200,
      height: 80,
    })),
    edges: edges.map((edge) => ({
      id: edge.id,
      sources: [edge.source],
      targets: [edge.target],
    })),
  };

  try {
    const layout = await elk.layout(graph);

    const layoutedNodes = nodes.map((node) => {
      const layoutNode = layout.children?.find((n) => n.id === node.id);
      return {
        ...node,
        position: {
          x: layoutNode?.x || 0,
          y: layoutNode?.y || 0,
        },
      };
    });

    return { nodes: layoutedNodes, edges };
  } catch (error) {
    console.error('Layout calculation failed:', error);
    return { nodes, edges };
  }
};
