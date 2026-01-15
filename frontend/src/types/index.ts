/**
 * Type definitions for RepoGraph frontend.
 * Types will be expanded as components are implemented.
 */

export type FileType = 'frontend' | 'backend' | 'config' | 'model' | 'other';

export interface Node {
  id: string;
  type: 'file';
  data: {
    label: string;
    filePath: string;
    fileType: FileType;
    lineCount: number;
  };
  position: { x: number; y: number };
}

export interface Edge {
  id: string;
  source: string;
  target: string;
  type: 'dependency' | 'bridge';
  animated: boolean;
}

export interface GraphFilters {
  hideNodeModules: boolean;
  hideTests: boolean;
  hideStylesheets: boolean;
}
