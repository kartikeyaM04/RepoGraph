import React, { useCallback, useMemo, useState } from 'react';
import ReactFlow, {
  Node,
  Edge,
  Controls,
  MiniMap,
  Background,
  useNodesState,
  useEdgesState,
  ConnectionLineType,
  MarkerType,
} from 'reactflow';
import 'reactflow/dist/style.css';
import FileNode from './FileNode';
import { calculateLayout } from '../utils/layoutEngine';

interface GraphCanvasProps {
  nodes: Node[];
  edges: Edge[];
  onNodeClick?: (node: Node) => void;
}

const GraphCanvas: React.FC<GraphCanvasProps> = ({ nodes, edges, onNodeClick }) => {
  const [nodesState, setNodes, onNodesChange] = useNodesState(nodes);
  const [edgesState, setEdges, onEdgesChange] = useEdgesState(edges);
  const [isLayouting, setIsLayouting] = useState(false);

  // Apply layout on initial load
  React.useEffect(() => {
    const applyLayout = async () => {
      if (nodes.length > 0) {
        setIsLayouting(true);
        const { nodes: layoutedNodes, edges: layoutedEdges } = await calculateLayout(nodes, edges);
        setNodes(layoutedNodes);
        setEdges(layoutedEdges);
        setIsLayouting(false);
      }
    };
    applyLayout();
  }, [nodes.length]); // Only run when nodes count changes

  // Update edges when props change
  React.useEffect(() => {
    // Process edges to add styling based on type
    const styledEdges = edges.map(edge => ({
      ...edge,
      animated: edge.data?.dependency_type === 'bridge' || edge.data?.dependency_type === 'api_call',
      style: {
        stroke: edge.data?.dependency_type === 'bridge' ? '#F59E0B' : '#6B7280',
        strokeWidth: 2,
        strokeDasharray: edge.data?.dependency_type === 'bridge' || edge.data?.dependency_type === 'api_call' ? '5,5' : undefined,
      },
      markerEnd: {
        type: MarkerType.ArrowClosed,
        color: edge.data?.dependency_type === 'bridge' ? '#F59E0B' : '#6B7280',
      },
      label: edge.data?.dependency_type,
      labelStyle: { fontSize: 10, fill: '#6B7280' },
    }));
    setEdges(styledEdges);
  }, [edges]);

  const handleRelayout = useCallback(async () => {
    setIsLayouting(true);
    const { nodes: layoutedNodes, edges: layoutedEdges } = await calculateLayout(nodesState, edgesState);
    setNodes(layoutedNodes);
    setEdges(layoutedEdges);
    setIsLayouting(false);
  }, [nodesState, edgesState, setNodes, setEdges]);

  const nodeTypes = useMemo(() => ({ file: FileNode }), []);

  const handleNodeClick = useCallback(
    (_event: React.MouseEvent, node: Node) => {
      if (onNodeClick) {
        onNodeClick(node);
      }
    },
    [onNodeClick]
  );

  return (
    <div className="w-full h-full relative">
      {isLayouting && (
        <div className="absolute top-4 left-1/2 transform -translate-x-1/2 bg-blue-500 text-white px-4 py-2 rounded-lg shadow-lg z-10">
          Calculating layout...
        </div>
      )}
      <button
        onClick={handleRelayout}
        className="absolute top-4 right-4 bg-white px-4 py-2 rounded-lg shadow-lg hover:bg-gray-100 z-10"
        disabled={isLayouting}
      >
        Re-layout
      </button>
      <ReactFlow
        nodes={nodesState}
        edges={edgesState}
        onNodesChange={onNodesChange}
        onEdgesChange={onEdgesChange}
        onNodeClick={handleNodeClick}
        nodeTypes={nodeTypes}
        connectionLineType={ConnectionLineType.SmoothStep}
        fitView
        attributionPosition="bottom-left"
      >
        <Background />
        <Controls />
        <MiniMap
          nodeColor={(node) => {
            const fileType = node.data?.fileType;
            switch (fileType) {
              case 'frontend':
                return '#3B82F6';
              case 'backend':
                return '#10B981';
              case 'config':
                return '#F59E0B';
              case 'model':
                return '#8B5CF6';
              default:
                return '#6B7280';
            }
          }}
          position="bottom-right"
        />
      </ReactFlow>
    </div>
  );
};

export default GraphCanvas;
