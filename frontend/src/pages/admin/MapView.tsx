import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { getMapComplaints } from "../../api/complaints";
import { Loader2, MapPin, Search, Filter, ShieldAlert } from "lucide-react";
import Card from "../../components/ui/Card";
import StatusBadge from "../../components/ui/StatusBadge";
import PriorityBadge from "../../components/ui/PriorityBadge";

export const AdminMapView: React.FC = () => {
  const navigate = useNavigate();
  const [complaints, setComplaints] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedComp, setSelectedComp] = useState<any | null>(null);
  const [search, setSearch] = useState("");

  useEffect(() => {
    const fetchMap = async () => {
      try {
        const res = await getMapComplaints();
        if (res.success && res.data.length > 0) {
          setComplaints(res.data);
          setSelectedComp(res.data[0]); // default select first
        } else {
          // Fallback coordinate points near Coimbatore for visualization
          const fallbacks = [
            { complaint_id: "CIV-2026-000421", latitude: 11.0168, longitude: 76.9558, category: "ROAD", severity: "HIGH", status: "IN_PROGRESS", title: "Pothole in Gandhipuram Main St." },
            { complaint_id: "CIV-2026-000552", latitude: 11.0250, longitude: 76.9620, category: "STREET_LIGHT", severity: "MEDIUM", status: "SUBMITTED", title: "Burnt buld at Ward 12 Intersection." },
            { complaint_id: "CIV-2026-000783", latitude: 11.0110, longitude: 76.9450, category: "DRAINAGE", severity: "CRITICAL", status: "ASSIGNED", title: "Sewer overflow near school entrance." },
            { complaint_id: "CIV-2026-000912", latitude: 11.0320, longitude: 76.9700, category: "GARBAGE", severity: "LOW", status: "RESOLVED", title: "Illegal garbage dumping pile." }
          ];
          setComplaints(fallbacks);
          setSelectedComp(fallbacks[0]);
        }
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    fetchMap();
  }, []);

  const filtered = complaints.filter(c =>
    c.complaint_id.toLowerCase().includes(search.toLowerCase()) ||
    c.category.toLowerCase().includes(search.toLowerCase())
  );

  if (loading) {
    return (
      <div className="h-[60vh] flex flex-col items-center justify-center gap-2">
        <Loader2 className="animate-spin text-brand-primary" size={32} />
        <p className="text-sm text-brand-textSecondary font-medium">Initializing civic map layers...</p>
      </div>
    );
  }

  return (
    <div className="space-y-6 font-sans text-left pb-12">
      <div>
        <h1 className="text-3xl font-bold tracking-tight text-brand-textPrimary">Civic Incident Map</h1>
        <p className="text-brand-textSecondary mt-1 text-sm md:text-base">
          Geospatial visualization of logged issues, severity density, and current status allocations.
        </p>
      </div>

      <div className="flex flex-col lg:flex-row gap-8 h-[600px]">
        {/* Left: Map Representation Canvas */}
        <div className="flex-1 bg-white rounded-2xl border border-brand-border shadow-sm relative overflow-hidden flex flex-col">
          {/* Search bar overlays */}
          <div className="absolute top-4 left-4 z-10 w-72">
            <div className="relative">
              <Search className="absolute left-3 top-2.5 text-brand-textMuted" size={16} />
              <input
                type="text"
                placeholder="Search map points..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                className="w-full pl-9 pr-4 py-2 rounded-lg border border-brand-border bg-white text-xs text-brand-textPrimary shadow-sm focus:outline-none focus:border-brand-primary"
              />
            </div>
          </div>

          {/* Styled Coimbatore Map Graphic Backdrop */}
          <div className="flex-1 bg-slate-50 relative flex items-center justify-center border-b border-brand-border">
            {/* Compass background grids */}
            <div className="absolute inset-0 bg-[radial-gradient(#CBD5E1_1px,transparent_1px)] [background-size:24px_24px] opacity-60" />
            
            {/* Coimbatore Main Roads Mock Lines */}
            <div className="absolute h-[2px] w-full bg-slate-200 top-1/2 rotate-12" />
            <div className="absolute h-[2px] w-full bg-slate-200 top-1/3 -rotate-6" />
            <div className="absolute w-[2px] h-full bg-slate-200 left-1/3 rotate-45" />

            {/* Dynamic Geolocation Pin Markers */}
            {filtered.map((comp) => {
              // Convert lat/lng offsets to map percentage positioning safely
              // Coimbatore boundary approximate mapping:
              // Lat: 11.00 - 11.04, Lng: 76.94 - 76.98
              const latMin = 11.00, latMax = 11.05;
              const lngMin = 76.93, lngMax = 76.98;
              
              const xPos = ((comp.longitude - lngMin) / (lngMax - lngMin)) * 100;
              const yPos = 100 - (((comp.latitude - latMin) / (latMax - latMin)) * 100);

              const pinColor = 
                comp.severity === "CRITICAL"
                  ? "text-brand-danger bg-red-100 ring-4 ring-red-50"
                  : comp.severity === "HIGH"
                  ? "text-brand-warning bg-amber-100 ring-4 ring-amber-50"
                  : "text-brand-primary bg-blue-100 ring-4 ring-blue-50";

              return (
                <button
                  key={comp.complaint_id}
                  onClick={() => setSelectedComp(comp)}
                  className={`absolute p-1.5 rounded-full transition-transform hover:scale-125 z-10 ${pinColor}`}
                  style={{
                    left: `${Math.max(10, Math.min(90, xPos))}%`,
                    top: `${Math.max(10, Math.min(90, yPos))}%`
                  }}
                  title={comp.complaint_id}
                >
                  <MapPin size={18} fill="currentColor" />
                </button>
              );
            })}

            <div className="absolute bottom-4 left-4 bg-white/90 backdrop-blur-sm border border-brand-border p-3 rounded-lg text-[10px] space-y-1.5 text-brand-textSecondary shadow-sm">
              <p className="font-bold text-brand-textPrimary">Map Legend</p>
              <div className="flex items-center gap-1.5"><span className="h-2.5 w-2.5 rounded-full bg-red-500" /> Critical Severity</div>
              <div className="flex items-center gap-1.5"><span className="h-2.5 w-2.5 rounded-full bg-amber-500" /> High Severity</div>
              <div className="flex items-center gap-1.5"><span className="h-2.5 w-2.5 rounded-full bg-blue-500" /> Normal Severity</div>
            </div>
          </div>
        </div>

        {/* Right: Selected complaint details panel */}
        <div className="w-full lg:w-96 shrink-0 flex flex-col">
          {selectedComp ? (
            <Card className="bg-white border border-brand-border h-full flex flex-col justify-between p-6">
              <div className="space-y-4">
                <div className="flex items-center justify-between border-b border-brand-border pb-3">
                  <span className="font-mono text-xs font-bold text-brand-primary">{selectedComp.complaint_id}</span>
                  <StatusBadge status={selectedComp.status} />
                </div>

                <div className="space-y-1.5">
                  <h3 className="font-bold text-lg text-brand-textPrimary">{selectedComp.title || `Incident: ${selectedComp.category}`}</h3>
                  <p className="text-xs text-brand-textSecondary">Proximity tagging location near Coimbatore center.</p>
                </div>

                <div className="space-y-3 pt-2 text-xs text-brand-textSecondary">
                  <div className="flex items-center gap-2">
                    <ShieldAlert size={14} className="text-brand-textMuted" />
                    <span>Priority: <PriorityBadge priority={selectedComp.severity || selectedComp.priority} /></span>
                  </div>
                  <div className="flex items-center gap-2">
                    <MapPin size={14} className="text-brand-textMuted" />
                    <span>Coordinates: {selectedComp.latitude}, {selectedComp.longitude}</span>
                  </div>
                </div>
              </div>

              <div className="pt-6 border-t border-brand-border">
                <button
                  onClick={() => navigate(`/admin/complaints/${selectedComp.complaint_id}`)}
                  className="w-full py-2.5 bg-brand-primary hover:bg-brand-primaryHover text-white rounded-lg text-sm font-semibold transition-colors flex items-center justify-center gap-1"
                >
                  Manage Complaint Case
                </button>
              </div>
            </Card>
          ) : (
            <Card className="bg-white border border-brand-border h-full flex items-center justify-center text-center p-6">
              <p className="text-sm text-brand-textMuted">Click a map pin to review ticket summaries.</p>
            </Card>
          )}
        </div>
      </div>
    </div>
  );
};
export default AdminMapView;
