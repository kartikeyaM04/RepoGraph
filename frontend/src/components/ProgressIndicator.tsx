import React from 'react';

interface ProgressIndicatorProps {
  status: string;
  progress: number;
  errorMessage?: string;
}

const ProgressIndicator: React.FC<ProgressIndicatorProps> = ({
  status,
  progress,
  errorMessage,
}) => {
  const getStatusMessage = () => {
    switch (status) {
      case 'pending':
        return 'Initializing...';
      case 'cloning':
        return 'Cloning repository...';
      case 'parsing':
        return 'Parsing files...';
      case 'analyzing':
        return 'AI analyzing code...';
      case 'complete':
        return 'Analysis complete!';
      case 'failed':
        return 'Analysis failed';
      default:
        return 'Processing...';
    }
  };

  const getStatusColor = () => {
    if (status === 'failed') return 'bg-red-500';
    if (status === 'complete') return 'bg-green-500';
    return 'bg-blue-500';
  };

  return (
    <div className="bg-white rounded-lg shadow-lg p-6 max-w-md mx-auto">
      <div className="mb-4">
        <h3 className="text-lg font-semibold text-gray-900 mb-2">
          {getStatusMessage()}
        </h3>
        {errorMessage && (
          <p className="text-sm text-red-600 mb-2">{errorMessage}</p>
        )}
      </div>

      <div className="relative">
        <div className="w-full bg-gray-200 rounded-full h-4 overflow-hidden">
          <div
            className={`h-4 rounded-full transition-all duration-500 ${getStatusColor()}`}
            style={{ width: `${progress}%` }}
          />
        </div>
        <p className="text-sm text-gray-600 mt-2 text-center">{progress}%</p>
      </div>

      {status !== 'complete' && status !== 'failed' && (
        <div className="mt-4 flex justify-center">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-500" />
        </div>
      )}
    </div>
  );
};

export default ProgressIndicator;
