import React from 'react';

interface GraphFiltersProps {
  filters: {
    hideNodeModules: boolean;
    hideTests: boolean;
    hideStylesheets: boolean;
  };
  onFilterChange: (filters: any) => void;
  searchQuery: string;
  onSearchChange: (query: string) => void;
  heatmapEnabled: boolean;
  onHeatmapToggle: (enabled: boolean) => void;
}

const GraphFilters: React.FC<GraphFiltersProps> = ({
  filters,
  onFilterChange,
  searchQuery,
  onSearchChange,
  heatmapEnabled,
  onHeatmapToggle,
}) => {
  const handleToggle = (filterName: keyof typeof filters) => {
    onFilterChange({
      ...filters,
      [filterName]: !filters[filterName],
    });
  };

  return (
    <div className="bg-white p-4 rounded-lg shadow-lg space-y-4">
      <div>
        <h3 className="text-lg font-semibold mb-2">Filters</h3>
        <div className="space-y-2">
          <label className="flex items-center space-x-2 cursor-pointer">
            <input
              type="checkbox"
              checked={filters.hideNodeModules}
              onChange={() => handleToggle('hideNodeModules')}
              className="w-4 h-4"
            />
            <span className="text-sm">Hide node_modules</span>
          </label>
          <label className="flex items-center space-x-2 cursor-pointer">
            <input
              type="checkbox"
              checked={filters.hideTests}
              onChange={() => handleToggle('hideTests')}
              className="w-4 h-4"
            />
            <span className="text-sm">Hide tests</span>
          </label>
          <label className="flex items-center space-x-2 cursor-pointer">
            <input
              type="checkbox"
              checked={filters.hideStylesheets}
              onChange={() => handleToggle('hideStylesheets')}
              className="w-4 h-4"
            />
            <span className="text-sm">Hide stylesheets</span>
          </label>
        </div>
      </div>

      <div>
        <h3 className="text-lg font-semibold mb-2">Search</h3>
        <input
          type="text"
          value={searchQuery}
          onChange={(e) => onSearchChange(e.target.value)}
          placeholder="Search files..."
          className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
        />
      </div>

      <div>
        <h3 className="text-lg font-semibold mb-2">Visualization</h3>
        <label className="flex items-center space-x-2 cursor-pointer">
          <input
            type="checkbox"
            checked={heatmapEnabled}
            onChange={(e) => onHeatmapToggle(e.target.checked)}
            className="w-4 h-4"
          />
          <span className="text-sm">Heatmap (size by line count)</span>
        </label>
      </div>
    </div>
  );
};

export default GraphFilters;
