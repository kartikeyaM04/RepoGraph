import React, { useEffect } from 'react';
import Prism from 'prismjs';
import 'prismjs/themes/prism-tomorrow.css';
import 'prismjs/components/prism-python';
import 'prismjs/components/prism-javascript';
import 'prismjs/components/prism-typescript';
import 'prismjs/components/prism-jsx';
import 'prismjs/components/prism-tsx';
import { FileDetails } from '../services/api';

interface SidebarProps {
  fileDetails: FileDetails | null;
  onClose: () => void;
  onDependencyClick?: (fileId: number) => void;
}

const Sidebar: React.FC<SidebarProps> = ({ fileDetails, onClose, onDependencyClick }) => {
  useEffect(() => {
    if (fileDetails) {
      Prism.highlightAll();
    }
  }, [fileDetails]);

  useEffect(() => {
    const handleEscape = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        onClose();
      }
    };

    document.addEventListener('keydown', handleEscape);
    return () => document.removeEventListener('keydown', handleEscape);
  }, [onClose]);

  if (!fileDetails) return null;

  const getLanguage = (filePath: string) => {
    if (filePath.endsWith('.py')) return 'python';
    if (filePath.endsWith('.js')) return 'javascript';
    if (filePath.endsWith('.ts')) return 'typescript';
    if (filePath.endsWith('.jsx')) return 'jsx';
    if (filePath.endsWith('.tsx')) return 'tsx';
    return 'javascript';
  };

  return (
    <>
      <div
        className="fixed inset-0 bg-black bg-opacity-50 z-40"
        onClick={onClose}
      />
      <div className="fixed right-0 top-0 h-full w-96 bg-white shadow-2xl z-50 overflow-y-auto animate-slide-in">
        <div className="p-6">
          <div className="flex justify-between items-start mb-4">
            <h2 className="text-xl font-bold text-gray-900 break-words">
              {fileDetails.file_path}
            </h2>
            <button
              onClick={onClose}
              className="text-gray-500 hover:text-gray-700 text-2xl"
            >
              ×
            </button>
          </div>

          {fileDetails.ai_purpose && (
            <div className="mb-6">
              <h3 className="text-sm font-semibold text-gray-700 mb-2">Purpose</h3>
              <p className="text-sm text-gray-600">{fileDetails.ai_purpose}</p>
            </div>
          )}

          {fileDetails.ai_complexity_score && (
            <div className="mb-6">
              <h3 className="text-sm font-semibold text-gray-700 mb-2">Complexity</h3>
              <div className="flex items-center space-x-2">
                <div className="flex-1 bg-gray-200 rounded-full h-2">
                  <div
                    className={`h-2 rounded-full ${
                      fileDetails.ai_complexity_score <= 3
                        ? 'bg-green-500'
                        : fileDetails.ai_complexity_score <= 7
                        ? 'bg-yellow-500'
                        : 'bg-red-500'
                    }`}
                    style={{ width: `${fileDetails.ai_complexity_score * 10}%` }}
                  />
                </div>
                <span className="text-sm text-gray-600">
                  {fileDetails.ai_complexity_score}/10
                </span>
              </div>
            </div>
          )}

          <div className="mb-6">
            <h3 className="text-sm font-semibold text-gray-700 mb-2">
              Inward Dependencies ({fileDetails.inward_dependencies.length})
            </h3>
            <div className="space-y-1">
              {fileDetails.inward_dependencies.map((dep) => (
                <button
                  key={dep.id}
                  onClick={() => onDependencyClick?.(dep.id)}
                  className="block w-full text-left text-sm text-blue-600 hover:text-blue-800 hover:bg-blue-50 px-2 py-1 rounded"
                >
                  {dep.file_path}
                </button>
              ))}
              {fileDetails.inward_dependencies.length === 0 && (
                <p className="text-sm text-gray-400">No inward dependencies</p>
              )}
            </div>
          </div>

          <div className="mb-6">
            <h3 className="text-sm font-semibold text-gray-700 mb-2">
              Outward Dependencies ({fileDetails.outward_dependencies.length})
            </h3>
            <div className="space-y-1">
              {fileDetails.outward_dependencies.map((dep) => (
                <button
                  key={dep.id}
                  onClick={() => onDependencyClick?.(dep.id)}
                  className="block w-full text-left text-sm text-blue-600 hover:text-blue-800 hover:bg-blue-50 px-2 py-1 rounded"
                >
                  {dep.file_path}
                </button>
              ))}
              {fileDetails.outward_dependencies.length === 0 && (
                <p className="text-sm text-gray-400">No outward dependencies</p>
              )}
            </div>
          </div>

          <div className="mb-6">
            <h3 className="text-sm font-semibold text-gray-700 mb-2">Code Snippet</h3>
            <div className="bg-gray-900 rounded-lg overflow-hidden">
              <pre className="text-xs">
                <code className={`language-${getLanguage(fileDetails.file_path)}`}>
                  {fileDetails.code_snippet}
                </code>
              </pre>
            </div>
            <p className="text-xs text-gray-500 mt-2">
              Showing first 50 lines • {fileDetails.line_count} total lines
            </p>
          </div>
        </div>
      </div>
    </>
  );
};

export default Sidebar;
