export default function SeverityBadge({ severity }) {
  if (!severity) return null;

  const styles = {
    LOW: {
      background: "#d1fae5",
      color: "#065f46",
    },
    MEDIUM: {
      background: "#fef3c7",
      color: "#92400e",
    },
    HIGH: {
      background: "#fee2e2",
      color: "#991b1b",
    },
    CRITICAL: {
      background: "#7f1d1d",
      color: "#ffffff",
    },
  };

  const style = styles[severity] || {
    background: "#e5e7eb",
    color: "#374151",
  };

  return (
    <span
      style={{
        padding: "4px 8px",
        borderRadius: "6px",
        fontSize: "12px",
        fontWeight: "600",
        marginTop: "4px",
        display: "inline-block",
        ...style,
      }}
    >
      {severity}
    </span>
  );
}
