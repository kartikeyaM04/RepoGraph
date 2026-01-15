import React, { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import { Node, Edge } from 'reactflow';
import GraphCanvas from '../components/GraphCanvas';
import Sidebar from '../components/Sidebar';
import Chatbot from '../components/Chatbot';
import GraphFilters from '../components/GraphFilters';
import ProgressIndicator from '../components/ProgressIndicator';
import { apiService, FileDetails } from '../services/api';
import { useSSE } from '../hooks/useSSE';
import { filterNodes, GraphFilters as FilterType } from '../utils/filterNodes';

const GraphPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const projectId = parseInt(id || '0');

  const [nodes, setNodes] = useState<Node[]>([]);
  const [edges, setEdges] = useState<Edge[]>([]);
  const [filteredNodes, setFilteredNodes] = useState<Node[]>([]);
  const [filteredEdges, setFilteredEdges] = useState<Edge[]>([]);
  const [selectedFile, setSelectedFile] = useState<FileDetails | null>(null);
  const [chatFileId, setChatFileId] = useState<number | null>(null);
  const [chatFileName, setChatFileName] = useState<string>('');
  const [filters, setFilters] = useState<FilterType>({
    hideNodeModules: false,
    hideTests: false,
    hideStylesheets: false,
  });
  const [searchQuery, setSearchQuery] = useState('');
  const [heatmapEnabled, setHeatmapEnabled] = useState(false);
  const [status, setStatus] = useState('pending');
  const [progress, setProgress] = useState(0);
  const [error, setError] = useState('');
  const [isLoading, setIsLoading] = useState(true);

  const sseUrl = status !== 'complete' && status !== 'failed'
    ? apiService.getProgressStreamURL(projectId)
    : null;
  const { data: sseData } = useSSE(sseUrl);

  useEffect(() => {
    if (sseData) {
      if (sseData.status) {
        setStatus(sseData.status);
      }
      if (sseData.error) {
        setError(sseData.error);
      }
    }
  }, [sseData]);

  useEffect(() => {
    const fetchStatus = async () => {
      try {
        const statusData = await apiService.getProjectStatus(projectId);
        setStatus(statusData.status);
        setProgress(statusData.progress);
        if (statusData.error_message) {
          setError(statusData.error_message);
        }
      } catch (err) {
        setError('Failed to fetch project status');
      }
    };

    fetchStatus();
    const interval = setInterval(fetchStatus, 2000);
    return () => clearInterval(interval);
  }, [projectId]);

  useEffect(() => {
    if (status === 'complete') {
      const fetchGraphData = async () => {
        try {
          const graphData = await apiService.getGraphData(projectId);
          
          const formattedNodes: Node[] = graphData.nodes.map((node) => ({
            id: String(node.id),
            type: 'file',
            data: {
              label: node.file_path.split('/').pop() || node.file_path,
              filePath: node.file_path,
              fileType: node.file_type,
              lineCount: node.line_count,
              heatmapEnabled: heatmapEnabled,
            },
            position: { x: 0, y: 0 },
          }));

          const formattedEdges: Edge[] = graphData.edges.map((edge) => ({
            id: String(edge.id),
            source: String(edge.source_id),
            target: String(edge.target_id),
            data: {
              dependency_type: edge.dependency_type,
            },
          }));

          setNodes(formattedNodes);
          setEdges(formattedEdges);
          setIsLoading(false);
        } catch (err) {
          setError('Failed to load graph data');
          setIsLoading(false);
        }
      };

      fetchGraphData();
    }
  }, [status, projectId]);

  useEffect(() => {
    // Update node data when heatmap changes
    setNodes((prevNodes) =>
      prevNodes.map((node) => ({
        ...node,
        data: {
          ...node.data,
          heatmapEnabled: heatmapEnabled,
        },
      }))
    );
  }, [heatmapEnabled, setNodes]);

  useEffect(() => {
    const filtered = filterNodes(nodes, edges, filters, searchQuery);
    setFilteredNodes(filtered.nodes);
    setFilteredEdges(filtered.edges);
  }, [nodes, edges, filters, searchQuery]);

  const handleNodeClick = async (node: Node) => {
    try {
      const fileId = parseInt(node.id);
      const details = await apiService.getFileDetails(fileId);
      setSelectedFile(details);
    } catch (err) {
      console.error('Failed to fetch file details:', err);
    }
  };

  const handleDependencyClick = async (fileId: number) => {
    try {
      const details = await apiService.getFileDetails(fileId);
      setSelectedFile(details);
    } catch (err) {
      console.error('Failed to fetch file details:', err);
    }
  };

  const handleChatOpen = (fileId: number, fileName: string) => {
    setChatFileId(fileId);
    setChatFileName(fileName);
  };

  if (status !== 'complete') {
    return (
      <div className="min-h-screen bg-gray-100 flex items-center justify-center p-4">
        <ProgressIndicator
          status={status}
          progress={progress}
          errorMessage={error}
        />
      </div>
    );
  }

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-100 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500 mx-auto mb-4" />
          <p className="text-gray-600">Loading graph...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="h-screen flex flex-col">
      <header className="bg-white shadow-sm px-6 py-4 flex justify-between items-center">
        <h1 className="text-2xl font-bold text-gray-900">RepoGraph</h1>
        <a
          href="/"
          className="text-blue-500 hover:text-blue-600"
        >
          New Project
        </a>
      </header>

      <div className="flex-1 flex overflow-hidden">
        <aside className="w-64 bg-white border-r p-4 overflow-y-auto">
          <GraphFilters
            filters={filters}
            onFilterChange={setFilters}
            searchQuery={searchQuery}
            onSearchChange={setSearchQuery}
            heatmapEnabled={heatmapEnabled}
            onHeatmapToggle={setHeatmapEnabled}
          />
        </aside>

        <main className="flex-1">
          <GraphCanvas
            nodes={filteredNodes}
            edges={filteredEdges}
            onNodeClick={handleNodeClick}
          />
        </main>
      </div>

      {selectedFile && (
        <Sidebar
          fileDetails={selectedFile}
          onClose={() => setSelectedFile(null)}
          onDependencyClick={handleDependencyClick}
        />
      )}

      {chatFileId && (
        <Chatbot
          fileId={chatFileId}
          fileName={chatFileName}
          onClose={() => setChatFileId(null)}
        />
      )}
    </div>
  );
};

export default GraphPage;
