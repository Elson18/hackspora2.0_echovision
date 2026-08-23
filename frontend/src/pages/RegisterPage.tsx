import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { ShieldCheck, User, Mail, Phone, MapPin, Lock } from "lucide-react";
import Input from "../components/ui/Input";
import Select from "../components/ui/Select";
import Button from "../components/ui/Button";
import Card from "../components/ui/Card";
import Toast from "../components/ui/Toast";

export const RegisterPage: React.FC = () => {
  const { registerUser } = useAuth();
  const navigate = useNavigate();

  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [phone, setPhone] = useState("");
  const [language, setLanguage] = useState("en");
  const [address, setAddress] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);

  const [toastMsg, setToastMsg] = useState("");
  const [toastType, setToastType] = useState<"success" | "error">("error");
  const [toastOpen, setToastOpen] = useState(false);

  const languageOptions = [
    { value: "en", label: "English" },
    { value: "ta", label: "Tamil (தமிழ்)" },
    { value: "hi", label: "Hindi (हिन्दी)" },
    { value: "te", label: "Telugu (తెలుగు)" },
    { value: "kn", label: "Kannada (ಕನ್ನಡ)" },
    { value: "ml", label: "Malayalam (മലയാളಮ್)" },
  ];

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    setLoading(true);
    try {
      const payload = {
        full_name: fullName,
        email,
        phone,
        preferred_language: language,
        address,
        password,
        role: "CITIZEN", // Default role
      };

      const res = await registerUser(payload);
      if (res.success) {
        setToastMsg("Account registered successfully! Redirecting to login...");
        setToastType("success");
        setToastOpen(true);
        setTimeout(() => {
          navigate("/login");
        }, 1500);
      }
    } catch (err: any) {
      setToastMsg(err.message || "Registration failed. Please check inputs.");
      setToastType("error");
      setToastOpen(true);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-brand-bg flex items-center justify-center p-6 font-sans">
      <div className="w-full max-w-lg space-y-6">
        <div className="text-center space-y-2">
          <div className="inline-flex items-center gap-2 justify-center">
            <ShieldCheck className="text-brand-primary" size={32} />
            <span className="font-bold text-2xl text-brand-textPrimary tracking-tight">CitizenPortal</span>
          </div>
          <h2 className="text-xl font-bold text-brand-textPrimary">Create Citizen Account</h2>
          <p className="text-sm text-brand-textSecondary">
            Register to start submitting and tracking complaints instantly.
          </p>
        </div>

        <Card className="bg-white border border-brand-border shadow-xl">
          <form onSubmit={handleSubmit} className="space-y-4">
            <div className="relative">
              <User className="absolute left-3 top-[38px] text-brand-textMuted" size={18} />
              <Input
                label="Full Name"
                placeholder="Elson"
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                className="pl-10"
                required
              />
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div className="relative">
                <Mail className="absolute left-3 top-[38px] text-brand-textMuted" size={18} />
                <Input
                  label="Email Address"
                  type="email"
                  placeholder="name@example.com"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className="pl-10"
                  required
                />
              </div>

              <div className="relative">
                <Phone className="absolute left-3 top-[38px] text-brand-textMuted" size={18} />
                <Input
                  label="Phone Number"
                  placeholder="+919999988888"
                  value={phone}
                  onChange={(e) => setPhone(e.target.value)}
                  className="pl-10"
                  required
                />
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <Select
                label="Preferred Language"
                options={languageOptions}
                value={language}
                onChange={(e) => setLanguage(e.target.value)}
              />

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
            </div>

            <div className="relative">
              <MapPin className="absolute left-3 top-[38px] text-brand-textMuted" size={18} />
              <Input
                label="Home Address"
                placeholder="123 Gandhipuram, Coimbatore, Tamil Nadu"
                value={address}
                onChange={(e) => setAddress(e.target.value)}
                className="pl-10"
              />
            </div>

            <div className="pt-2">
              <Button type="submit" className="w-full" loading={loading}>
                Register Account
              </Button>
            </div>
          </form>

          <div className="border-t border-brand-border mt-6 pt-4 text-center">
            <p className="text-sm text-brand-textSecondary">
              Already have an account?{" "}
              <Link to="/login" className="font-semibold text-brand-primary hover:underline">
                Sign In
              </Link>
            </p>
          </div>
        </Card>
      </div>

      <Toast
        message={toastMsg}
        type={toastType}
        isOpen={toastOpen}
        onClose={() => setToastOpen(false)}
      />
    </div>
  );
};
export default RegisterPage;
