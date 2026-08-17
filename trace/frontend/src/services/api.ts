export const fetchBuilds = async (limit = 20) => {
  const res = await fetch(`/api/v1/builds?limit=${limit}`);
  if (!res.ok) {
    throw new Error(`HTTP ${res.status}`);
  }
  return res.json();
};
export const fetchLogData = async (path: string) => {
  const res = await fetch('/mock-jenkins-log.txt'); 
  if (!res.ok) {
    throw new Error('Failed to load log data.');
  }
  return res.text();
};