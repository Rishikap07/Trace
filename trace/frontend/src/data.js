// Comprehensive mock data for local demonstration fallbacks

export const FAILURE_CLASSES = [
  "Timeout Failure", 
  "Connection Failure", 
  "Authentication Failure",
  "Dependency Failure", 
  "Compilation Error", 
  "Syntax Error",
  "Network Failure", 
  "Out Of Memory", 
  "Disk Failure", 
  "Database Failure",
  "API Failure", 
  "Configuration Error", 
  "Unknown Exception"
];

export const mockTimeline = [
  { date: "06-25", success: 42, failure: 8 },
  { date: "06-26", success: 38, failure: 12 },
  { date: "06-27", success: 45, failure: 5 },
  { date: "06-28", success: 50, failure: 7 },
  { date: "06-29", success: 41, failure: 14 },
  { date: "06-30", success: 55, failure: 6 },
  { date: "07-01", success: 48, failure: 9 }
];

export const mockDurations = [
  { date: "06-25", average: 28.4, p95: 45.2 },
  { date: "06-26", average: 32.1, p95: 58.0 },
  { date: "06-27", average: 25.8, p95: 39.5 },
  { date: "06-28", average: 24.5, p95: 35.1 },
  { date: "06-29", average: 38.6, p95: 72.4 },
  { date: "06-30", average: 22.1, p95: 31.8 },
  { date: "07-01", average: 29.5, p95: 44.0 }
];

export const mockJobFailures = [
  { label: "auth-service", value: 34.5 },
  { label: "payment-gateway", value: 24.1 },
  { label: "frontend-app", value: 18.2 },
  { label: "data-pipeline", value: 12.8 }
];

export const mockErrorDistribution = [
  { name: "Timeout Failure", value: 18 },
  { name: "Connection Failure", value: 24 },
  { name: "Authentication Failure", value: 15 },
  { name: "Dependency Failure", value: 12 },
  { name: "Compilation Error", value: 21 },
  { name: "Syntax Error", value: 8 },
  { name: "Out Of Memory", value: 14 }
];

export const mockMLMetrics = {
  accuracy: 0.942,
  precision: 0.938,
  recall: 0.941,
  f1_score: 0.939,
  roc_curve: [
    { fpr: 0.00, tpr: 0.00 },
    { fpr: 0.02, tpr: 0.75 },
    { fpr: 0.05, tpr: 0.88 },
    { fpr: 0.10, tpr: 0.94 },
    { fpr: 0.20, tpr: 0.97 },
    { fpr: 0.40, tpr: 0.99 },
    { fpr: 0.70, tpr: 1.00 },
    { fpr: 1.00, tpr: 1.00 }
  ]
};

export const mockHeatmap = [
  { day: "Mon", hour: "02:00", failures: 1 },
  { day: "Mon", hour: "08:00", failures: 4 },
  { day: "Mon", hour: "14:00", failures: 2 },
  { day: "Tue", hour: "10:00", failures: 6 },
  { day: "Tue", hour: "16:00", failures: 3 },
  { day: "Wed", hour: "06:00", failures: 1 },
  { day: "Wed", hour: "12:00", failures: 5 },
  { day: "Thu", hour: "08:00", failures: 2 },
  { day: "Thu", hour: "20:00", failures: 8 },
  { day: "Fri", hour: "14:00", failures: 3 },
  { day: "Fri", hour: "22:00", failures: 4 },
  { day: "Sat", hour: "18:00", failures: 1 },
  { day: "Sun", hour: "12:00", failures: 2 }
];

export const mockBuilds = [
  { id: "auth-service#220", project: "auth-service", branch: "main", commit_id: "c8f1e2a0", status: "PASS", duration: 18.4, timestamp: "2026-07-01T15:20:00Z", trigger: "jenkins" },
  { id: "payment-gateway#219", project: "payment-gateway", branch: "develop", commit_id: "a4f22e8b", status: "FAIL", duration: 8.5, timestamp: "2026-07-01T15:05:00Z", trigger: "jenkins", error_type: "Connection Failure" },
  { id: "frontend-app#218", project: "frontend-app", branch: "feature/nav", commit_id: "d9e83a45", status: "FAIL", duration: 12.1, timestamp: "2026-07-01T14:45:00Z", trigger: "manual", error_type: "Syntax Error" },
  { id: "data-pipeline#217", project: "data-pipeline", branch: "main", commit_id: "b2c3d4e5", status: "PASS", duration: 48.0, timestamp: "2026-07-01T14:30:00Z", trigger: "jenkins" },
  { id: "auth-service#216", project: "auth-service", branch: "main", commit_id: "9e8d7c6b", status: "FAIL", duration: 32.4, timestamp: "2026-07-01T13:15:00Z", trigger: "jenkins", error_type: "Timeout Failure" },
  { id: "payment-gateway#215", project: "payment-gateway", branch: "hotfix/cors", commit_id: "8c7b6a5d", status: "PASS", duration: 22.8, timestamp: "2026-07-01T12:55:00Z", trigger: "manual" },
  { id: "frontend-app#214", project: "frontend-app", branch: "main", commit_id: "5d4c3b2a", status: "PASS", duration: 15.2, timestamp: "2026-07-01T12:10:00Z", trigger: "jenkins" },
  { id: "data-pipeline#213", project: "data-pipeline", branch: "develop", commit_id: "f1e2d3c4", status: "FAIL", duration: 14.5, timestamp: "2026-07-01T11:40:00Z", trigger: "jenkins", error_type: "Out Of Memory" },
  { id: "auth-service#212", project: "auth-service", branch: "bugfix/leak", commit_id: "e5d4c3b2", status: "PASS", duration: 19.1, timestamp: "2026-07-01T10:30:00Z", trigger: "manual" },
  { id: "payment-gateway#211", project: "payment-gateway", branch: "main", commit_id: "a1b2c3d4", status: "FAIL", duration: 5.4, timestamp: "2026-07-01T09:15:00Z", trigger: "jenkins", error_type: "Database Failure" }
];
