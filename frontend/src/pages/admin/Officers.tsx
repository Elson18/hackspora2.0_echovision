import React, { useEffect, useState } from "react";
import { getOfficers, createOfficer, updateOfficer } from "../../api/officers";
import { getDepartments } from "../../api/departments";
import { Loader2, Plus, UserPlus, Power, PowerOff } from "lucide-react";
import Card from "../../components/ui/Card";
import Button from "../../components/ui/Button";
import Input from "../../components/ui/Input";
import Select from "../../components/ui/Select";
import Modal from "../../components/ui/Modal";
import Toast from "../../components/ui/Toast";

export const AdminOfficers: React.FC = () => {
  const [officers, setOfficers] = useState<any[]>([]);
  const [departments, setDepartments] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [modalOpen, setModalOpen] = useState(false);

  // Form states
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [phone, setPhone] = useState("");
  const [deptId, setDeptId] = useState("");
  const [password, setPassword] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const [toastMsg, setToastMsg] = useState("");
  const [toastOpen, setToastOpen] = useState(false);

  const fetchList = async () => {
    try {
      setLoading(true);
      const res = await getOfficers();
      if (res.success) {
        setOfficers(res.data);
      }
      const deptRes = await getDepartments();
      if (deptRes.success) {
        setDepartments(deptRes.data);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchList();
  }, []);

  const handleCreateSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      const res = await createOfficer({
        full_name: name,
        email,
        phone,
        password,
        department_id: deptId || undefined,
        role: "OFFICER",
      });

      if (res.success) {
        setToastMsg("Officer profile generated successfully.");
        setToastOpen(true);
        setModalOpen(false);
        setName("");
        setEmail("");
        setPhone("");
        setDeptId("");
        setPassword("");
        fetchList();
      }
    } catch (err: any) {
      setToastMsg(err.message || "Failed to register officer.");
      setToastOpen(true);
    } finally {
      setSubmitting(false);
    }
  };

  const handleToggleActive = async (id: string, currentActive: boolean) => {
    try {
      const res = await updateOfficer(id, { is_active: !currentActive });
      if (res.success) {
        setToastMsg(`Officer status updated successfully.`);
        setToastOpen(true);
        setOfficers(prev =>
          prev.map(o => (o._id === id ? { ...o, is_active: !currentActive } : o))
        );
      }
    } catch (err: any) {
      setToastMsg(err.message || "Failed to update officer status.");
      setToastOpen(true);
    }
  };

  if (loading) {
    return (
      <div className="h-[60vh] flex flex-col items-center justify-center gap-2">
        <Loader2 className="animate-spin text-brand-primary" size={32} />
        <p className="text-sm text-brand-textSecondary font-medium">Loading officers profiles...</p>
      </div>
    );
  }

  return (
    <div className="space-y-6 font-sans text-left pb-12">
      <div className="flex items-center justify-between gap-4 border-b border-brand-border pb-6">
        <div>
          <h1 className="text-3xl font-bold tracking-tight text-brand-textPrimary">Operations Officers Ledger</h1>
          <p className="text-brand-textSecondary mt-1 text-sm md:text-base">
            Create logins, view active officer loads, and modify department allocations.
          </p>
        </div>
        <Button size="sm" onClick={() => setModalOpen(true)}>
          <Plus size={16} className="mr-1" /> Add Officer
        </Button>
      </div>

      <div className="bg-white rounded-xl border border-brand-border shadow-sm overflow-hidden">
        <table className="w-full text-left border-collapse">
          <thead>
            <tr className="bg-brand-bg text-brand-textSecondary text-[11px] font-bold uppercase tracking-wider border-b border-brand-border">
              <th className="px-6 py-3.5">Officer Name</th>
              <th className="px-6 py-3.5">Email</th>
              <th className="px-6 py-3.5">Phone</th>
              <th className="px-6 py-3.5">Department</th>
              <th className="px-6 py-3.5">Work Status</th>
              <th className="px-6 py-3.5 text-right">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-brand-border text-sm text-brand-textPrimary">
            {officers.map((off) => (
              <tr key={off._id} className="hover:bg-brand-bg/50 transition-colors">
                <td className="px-6 py-4 font-medium">{off.full_name}</td>
                <td className="px-6 py-4 text-xs text-brand-textSecondary">{off.email}</td>
                <td className="px-6 py-4 text-xs text-brand-textSecondary">{off.phone}</td>
                <td className="px-6 py-4 text-xs font-semibold">
                  {off.department_id ? "Road Maintenance" : "Unallocated"}
                </td>
                <td className="px-6 py-4">
                  <span
                    className={`inline-flex px-2 py-0.5 rounded-full text-[10px] font-bold uppercase ${
                      off.is_active
                        ? "bg-green-100 text-brand-success"
                        : "bg-red-100 text-brand-danger"
                    }`}
                  >
                    {off.is_active ? "Active" : "Inactive"}
                  </span>
                </td>
                <td className="px-6 py-4 text-right">
                  <button
                    onClick={() => handleToggleActive(off._id, off.is_active)}
                    title={off.is_active ? "Deactivate" : "Activate"}
                    className={`p-1.5 rounded-lg border transition-colors ${
                      off.is_active
                        ? "border-red-200 text-brand-danger hover:bg-red-50"
                        : "border-green-200 text-brand-success hover:bg-green-50"
                    }`}
                  >
                    {off.is_active ? <PowerOff size={14} /> : <Power size={14} />}
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Creation Modal */}
      <Modal isOpen={modalOpen} onClose={() => setModalOpen(false)} title="Add Officer Profile">
        <form onSubmit={handleCreateSubmit} className="space-y-4 text-left">
          <Input
            label="Full Name"
            placeholder="Officer Name"
            value={name}
            onChange={(e) => setName(e.target.value)}
            required
          />

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <Input
              label="Email Address"
              type="email"
              placeholder="officer@example.com"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />
            <Input
              label="Phone Number"
              placeholder="+919999988888"
              value={phone}
              onChange={(e) => setPhone(e.target.value)}
              required
            />
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <Select
              label="Assigned Department"
              options={[
                { value: "", label: "Unallocated" },
                ...departments.map((d) => ({ value: d._id, label: d.name }))
              ]}
              value={deptId}
              onChange={(e) => setDeptId(e.target.value)}
            />
            <Input
              label="Account Password"
              type="password"
              placeholder="••••••••"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
          </div>

          <div className="flex justify-end gap-2 pt-2">
            <Button variant="secondary" type="button" onClick={() => setModalOpen(false)}>
              Cancel
            </Button>
            <Button type="submit" loading={submitting}>
              Create Officer
            </Button>
          </div>
        </form>
      </Modal>

      <Toast message={toastMsg} isOpen={toastOpen} onClose={() => setToastOpen(false)} />
    </div>
  );
};
export default AdminOfficers;
