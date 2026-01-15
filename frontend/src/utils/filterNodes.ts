import { Node, Edge } from 'reactflow';

export interface GraphFilters {
  hideNodeModules: boolean;
  hideTests: boolean;
  hideStylesheets: boolean;
}

export const filterNodes = (
  nodes: Node[],
  edges: Edge[],
  filters: GraphFilters,
  searchQuery: string
): { nodes: Node[]; edges: Edge[] } => {
  let filteredNodes = [...nodes];

  // Apply filters
  if (filters.hideNodeModules) {
    filteredNodes = filteredNodes.filter(
      (node) => !node.data.filePath?.includes('node_modules')
    );
  }

  if (filters.hideTests) {
    filteredNodes = filteredNodes.filter(
      (node) =>
        !node.data.filePath?.includes('test') &&
        !node.data.filePath?.includes('spec') &&
        !node.data.filePath?.includes('__tests__')
    );
  }

  if (filters.hideStylesheets) {
    filteredNodes = filteredNodes.filter(
      (node) =>
        !node.data.filePath?.endsWith('.css') &&
        !node.data.filePath?.endsWith('.scss') &&
        !node.data.filePath?.endsWith('.less')
    );
  }

  // Apply search query
  if (searchQuery) {
    const query = searchQuery.toLowerCase();
    filteredNodes = filteredNodes.filter((node) =>
      node.data.filePath?.toLowerCase().includes(query)
    );
  }

  // Get IDs of visible nodes
  const visibleNodeIds = new Set(filteredNodes.map((node) => node.id));

  // Filter edges to only include those between visible nodes
  const filteredEdges = edges.filter(
    (edge) => visibleNodeIds.has(edge.source) && visibleNodeIds.has(edge.target)
  );

  return { nodes: filteredNodes, edges: filteredEdges };
};
