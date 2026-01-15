/**
 * API service layer for RepoGraph backend communication.
 */

const API_BASE_URL = process.env.REACT_APP_API_BASE_URL || 'http://localhost:8000';

export interface ProjectCreate {
  github_url: string;
}

export interface ProjectResponse {
  id: number;
  github_url: string;
  repo_name: string;
  repo_owner: string;
  status: string;
  created_at: string;
  sse_endpoint?: string;
}

export interface ProjectStatus {
  id: number;
  status: string;
  progress: number;
  error_message?: string;
}

export interface NodeData {
  id: number;
  file_path: string;
  file_type: string;
  line_count: number;
  ai_purpose?: string;
  ai_complexity_score?: number;
}

export interface EdgeData {
  id: number;
  source_id: number;
  target_id: number;
  dependency_type: string;
  confidence: number;
}

export interface GraphData {
  nodes: NodeData[];
  edges: EdgeData[];
}

export interface DependencyInfo {
  id: number;
  file_path: string;
  file_type: string;
  dependency_type: string;
}

export interface FileDetails {
  id: number;
  file_path: string;
  file_type: string;
  line_count: number;
  ai_purpose?: string;
  ai_logic_flow?: string;
  ai_external_calls: string[];
  ai_complexity_score?: number;
  inward_dependencies: DependencyInfo[];
  outward_dependencies: DependencyInfo[];
  code_snippet: string;
}

export interface ChatRequest {
  file_id: number;
  message: string;
  conversation_history?: Array<{ role: string; content: string }>;
}

export interface ChatResponse {
  message: string;
}

class APIService {
  private baseURL: string;

  constructor() {
    this.baseURL = API_BASE_URL;
  }

  async createProject(data: ProjectCreate): Promise<ProjectResponse> {
    const response = await fetch(`${this.baseURL}/api/projects`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(data),
    });

    if (!response.ok) {
      throw new Error(`Failed to create project: ${response.statusText}`);
    }

    return response.json();
  }

  async getProjectStatus(projectId: number): Promise<ProjectStatus> {
    const response = await fetch(`${this.baseURL}/api/projects/${projectId}/status`);

    if (!response.ok) {
      throw new Error(`Failed to get project status: ${response.statusText}`);
    }

    return response.json();
  }

  async getGraphData(projectId: number): Promise<GraphData> {
    const response = await fetch(`${this.baseURL}/api/projects/${projectId}/graph`);

    if (!response.ok) {
      throw new Error(`Failed to get graph data: ${response.statusText}`);
    }

    return response.json();
  }

  async getFileDetails(fileId: number): Promise<FileDetails> {
    const response = await fetch(`${this.baseURL}/api/files/${fileId}`);

    if (!response.ok) {
      throw new Error(`Failed to get file details: ${response.statusText}`);
    }

    return response.json();
  }

  async sendChatMessage(data: ChatRequest): Promise<ChatResponse> {
    const response = await fetch(`${this.baseURL}/api/chat`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(data),
    });

    if (!response.ok) {
      throw new Error(`Failed to send chat message: ${response.statusText}`);
    }

    return response.json();
  }

  getProgressStreamURL(projectId: number): string {
    return `${this.baseURL}/api/projects/${projectId}/progress`;
  }
}

export const apiService = new APIService();
export { API_BASE_URL };
