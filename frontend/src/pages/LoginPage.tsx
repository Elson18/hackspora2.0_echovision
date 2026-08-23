import React, { useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { ShieldCheck, Mail, Lock } from "lucide-react";
import Input from "../components/ui/Input";
import Button from "../components/ui/Button";
import Card from "../components/ui/Card";
import Toast from "../components/ui/Toast";
import Modal from "../components/ui/Modal";
import { forgotPassword } from "../api/auth";

export const LoginPage: React.FC = () => {
  const { loginUser } = useAuth();
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const trackId = searchParams.get("track");

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [toastMsg, setToastMsg] = useState("");
  const [toastType, setToastType] = useState<"success" | "error">("error");
  const [toastOpen, setToastOpen] = useState(false);

  // Forgot password modal states
  const [forgotModalOpen, setForgotModalOpen] = useState(false);
  const [forgotEmail, setForgotEmail] = useState("");
  const [sendingForgot, setSendingForgot] = useState(false);

  const handleForgotSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!forgotEmail.trim()) return;

    setSendingForgot(true);
    try {
      const res = await forgotPassword({ email: forgotEmail });
      if (res.success) {
        setToastMsg(res.message || "If an account exists with this email, a password reset link has been sent.");
        setToastType("success");
        setToastOpen(true);
        setForgotModalOpen(false);
        setForgotEmail("");
      }
    } catch (err: any) {
      setToastMsg(err.message || "Failed to request reset link.");
      setToastType("error");
      setToastOpen(true);
    } finally {
      setSendingForgot(false);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!email || !password) return;

    setLoading(true);
    try {
      const user = await loginUser({ email, password });
      
      // Redirect based on user role
      if (user.role === "ADMIN" || user.role === "SUPER_ADMIN") {
        navigate("/admin");
      } else if (user.role === "OFFICER") {
        navigate("/officer");
      } else {
        // If they had a tracking code, redirect to tracking detail
        if (trackId) {
          navigate(`/citizen/complaints/${trackId}`);
        } else {
          navigate("/citizen");
        }
      }
    } catch (err: any) {
      setToastMsg(err.message || "Invalid credentials. Please try again.");
      setToastOpen(true);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-brand-bg flex items-center justify-center p-6 font-sans">
      <div className="w-full max-w-md space-y-6">
        <div className="text-center space-y-2">
          <div className="inline-flex items-center gap-2 justify-center">
            <ShieldCheck className="text-brand-primary" size={32} />
            <span className="font-bold text-2xl text-brand-textPrimary tracking-tight">CitizenPortal</span>
          </div>
          <h2 className="text-xl font-bold text-brand-textPrimary">Sign in to your portal</h2>
          <p className="text-sm text-brand-textSecondary">
            Access your dashboard to report, track, or manage complaints.
          </p>
        </div>

        <Card className="bg-white border border-brand-border shadow-xl">
          <form onSubmit={handleSubmit} className="space-y-4">
            <div className="relative">
              <Mail className="absolute left-3 top-[38px] text-brand-textMuted" size={18} />
              <Input
                label="Email Address"
                type="email"
                placeholder="citizen@example.com"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="pl-10"
                required
              />
            </div>

            <div className="relative">
              <Lock className="absolute left-3 top-[38px] text-brand-textMuted" size={18} />
              <Input
                label="Password"
                type="password"
                placeholder="••••••••"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="pl-10"
                required
              />
            </div>

            <div className="flex justify-end text-xs -mt-1.5 pb-2.5">
              <button
                type="button"
                onClick={() => setForgotModalOpen(true)}
                className="text-brand-primary font-semibold hover:underline"
              >
                Forgot Password?
              </button>
            </div>

            <div className="pt-2">
              <Button type="submit" className="w-full" loading={loading}>
                Sign In
              </Button>
            </div>
          </form>

          <div className="border-t border-brand-border mt-6 pt-4 text-center">
            <p className="text-sm text-brand-textSecondary">
              Don't have an account?{" "}
              <Link to="/register" className="font-semibold text-brand-primary hover:underline">
                Create Citizen Account
              </Link>
            </p>
          </div>
        </Card>

        {/* Demo credentials helper */}
        <Card className="bg-blue-50 border border-blue-200 text-xs p-4 rounded-xl space-y-1.5 text-brand-textSecondary">
          <p className="font-bold text-brand-primary uppercase tracking-wider text-[10px]">Development Credentials</p>
          <p>🔑 <strong>Citizen</strong>: citizen@example.com / password123</p>
          <p>🔑 <strong>Officer</strong>: officer@example.com / password123</p>
          <p>🔑 <strong>Admin</strong>: admin@example.com / password123</p>
        </Card>
      </div>

      <Modal
        isOpen={forgotModalOpen}
        onClose={() => setForgotModalOpen(false)}
        title="Forgot Password"
      >
        <form onSubmit={handleForgotSubmit} className="space-y-4 text-left">
          <p className="text-sm text-brand-textSecondary leading-relaxed">
            Enter your registered email address. If the email exists, we'll send you a password reset link.
          </p>
          <Input
            label="Email Address"
            type="email"
            placeholder="citizen@example.com"
            value={forgotEmail}
            onChange={(e) => setForgotEmail(e.target.value)}
            required
          />
          <div className="flex justify-end gap-2 pt-2">
            <Button variant="secondary" type="button" onClick={() => setForgotModalOpen(false)}>
              Cancel
            </Button>
            <Button type="submit" loading={sendingForgot}>
              Send Reset Link
            </Button>
          </div>
        </form>
      </Modal>

      <Toast
        message={toastMsg}
        type={toastType}
        isOpen={toastOpen}
        onClose={() => setToastOpen(false)}
      />
    </div>
  );
};
export default LoginPage;
