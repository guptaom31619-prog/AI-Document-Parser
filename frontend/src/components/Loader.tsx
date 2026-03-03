export function Loader() {
  return (
    <div style={{
      display: "flex",
      justifyContent: "center",
      alignItems: "center",
      padding: "48px 0",
    }}>
      <div style={{
        width: 36,
        height: 36,
        border: "3px solid #e5e5ea",
        borderTopColor: "#0071e3",
        borderRadius: "50%",
        animation: "loader-spin 0.75s linear infinite",
      }} />
      <style>{`@keyframes loader-spin { to { transform: rotate(360deg); } }`}</style>
    </div>
  );
}
