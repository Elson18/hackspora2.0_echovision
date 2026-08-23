import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import {
  MessageSquare,
  Compass,
  TrendingUp,
  MapPin,
  Clock,
  ArrowRight,
  ShieldCheck,
  Search,
  CheckCircle2
} from "lucide-react";
import Button from "../components/ui/Button";
import Card from "../components/ui/Card";

export const LandingPage: React.FC = () => {
  const navigate = useNavigate();
  const [complaintId, setComplaintId] = useState("");

  const handleTrackSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (complaintId.trim()) {
      navigate(`/login?track=${complaintId.trim()}`);
    }
  };

  return (
    <div className="min-h-screen bg-brand-bg flex flex-col font-sans">
      {/* Header */}
      <header className="bg-white border-b border-brand-border h-16 shrink-0 flex items-center justify-between px-6 md:px-12">
        <div className="flex items-center gap-2">
          <ShieldCheck className="text-brand-primary" size={28} />
          <span className="font-bold text-xl text-brand-textPrimary tracking-tight">CitizenPortal</span>
        </div>
        <div className="flex items-center gap-4">
          <Link to="/login" className="text-sm font-semibold text-brand-textSecondary hover:text-brand-textPrimary">
            Sign In
          </Link>
          <Button size="sm" onClick={() => navigate("/register")}>
            Get Started
          </Button>
        </div>
      </header>

      {/* Hero Section */}
      <main className="flex-1 max-w-7xl mx-auto w-full px-6 md:px-12 py-12 md:py-20 flex flex-col lg:flex-row items-center gap-12">
        {/* Hero Left */}
        <div className="flex-1 text-left space-y-6">
          <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-brand-primaryLight border border-blue-200 text-xs font-semibold text-brand-primary uppercase">
            ⚡ Powered by Artificial Intelligence
          </div>
          <h1 className="text-4xl md:text-5xl lg:text-6xl font-bold tracking-tight text-brand-textPrimary leading-none">
            Report Civic Issues. <br />
            <span className="text-brand-primary">Track Real Solutions.</span>
          </h1>
          <p className="text-lg md:text-xl text-brand-textSecondary leading-relaxed">
            An intelligent citizen complaint platform that makes reporting public issues faster, simpler, and more transparent. Tell our AI what's wrong, and we will route it to the right department.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 pt-2">
            <Button size="lg" className="shadow-lg" onClick={() => navigate("/login")}>
              Report an Issue <ArrowRight className="ml-2" size={20} />
            </Button>
            <a href="#track-section">
              <Button size="lg" variant="secondary">
                Track Complaint
              </Button>
            </a>
          </div>
        </div>

        {/* Hero Right */}
        <div className="flex-1 w-full max-w-md lg:max-w-none">
          <Card className="border border-brand-border bg-white shadow-xl relative overflow-hidden p-6 rounded-2xl">
            {/* Header bar */}
            <div className="flex items-center gap-2 border-b border-brand-border pb-4 mb-4">
              <div className="h-2 w-2 rounded-full bg-brand-success animate-pulse" />
              <p className="text-xs font-semibold text-brand-textSecondary uppercase tracking-wider">
                Municipal AI Agent • Active
              </p>
            </div>
            
            {/* Mock chat conversation */}
            <div className="space-y-4 text-sm pb-4">
              <div className="flex items-start gap-2.5">
                <div className="h-8 w-8 rounded-full bg-brand-primaryLight text-brand-primary font-bold flex items-center justify-center text-xs border border-blue-200">
                  AI
                </div>
                <div className="bg-brand-secSurface text-brand-textPrimary px-4 py-2.5 rounded-2xl rounded-tl-none max-w-[80%]">
                  Hi! What municipal issue would you like to report today?
                </div>
              </div>

              <div className="flex items-start justify-end gap-2.5">
                <div className="bg-brand-primary text-white px-4 py-2.5 rounded-2xl rounded-tr-none max-w-[80%]">
                  There is a large sewer leak overflowing near the park.
                </div>
                <div className="h-8 w-8 rounded-full bg-blue-100 text-brand-primary font-bold flex items-center justify-center text-xs">
                  U
                </div>
              </div>

              <div className="flex items-start gap-2.5">
                <div className="h-8 w-8 rounded-full bg-brand-primaryLight text-brand-primary font-bold flex items-center justify-center text-xs border border-blue-200">
                  AI
                </div>
                <div className="bg-brand-secSurface text-brand-textPrimary px-4 py-2.5 rounded-2xl rounded-tl-none max-w-[80%] space-y-2">
                  <p>I can help you report that immediately. I've classified this issue:</p>
                  <div className="bg-white border border-brand-border p-3 rounded-xl space-y-1 text-xs">
                    <p>🏷️ <strong>Category</strong>: Drainage & Sewage</p>
                    <p>🚨 <strong>Severity</strong>: <span className="text-brand-danger font-semibold">High Priority</span></p>
                    <p>🏢 <strong>Department</strong>: Water & Sanitation</p>
                  </div>
                  <p>Could you please provide the location?</p>
                </div>
              </div>
            </div>

            <div className="border-t border-brand-border pt-4 flex gap-2">
              <div className="flex-1 bg-brand-bg rounded-lg border border-brand-border px-3 py-2 text-xs text-brand-textMuted flex items-center">
                Type your message to the agent...
              </div>
              <Button size="sm">Send</Button>
            </div>
          </Card>
        </div>
      </main>

      {/* Track Section */}
      <section id="track-section" className="bg-white border-y border-brand-border py-12 md:py-16 text-center px-6">
        <div className="max-w-2xl mx-auto space-y-4">
          <h2 className="text-2xl md:text-3xl font-bold text-brand-textPrimary">Have an active complaint?</h2>
          <p className="text-brand-textSecondary text-sm md:text-base">
            Enter your 15-character complaint identification number (e.g., CIV-2026-000421) below to view live resolution updates.
          </p>
          <form onSubmit={handleTrackSubmit} className="flex gap-2 max-w-lg mx-auto pt-2">
            <div className="relative flex-1">
              <Search className="absolute left-3 top-3.5 text-brand-textMuted" size={18} />
              <input
                type="text"
                placeholder="CIV-YYYY-NNNNNN"
                value={complaintId}
                onChange={(e) => setComplaintId(e.target.value)}
                className="w-full pl-10 pr-4 py-3 rounded-lg border border-brand-border bg-brand-bg text-brand-textPrimary focus:outline-none focus:border-brand-primary"
              />
            </div>
            <Button type="submit">Track</Button>
          </form>
        </div>
      </section>

      {/* Features Section */}
      <section className="max-w-7xl mx-auto w-full px-6 md:px-12 py-16 md:py-24 space-y-12">
        <div className="text-center max-w-2xl mx-auto space-y-2">
          <h2 className="text-3xl font-bold text-brand-textPrimary">Built for Transparent Civic Solutions</h2>
          <p className="text-brand-textSecondary text-sm md:text-base">
            Modern features designed to eliminate bureaucratic delays and connect citizens directly to operations.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
          <Card hoverable className="space-y-4">
            <div className="h-12 w-12 rounded-xl bg-blue-50 text-brand-primary flex items-center justify-center border border-blue-100">
              <MessageSquare size={24} />
            </div>
            <h3 className="text-lg font-bold text-brand-textPrimary">AI Complaint Assistant</h3>
            <p className="text-sm text-brand-textSecondary leading-relaxed">
              Report civic problems naturally through conversation. No complex forms required.
            </p>
          </Card>

          <Card hoverable className="space-y-4">
            <div className="h-12 w-12 rounded-xl bg-blue-50 text-brand-primary flex items-center justify-center border border-blue-100">
              <MapPin size={24} />
            </div>
            <h3 className="text-lg font-bold text-brand-textPrimary">Smart Location Tagging</h3>
            <p className="text-sm text-brand-textSecondary leading-relaxed">
              Geolocator detects complaint coordinates and translates them into physical addresses.
            </p>
          </Card>

          <Card hoverable className="space-y-4">
            <div className="h-12 w-12 rounded-xl bg-blue-50 text-brand-primary flex items-center justify-center border border-blue-100">
              <Clock size={24} />
            </div>
            <h3 className="text-lg font-bold text-brand-textPrimary">Complaint Tracking</h3>
            <p className="text-sm text-brand-textSecondary leading-relaxed">
              View live progress logs, history entries, and departments currently handling your report.
            </p>
          </Card>

          <Card hoverable className="space-y-4">
            <div className="h-12 w-12 rounded-xl bg-blue-50 text-brand-primary flex items-center justify-center border border-blue-100">
              <Compass size={24} />
            </div>
            <h3 className="text-lg font-bold text-brand-textPrimary">Smart Assessment</h3>
            <p className="text-sm text-brand-textSecondary leading-relaxed">
              AI automatically classifies department routing, severity levels, and tags duplicate reports nearby.
            </p>
          </Card>

          <Card hoverable className="space-y-4">
            <div className="h-12 w-12 rounded-xl bg-blue-50 text-brand-primary flex items-center justify-center border border-blue-100">
              <TrendingUp size={24} />
            </div>
            <h3 className="text-lg font-bold text-brand-textPrimary">Real-Time Dashboards</h3>
            <p className="text-sm text-brand-textSecondary leading-relaxed">
              Monitor key municipality resolution performance metrics and active trends charts.
            </p>
          </Card>

          <Card hoverable className="space-y-4">
            <div className="h-12 w-12 rounded-xl bg-blue-50 text-brand-primary flex items-center justify-center border border-blue-100">
              <CheckCircle2 size={24} />
            </div>
            <h3 className="text-lg font-bold text-brand-textPrimary">Verified Resolution</h3>
            <p className="text-sm text-brand-textSecondary leading-relaxed">
              Officers must upload photos and resolution notes before closing tickets.
            </p>
          </Card>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-white border-t border-brand-border py-8 text-center text-xs text-brand-textMuted">
        &copy; {new Date().getFullYear()} Municipal Citizen Portal. All Rights Reserved. Built for accessible civic technology.
      </footer>
    </div>
  );
};
export default LandingPage;
