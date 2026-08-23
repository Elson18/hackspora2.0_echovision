import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Mail } from "lucide-react";
import Input from "../components/ui/Input";
import Button from "../components/ui/Button";
import Card from "../components/ui/Card";
import Toast from "../components/ui/Toast";
import * as authApi from "../api/auth";

const ForgotPassword: React.FC = () => {
  const [email, setEmail] = useState("");
  const [loading, setLoading] = useState(false);
  const [toastMsg, setToastMsg] = useState("");
  const [toastOpen, setToastOpen] = useState(false);
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!email) return;
    setLoading(true);
    try {
      const res = await authApi.forgotPassword({ email });
      if (res.success) {
        setToastMsg(res.data?.message || "If an account exists, a reset link was sent.");
        setToastOpen(true);
        // redirect back to login after a short delay
        setTimeout(() => navigate('/login'), 2000);
      }
    } catch (err: any) {
      setToastMsg(err.message || "Something went wrong");
      setToastOpen(true);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-brand-bg flex items-center justify-center p-6 font-sans">
      <div className="w-full max-w-md">
        <div className="text-center space-y-2 mb-4">
          <h2 className="text-xl font-bold text-brand-textPrimary">Forgot your password?</h2>
          <p className="text-sm text-brand-textSecondary">Enter your account email and we'll send a reset link.</p>
        </div>

        <Card className="bg-white border border-brand-border shadow-xl">
          <form onSubmit={handleSubmit} className="space-y-4 p-6">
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

            <div className="pt-2">
              <Button type="submit" className="w-full" loading={loading}>
                Send Reset Link
              </Button>
            </div>
          </form>

          <div className="border-t border-brand-border mt-2 pt-3 text-center p-4">
            <p className="text-sm text-brand-textSecondary">
              Remembered your password? <Link to="/login" className="font-semibold text-brand-primary hover:underline">Sign in</Link>
            </p>
          </div>
        </Card>

        <Toast message={toastMsg} type="info" isOpen={toastOpen} onClose={() => setToastOpen(false)} />
      </div>
    </div>
  );
};

export default ForgotPassword;
