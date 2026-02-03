import api from "./client";

export const fetchIncidents = () => {
  return api.get("/incidents/");
};

// ⏱️ AI calls are slow — give them their own timeout
export const analyzeIncidentSeverity = (id) => {
  return api.get(`/incidents/${id}/severity`, {
    timeout: 60000, // 60 seconds
  });
};
