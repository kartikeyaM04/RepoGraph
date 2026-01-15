import React from 'react';
import { Handle, Position } from 'reactflow';

interface FileNodeProps {
  data: {
    label: string;
    filePath: string;
    fileType: 'frontend' | 'backend' | 'config' | 'model' | 'other';
    lineCount: number;
    heatmapEnabled?: boolean;
  };
}

const FileNode: React.FC<FileNodeProps> = ({ data }) => {
  const getNodeColor = () => {
    switch (data.fileType) {
      case 'frontend':
        return 'bg-blue-500';
      case 'backend':
        return 'bg-green-500';
      case 'config':
        return 'bg-yellow-500';
      case 'model':
        return 'bg-purple-500';
      default:
        return 'bg-gray-500';
    }
  };

  const getNodeSize = () => {
    if (!data.heatmapEnabled) {
      return { width: 'auto', height: 'auto', padding: '0.5rem 1rem' };
    }

    // Scale node size based on line count
    // Min: 60px, Max: 200px
    const minSize = 60;
    const maxSize = 200;
    const minLines = 10;
    const maxLines = 1000;

    const normalizedLines = Math.min(Math.max(data.lineCount, minLines), maxLines);
    const size = minSize + ((normalizedLines - minLines) / (maxLines - minLines)) * (maxSize - minSize);

    return {
      width: `${size}px`,
      height: `${size}px`,
      padding: '0.5rem',
      display: 'flex',
      flexDirection: 'column' as const,
      justifyContent: 'center',
      alignItems: 'center',
    };
  };

  return (
    <div
      className={`${getNodeColor()} text-white rounded-lg shadow-lg cursor-pointer hover:shadow-xl transition-shadow`}
      style={getNodeSize()}
    >
      <Handle type="target" position={Position.Top} />
      <div className="text-sm font-semibold truncate max-w-full text-center">
        {data.label}
      </div>
      <div className="text-xs opacity-80 mt-1 text-center">
        {data.lineCount} lines
      </div>
      <Handle type="source" position={Position.Bottom} />
    </div>
  );
};

export default FileNode;
